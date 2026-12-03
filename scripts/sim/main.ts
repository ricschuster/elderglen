// `npm run sim -- <expert|intermediate|casual> [runs] [maxDay]`
// Plays the core rules headless over many seeds and prints how fast the hall
// bundles get done (note 98). Not a gate, like the browser playtests.
import { readFileSync, writeFileSync } from "node:fs";
import { BUNDLES, LAST_ROOM } from "../../src/core/bundles";
import { clockText } from "../../src/core/clock";
import { playGame, UNPLAYED_BUNDLES, type RunResult } from "./bot";
import {
  collapse,
  INCOME_BUCKETS,
  quantile,
  SINK_BUCKETS,
  sumOf,
  type Flows,
} from "./money";
import { PERSONAS } from "./personas";
import { TIME } from "./world";

/** A small seeded generator, so a run is exactly repeatable. */
function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const median = (xs: number[]) => {
  const s = [...xs].sort((a, b) => a - b);
  return s.length === 0 ? NaN : (s[Math.floor((s.length - 1) / 2)] as number);
};

function spread(xs: number[], total: number): string {
  if (xs.length === 0) return `0 of ${total} finished`;
  const s = [...xs].sort((a, b) => a - b);
  return `median ${median(xs)}, range ${s[0]} to ${s[s.length - 1]}, ${xs.length} of ${total}`;
}

const env_ = (
  globalThis as unknown as {
    process: { env: Record<string, string | undefined> };
  }
).process.env;

export async function main(args: string[]): Promise<void> {
  const name = args[0] ?? "expert";
  const runs = Number(args[1] ?? 100);
  const maxDay = Number(args[2] ?? 112);
  // SIM_ACTION, SIM_DIAGONAL, SIM_TRANSITION override the time model, for
  // checking how much a result depends on it.
  for (const [env, field] of [
    ["SIM_ACTION", "action"],
    ["SIM_DIAGONAL", "diagonal"],
    ["SIM_TRANSITION", "transition"],
  ] as const) {
    const v = env_[env];
    if (v !== undefined) TIME[field] = Number(v);
  }
  const persona = PERSONAS[name];
  if (!persona) throw new Error(`unknown persona ${name}`);

  // SIM_SHARD="from-to" with SIM_OUT=file plays only those seeds and saves the results as JSON;
  // SIM_MERGE="a.json,b.json" reports from saved shards. Both let the 40 runs fan out over cores.
  const results: RunResult[] = [];
  if (env_.SIM_MERGE) {
    for (const f of env_.SIM_MERGE.split(","))
      results.push(...(JSON.parse(readFileSync(f, "utf8")) as RunResult[]));
  } else {
    const [from, to] = (env_.SIM_SHARD ?? `1-${runs}`).split("-").map(Number);
    for (let seed = from as number; seed <= (to as number); seed++)
      results.push(playGame(persona, mulberry32(seed), maxDay));
    if (env_.SIM_OUT) {
      writeFileSync(env_.SIM_OUT, JSON.stringify(results));
      return;
    }
  }

  // SIM_VERBOSE=1 prints each seed's bundle days, to chase one odd run.
  if (env_.SIM_VERBOSE)
    results.forEach((r, i) =>
      console.log(`  seed ${i + 1}: ${JSON.stringify(r.bundleDays)}`),
    );
  console.log(`${name}: ${runs} runs to day ${maxDay}`);
  for (const b of BUNDLES)
    console.log(
      `  ${b.id}${UNPLAYED_BUNDLES.includes(b.id) ? " (not played by the bot)" : ""}: ${spread(
        results.flatMap((r) =>
          b.id in r.bundleDays ? [r.bundleDays[b.id] as number] : [],
        ),
        runs,
      )}`,
    );
  console.log(
    `  all played bundles: ${spread(
      results.flatMap((r) => (r.allDay ? [r.allDay] : [])),
      runs,
    )}`,
  );
  // Room by room: the day the last played bundle of the room was done.
  for (const room of [...new Set(BUNDLES.map((b) => b.room))]) {
    const inRoom = BUNDLES.filter((b) => b.room === room);
    const played = inRoom.filter((b) => !UNPLAYED_BUNDLES.includes(b.id));
    const days = results.flatMap((r) =>
      played.length > 0 && played.every((b) => b.id in r.bundleDays)
        ? [Math.max(...played.map((b) => r.bundleDays[b.id] as number))]
        : [],
    );
    console.log(
      `  room ${room}: ${played.length} of ${inRoom.length} played, ${spread(days, runs)}`,
    );
  }
  // The Last Seat opens only after every other bundle (note 16), so the day the
  // bot finishes what it plays is the earliest the room could open.
  const others = BUNDLES.filter((b) => b.room !== LAST_ROOM);
  const playedOthers = others.filter((b) => !UNPLAYED_BUNDLES.includes(b.id));
  console.log(
    `  Last Seat: opens after all ${others.length} other bundles, the bot plays ${playedOthers.length} of them and ${BUNDLES.filter((b) => b.room === LAST_ROOM && !UNPLAYED_BUNDLES.includes(b.id)).length} of its own ${BUNDLES.length - others.length}; played others done: ${spread(
      results.flatMap((r) =>
        playedOthers.every((b) => b.id in r.bundleDays)
          ? [Math.max(...playedOthers.map((b) => r.bundleDays[b.id] as number))]
          : [],
      ),
      runs,
    )}`,
  );
  // When the room opens (the last of the other bundles done) and when it is finished.
  const lastRoom = BUNDLES.filter((b) => b.room === LAST_ROOM);
  const lastOf = (r: RunResult, ids: { id: string }[]) =>
    ids.every((b) => b.id in r.bundleDays)
      ? [Math.max(...ids.map((b) => r.bundleDays[b.id] as number))]
      : [];
  console.log(
    `  Last Seat opens (all ${others.length} others done): ${spread(
      results.flatMap((r) => lastOf(r, others)),
      runs,
    )}`,
  );
  console.log(
    `  Last Seat finished (room done): ${spread(
      results.flatMap((r) => lastOf(r, lastRoom)),
      runs,
    )}`,
  );
  // The long pole: the bundle that finished last in the runs that finished, and the bundles runs were still short of.
  const lastIn = new Map<string, number>();
  const short = new Map<string, number>();
  for (const r of results) {
    if (r.allDay)
      for (const b of BUNDLES)
        if (r.bundleDays[b.id] === r.allDay)
          lastIn.set(b.id, (lastIn.get(b.id) ?? 0) + 1);
    for (const b of BUNDLES)
      if (!(b.id in r.bundleDays)) short.set(b.id, (short.get(b.id) ?? 0) + 1);
  }
  const top = (m: Map<string, number>) =>
    [...m]
      .sort((a, b) => b[1] - a[1])
      .slice(0, 6)
      .map(([id, n]) => `${id} ${n}`)
      .join(", ") || "none";
  console.log(`  last bundle done, by runs: ${top(lastIn)}`);
  console.log(`  bundles runs were still short of at the end: ${top(short)}`);
  const ends = results.flatMap((r) => r.dayEnds);
  console.log(
    `  day ends before bed: median ${clockText(Math.round(median(ends)))}, latest ${clockText(Math.max(...ends))}`,
  );
  console.log(
    `  pass-outs per run: median ${median(results.map((r) => r.passOuts))}`,
  );
  console.log(
    `  withered crops per run: median ${median(results.map((r) => r.withered))}`,
  );
  console.log(
    `  sprinklers at the end: median ${median(results.map((r) => r.sprinklers))}, first placed on day ${spread(
      results.flatMap((r) =>
        r.firstSprinklerDay ? [r.firstSprinklerDay] : [],
      ),
      runs,
    )}`,
  );
  for (const season of [0, 1, 2, 3, 4, 5]) {
    const money = results.flatMap((r) =>
      r.moneyAtSeasonEnd.slice(season, season + 1),
    );
    console.log(
      `  money at end of season ${season + 1}: ${
        money.length === 0
          ? "no run got there"
          : `median ${median(money)}, range ${Math.min(...money)} to ${Math.max(...money)}, quartiles ${quantile(money, 0.25)} to ${quantile(money, 0.75)}, ${money.length} runs`
      }`,
    );
  }
  // Money by source and sink, season by season: the median over runs of each bucket, and the
  // total over all runs. Other buckets are folded into "other"; the detail follows on its own line.
  const med = (rows: Flows[], keys: readonly string[]) =>
    keys.map((k) => `${k} ${median(rows.map((f) => f[k] ?? 0))}`).join(", ");
  for (const season of [0, 1, 2, 3, 4, 5]) {
    const done = results.filter((r) => season < r.incomeBySeason.length);
    if (done.length === 0) continue;
    const inc = done.map((r) => collapse(r.incomeBySeason[season] as Flows));
    const out = done.map((r) => collapse(r.spendBySeason[season] as Flows));
    const label = `season ${season + 1} (${done.length} runs)`;
    console.log(
      `  income ${label}, median per run: ${med(inc, INCOME_BUCKETS)}; all: ${median(inc.map(sumOf))}`,
    );
    console.log(
      `  spending ${label}, median per run: ${med(out, SINK_BUCKETS)}; all: ${median(out.map(sumOf))}`,
    );
    const total = (rows: Flows[]) => rows.reduce((n, f) => n + sumOf(f), 0);
    // Unaccounted: start + income - spending - end, per run, should be 0.
    const gap = done.map((r, i) => {
      const start =
        season === 0
          ? r.startMoney
          : (r.moneyAtSeasonEnd[season - 1] as number);
      return (
        start +
        (inc[i] ? sumOf(inc[i] as Flows) : 0) -
        sumOf(out[i] as Flows) -
        (r.moneyAtSeasonEnd[season] as number)
      );
    });
    console.log(
      `  unaccounted ${label}: median ${median(gap)}, range ${Math.min(...gap)} to ${Math.max(...gap)}; totals over all runs: income ${total(inc)}, spending ${total(out)}`,
    );
    const detail = new Map<string, number>();
    for (const r of done)
      for (const [sign, f] of [
        ["in ", r.incomeBySeason[season]],
        ["out ", r.spendBySeason[season]],
      ] as const)
        for (const [k, v] of Object.entries(f as Flows))
          if (k.startsWith("other ("))
            detail.set(sign + k, (detail.get(sign + k) ?? 0) + v);
    console.log(
      `  other detail ${label}, total over runs: ${
        [...detail]
          .sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))
          .slice(0, 6)
          .map(([k, v]) => `${k} ${v}`)
          .join(", ") || "none"
      }`,
    );
  }
}
