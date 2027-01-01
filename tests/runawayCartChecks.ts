// What the bot has to prove of each ride of The Runaway Cart. The rides are
// shared out over test files, which vitest runs side by side.
import { expect, it } from "vitest";
import content from "../src/content/runaway-cart.json";
import {
  STEP,
  buildRide,
  type Ride,
  type RideData,
} from "../src/core/runawaycart";
import {
  firstBell,
  forgiveness,
  replay,
  solve,
  spots,
  type Jump,
  type World,
} from "./runawayCartBot";

export const { tuning, rules } = content;
export const rides = content.rides as RideData[];
export const cellar = content.cellar as RideData;

const FIRST = "The Pit Head";
const CELLAR = "The Root Cellar";
const FLOORS: Record<string, number> = {
  "The Pit Head": 0.9,
  "The Water Wheels": 0.5,
  "The Hanging Track": 0.4,
  "The Last Mile": 0.35,
  "The Root Cellar": 0.9,
};
const SECONDS: Record<string, [number, number]> = {
  "The Last Mile": [70, 80],
  "The Root Cellar": [45, 60],
};
/**
 * The longest stretch with nothing to press, in seconds, for each ride as it
 * stands, so that it cannot creep back.
 */
const QUIET: Record<string, number> = {
  "The Pit Head": 3.4,
  "The Long Drop": 5.7,
  "The Water Wheels": 3.2,
  "The Bell Line": 3.2,
  "The Hanging Track": 3.2,
  "The Last Mile": 3,
  "The Root Cellar": 17,
};
/** The new rides are proved from their posts in every way too. */
const EVERY_WAY_FROM_POSTS = ["The Last Mile", "The Root Cellar"];

export const find = (name: string) =>
  [...rides, cellar].find((r) => r.name === name)!;

const bellsOf = (ride: Ride) =>
  ride.bells.length ? (["ring", "miss"] as const) : [undefined];

/**
 * The share of runs that finish with presses off by 60 ms. With bells, the
 * road where they are missed, unless `bells` asks for the one where they ring.
 */
export function rateOf(name: string, bells: "ring" | "miss" = "miss") {
  const key = `${name} ${bells}`;
  let known = rated.get(key);
  if (!known) rated.set(key, (known = measure(name, bells)));
  return known;
}

/** Each road is measured once for each test file. */
const rated = new Map<string, ReturnType<typeof measure>>();

function measure(name: string, bells: "ring" | "miss") {
  const ride = buildRide(find(name).road, tuning);
  const w: World = {
    ride,
    tuning,
    bells: ride.bells.length ? bells : undefined,
  };
  const plan = solve(w).jumps!;
  const rate = forgiveness(w, plan, 60);
  const carrots = replay(w, plan).carrots.length;
  return { w, plan, rate, carrots };
}

const worstSpot = (w: World, plan: Jump[]) =>
  spots(w, plan, 60).sort((a, b) => b.fail - a.fail)[0]!;

/** A rung bell is a reward: the road after it is kinder and richer. */
function checkBells(name: string): void {
  it(`${name} rewards a rung bell`, () => {
    const rung = rateOf(name, "ring");
    const missed = rateOf(name);
    expect(rung.rate).toBeGreaterThanOrEqual(missed.rate);
    expect(rung.carrots).toBeGreaterThan(missed.carrots);
    const spot = worstSpot(rung.w, rung.plan);
    expect(spot.fail, `spot ${spot.x}`).toBeLessThanOrEqual(0.25);
    expect(quietOf(rung.w, rung.plan), "quiet stretch").toBeLessThanOrEqual(4);
    expect(firstBell(rung.w, rung.plan, 60)).toBeGreaterThanOrEqual(0.75);
    console.log(
      `${name}: 60 ms ${rung.rate} rung, ${missed.rate} missed; ` +
        `carrots ${rung.carrots} rung, ${missed.carrots} missed; ` +
        `quiet rung ${quietOf(rung.w, rung.plan).toFixed(2)} s`,
    );
  }, 60_000);
}

/**
 * The longest time the cart rolls with nothing to press: from a landing (or
 * the start) to the next press, or to the finish. The stretch after each
 * signal post is a breather and does not count.
 */
function quietOf(w: World, plan: Jump[]): number {
  let longest = 0;
  let since = 0;
  let step = 0;
  let made = 0;
  let flying = false;
  let post = -1;
  let breather = false;
  const end = () => {
    if (!breather) longest = Math.max(longest, step * STEP - since);
    breather = false;
  };
  replay(w, plan, undefined, Infinity, (c, next) => {
    step++;
    if (next > made) {
      end();
      made = next;
      flying = true;
    }
    if (flying && c.grounded) {
      flying = false;
      since = step * STEP;
    }
    if (c.post > post) {
      post = c.post;
      breather = true;
    }
  });
  if (!flying) end();
  return longest;
}

export function checkRide(name: string): void {
  if (find(name).road.some((line) => /(^| )B/.test(line))) checkBells(name);
  it(`${name} can be finished every way`, () => {
    const ride = buildRide(find(name).road, tuning);
    const row: Record<string, string> = {};
    const bells = bellsOf(ride);
    const [least, most] = SECONDS[name] ?? [60, 76];
    const posts = ride.posts.map((_, i) => i);
    for (const easy of [false, true])
      for (const bell of bells)
        for (const pies of [false, true]) {
          const w: World = { ride, tuning, easy, bells: bell, pies };
          const label = `${easy ? "easier" : "standard"} ${bell ?? ""} ${pies ? "pies" : ""}`;
          const { jumps, stuck } = solve(w);
          expect(jumps, `${label}: stuck at ${stuck}`).not.toBeNull();
          let steps = 0;
          const end = replay(w, jumps!, undefined, Infinity, () => steps++);
          expect(end.out, label).toBe("");
          expect(end.x).toBeGreaterThanOrEqual(ride.finish);
          if (pies) expect(end.pies).toHaveLength(2);
          const seconds = steps * STEP;
          expect(seconds, label).toBeGreaterThan(least);
          expect(seconds, label).toBeLessThan(most);
          if (!easy && !pies) {
            row[`${bell ?? ""} s`] = seconds.toFixed(0);
            row[`${bell ?? ""} jumps`] = String(jumps!.length);
          }
          if (EVERY_WAY_FROM_POSTS.includes(name))
            for (const post of posts)
              expect(
                solve({ ...w, post }).jumps,
                `${label} from post ${post}`,
              ).not.toBeNull();
        }
    if (!EVERY_WAY_FROM_POSTS.includes(name))
      for (const post of posts)
        expect(
          solve({ ride, tuning, post }).jumps,
          `from post ${post}`,
        ).not.toBeNull();

    const { w, plan, rate } = rateOf(name);
    const worst = spots(w, plan, 60)
      .sort((a, b) => b.fail - a.fail)
      .slice(0, 2);
    expect(rate).toBeGreaterThanOrEqual(FLOORS[name] ?? 0.45);
    expect(worst[0]?.fail ?? 0, `spot ${worst[0]?.x}`).toBeLessThanOrEqual(
      0.25,
    );
    // The first ride is the most forgiving. The hidden one is a treat.
    if (name !== FIRST && name !== CELLAR)
      expect(rateOf(FIRST).rate).toBeGreaterThan(rate + 0.2);

    row["60ms"] = `${Math.round(rate * 100)}%`;
    row.worst = worst
      .map((s) => `x${s.x}: ${Math.round(s.fail * 100)}%`)
      .join(", ");
    const marks = [
      ...ride.track.flatMap((p) => [p.x0, p.x1]),
      ...[...ride.carrots, ...ride.pies, ...ride.bells].map((o) => o.x),
      ...ride.posts.map((p) => p.x),
    ]
      .filter((x) => x <= ride.finish)
      .sort((a, b) => a - b);
    const quiet = quietOf(w, plan);
    row["quiet s"] = quiet.toFixed(2);
    expect(quiet, "longest quiet stretch").toBeLessThanOrEqual(QUIET[name]!);
    row.bare = Math.max(...marks.slice(1).map((x, i) => x - marks[i]!)).toFixed(
      1,
    );
    console.table({ [name]: row });
  }, 60_000);
}
