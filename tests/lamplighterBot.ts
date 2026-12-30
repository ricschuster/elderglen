// A test player for The Lamplighter: it searches for jumps that get through,
// picking the middle of each window, then can replay them with timing errors.
import {
  STEP,
  cloneHero,
  stepHero,
  type Hero,
  type Level,
  type Tuning,
} from "../src/core/lamplighter";
import { seeded } from "../src/core/rng";

export interface Jump {
  at: number; // step number of the press
  hold: number; // steps held
}

export interface World {
  level: Level;
  tuning: Tuning;
  wind: number;
  goal: number;
  /** Also catch every moth on the way. */
  moths?: boolean;
}

const missed = (w: World, h: Hero) =>
  w.level.moths.some((m) => h.x > m.x + 1 && !h.moths.includes(m.id));

// A tap, two part holds and a full hold, held well past the end of the rise.
const HOLDS = [1, 10, 18, 48];

interface Spot {
  hero: Hero;
  step: number;
}

/** Runs on without pressing until the hero goes out or reaches the goal. */
function coast(w: World, spot: Spot): { x: number; trail: Spot[] } {
  const hero = cloneHero(spot.hero);
  let step = spot.step;
  const trail: Spot[] = [];
  const idle = { held: false, pressed: false };
  while (!hero.out && hero.x < w.goal) {
    trail.push({ hero: cloneHero(hero), step });
    stepHero(w.level, hero, idle, w.tuning, w.wind);
    step++;
    if (w.moths && missed(w, hero)) return { x: hero.x, trail };
  }
  return { x: hero.out ? hero.x : Infinity, trail };
}

/** Jumps from a spot and returns the landing, or null. */
function jump(w: World, spot: Spot, hold: number): Spot | null {
  const hero = cloneHero(spot.hero);
  let i = 0;
  do {
    stepHero(
      w.level,
      hero,
      { held: i < hold, pressed: i === 0 },
      w.tuning,
      w.wind,
    );
    i++;
  } while (!hero.out && !hero.grounded && i < 600);
  if (w.moths && missed(w, hero)) return null;
  return hero.out || !hero.grounded ? null : { hero, step: spot.step + i };
}

export function solve(w: World, start: Hero): Jump[] | null {
  const dead = new Set<string>();
  let budget = 4000;
  const search = (spot: Spot): Jump[] | null => {
    const key = `${Math.round(spot.hero.x * 8)},${spot.hero.y},${spot.hero.moths.length}`;
    if (dead.has(key) || budget-- <= 0) return null;
    const run = coast(w, spot);
    if (run.x === Infinity) return [];
    // Jumps that start in the last second and a half before the trouble.
    const tries = run.trail.slice(-180).filter((s) => s.hero.grounded);
    const windows: { from: Spot; land: Spot; hold: number; size: number }[] =
      [];
    for (const hold of HOLDS) {
      let group: { from: Spot; land: Spot }[] = [];
      const close = () => {
        if (group.length)
          windows.push({
            ...group[Math.floor(group.length / 2)]!,
            hold,
            size: group.length,
          });
        group = [];
      };
      for (let i = 0; i < tries.length; i += 2) {
        const from = tries[i]!;
        const land = jump(w, from, hold);
        // It must get past the trouble, or further along than before.
        const good =
          land &&
          land.hero.x > spot.hero.x + 0.5 &&
          coast(w, land).x > run.x + 0.5;
        if (good) group.push({ from, land });
        else close();
      }
      close();
    }
    // Wide windows first; among equals, the later jump.
    // People tap or hold right down, so those win unless a part hold is far better.
    const worth = (c: { size: number; hold: number }) =>
      c.size + (c.hold === 1 || c.hold === 48 ? 8 : 0);
    windows.sort((a, b) => worth(b) - worth(a) || b.from.step - a.from.step);
    for (const c of windows.slice(0, 8)) {
      const rest = search(c.land);
      if (rest) return [{ at: c.from.step, hold: c.hold }, ...rest];
    }
    dead.add(key);
    return null;
  };
  return search({ hero: cloneHero(start), step: 0 });
}

/** Plays a list of jumps. Returns whether the goal was reached. */
export function replay(w: World, start: Hero, jumps: Jump[]): boolean {
  const hero = cloneHero(start);
  let next = 0;
  let release = 0;
  for (let step = 0; !hero.out && hero.x < w.goal; step++) {
    let pressed = false;
    while (next < jumps.length && jumps[next]!.at <= step) {
      release = step + jumps[next]!.hold;
      pressed = true;
      next++;
    }
    stepHero(
      w.level,
      hero,
      { held: step < release, pressed },
      w.tuning,
      w.wind,
    );
  }
  return !hero.out;
}

/** Share of runs that finish when each press and release is off by up to `ms`. */
export function forgiveness(
  w: World,
  start: Hero,
  jumps: Jump[],
  ms: number,
  trials = 200,
): number {
  const rng = seeded(7);
  const off = () => Math.round(((rng() * 2 - 1) * ms) / 1000 / STEP);
  let won = 0;
  for (let i = 0; i < trials; i++) {
    const shaken = jumps.map((j) => ({
      at: j.at + off(),
      hold: Math.max(1, j.hold + (j.hold > 1 ? off() : 0)),
    }));
    if (replay(w, start, shaken)) won++;
  }
  return won / trials;
}
