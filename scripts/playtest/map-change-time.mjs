// Times real map changes (note 128 comment 3): wall time from the travel call to
// the first frame after create, with a CDP CPU profile of each change.
// Run with `npm run dev` going: node scripts/playtest/map-change-time.mjs
// PROFILE=0 skips the CPU profile (it adds some overhead) and prints times only.
// (BASE_URL=http://localhost:4173/ for a production preview; it has no __game
// hook, so the dev server is the normal target.)
import { launch, sleepMs, log } from "./lib.mjs";

const { b, p } = await launch({ fresh: true });
await sleepMs(2000);
const PROFILE = process.env.PROFILE !== "0";
const cdp = await p.context().newCDPSession(p);
await cdp.send("Profiler.enable");
await cdp.send("Profiler.setSamplingInterval", { interval: 200 });

async function change(label, map, entry) {
  if (PROFILE) await cdp.send("Profiler.start");
  const t = await p.evaluate(
    ([m, e]) =>
      new Promise((resolve) => {
        const s = window.__game.scene.getScenes(true)[0];
        const t0 = performance.now();
        let tShut = 0,
          tCreate = 0;
        s.events.once("shutdown", () => (tShut = performance.now() - t0));
        s.events.once("create", () => {
          tCreate = performance.now() - t0;
          requestAnimationFrame(() =>
            requestAnimationFrame(() =>
              resolve({
                fadeOutMs: Math.round(tShut),
                createDoneMs: Math.round(tCreate),
                createMs: Math.round(tCreate - tShut),
                firstFrameMs: Math.round(performance.now() - t0),
              }),
            ),
          );
        });
        s.travel(m, e);
      }),
    [map, entry],
  );
  await sleepMs(800);
  if (!PROFILE) return log(`${label}: ${JSON.stringify(t)}`);
  const { profile } = await cdp.send("Profiler.stop");
  const nodes = new Map(profile.nodes.map((n) => [n.id, n]));
  const dt = profile.timeDeltas;
  const self = new Map();
  profile.samples.forEach((id, i) =>
    self.set(id, (self.get(id) ?? 0) + (dt[i] ?? 0)),
  );
  const key = (n) => {
    const c = n.callFrame;
    return `${c.functionName || "(anon)"} ${c.url.replace(/^.*localhost:\d+/, "")}:${c.lineNumber + 1}`;
  };
  const selfBy = new Map();
  for (const [id, us] of self)
    selfBy.set(key(nodes.get(id)), (selfBy.get(key(nodes.get(id))) ?? 0) + us);
  // Total time: add each sample to every distinct function on its stack.
  const parent = new Map();
  for (const n of profile.nodes)
    for (const c of n.children ?? []) parent.set(c, n.id);
  const totalBy = new Map();
  for (const [id, us] of self) {
    const seen = new Set();
    for (let n = id; n !== undefined; n = parent.get(n)) {
      const k = key(nodes.get(n));
      if (seen.has(k)) continue;
      seen.add(k);
      totalBy.set(k, (totalBy.get(k) ?? 0) + us);
    }
  }
  const top = (m, n) =>
    [...m]
      .sort((a, c) => c[1] - a[1])
      .slice(0, n)
      .map(([k, us]) => `    ${(us / 1000).toFixed(0).padStart(5)} ms  ${k}`)
      .join("\n");
  log(`${label}: ${JSON.stringify(t)}`);
  log("  top self time:\n" + top(selfBy, 12));
  log("  top total time:\n" + top(totalBy, 30));
}

// STEPS="forest:from_farm;farm:from_forest" times those changes instead of the usual list.
const stepsList = process.env.STEPS
  ? process.env.STEPS.split(";").map((t) => [t, ...t.split(":")])
  : [
      ["farm -> hearthwell", "hearthwell", "from_farm"],
      ["hearthwell -> general-store", "general-store", "door"],
      ["general-store -> hearthwell", "hearthwell", "from_general-store"],
      ["hearthwell -> farm", "farm", "from_hearthwell"],
      ["farm -> house", "house", "door"],
      ["house -> farm", "farm", "from_house"],
      ["farm -> hearthwell (2nd, warm)", "hearthwell", "from_farm"],
    ];
for (const [l, m, e] of stepsList) await change(l, m, e);

await b.close();
