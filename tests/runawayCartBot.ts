// A test player for The Runaway Cart: it searches for jumps that get through,
// picking the middle of each window, then replays them with timing errors.
// Jumps are kept by place, not time, as a player reads the road.
import {
  STEP,
  newCart,
  stepCart,
  type Cart,
  type Ride,
  type Tuning,
} from "../src/core/runawaycart";
import { seeded } from "../src/core/rng";

export interface Jump {
  x: number; // where the press is made
  speed: number;
  hold: number; // steps held
}

export interface World {
  ride: Ride;
  tuning: Tuning;
  easy?: boolean;
  /** "ring" must ring every bell, "miss" must ring none. */
  bells?: "ring" | "miss";
  /** Start from this signal post. */
  post?: number;
  /** Catch every pie on the way. */
  pies?: boolean;
}

const HOLDS = [1, 10, 18, 48];
const idle = { held: false, pressed: false };

/** Where this attempt began: what lies behind it cannot be missed. */
const from = (w: World) => w.ride.posts[w.post ?? -1]?.x ?? 0;

const failed = (w: World, c: Cart) =>
  !!c.out ||
  (w.bells === "miss" && c.bells.length > 0) ||
  (w.bells === "ring" &&
    w.ride.bells.some(
      (b) => b.x > from(w) && c.x > b.x + 1 && !c.bells.includes(b.id),
    )) ||
  (!!w.pies &&
    w.ride.pies.some(
      (p) => p.x > from(w) && c.x > p.x + 1 && !c.pies.includes(p.id),
    ));

/** Runs on without pressing until trouble, `until` or the finish. */
function coast(w: World, from: Cart, until: number) {
  const cart = { ...from };
  const trail: Cart[] = [];
  while (cart.x < until && cart.x < w.ride.finish) {
    if (cart.grounded) {
      trail.push({ ...cart });
      if (trail.length > 180) trail.shift();
    }
    stepCart(w.ride, cart, idle, w.tuning, w.easy);
    if (failed(w, cart)) return { x: cart.x, ok: false, trail };
  }
  return { x: cart.x, ok: true, trail };
}

/** Jumps from a spot and returns the landing, or null. */
function jump(w: World, from: Cart, hold: number): Cart | null {
  const cart = { ...from };
  let i = 0;
  do {
    stepCart(
      w.ride,
      cart,
      { held: i < hold, pressed: i === 0 },
      w.tuning,
      w.easy,
    );
    i++;
  } while (!cart.out && !cart.grounded && i < 600);
  return failed(w, cart) || !cart.grounded ? null : cart;
}

export interface Plan {
  jumps: Jump[] | null;
  /** The furthest trouble met, for finding a bad spot. */
  stuck: number;
}

export function solve(w: World): Plan {
  const dead = new Set<string>();
  let budget = 1500;
  let stuck = 0;
  const search = (spot: Cart): Jump[] | null => {
    const key = `${Math.round(spot.x * 4)},${Math.round(spot.y * 4)},${Math.round(spot.vx * 4)}`;
    if (dead.has(key) || budget-- <= 0) return null;
    const run = coast(w, spot, Infinity);
    if (run.ok) return [];
    stuck = Math.max(stuck, run.x);
    const windows: { from: Cart; land: Cart; hold: number; size: number }[] =
      [];
    for (const hold of HOLDS) {
      let group: { from: Cart; land: Cart }[] = [];
      const close = () => {
        if (group.length)
          windows.push({
            ...group[Math.floor(group.length / 2)]!,
            hold,
            size: group.length,
          });
        group = [];
      };
      for (let i = 0; i < run.trail.length; i += 3) {
        const from = run.trail[i]!;
        const land = jump(w, from, hold);
        // It must get past the trouble, or further along than before.
        const good =
          land &&
          land.x > spot.x + 0.5 &&
          coast(w, land, run.x + 1).x > run.x + 0.5;
        if (good) group.push({ from, land });
        else close();
      }
      close();
    }
    // Wide windows first; people tap or hold right down, so those win ties.
    const worth = (c: { size: number; hold: number }) =>
      c.size + (c.hold === 1 || c.hold === 48 ? 5 : 0);
    windows.sort((a, b) => worth(b) - worth(a) || b.from.x - a.from.x);
    for (const c of windows.slice(0, 5)) {
      const rest = search(c.land);
      if (rest)
        return [{ x: c.from.x, speed: c.from.vx, hold: c.hold }, ...rest];
    }
    dead.add(key);
    return null;
  };
  return { jumps: search(newCart(w.ride, w.tuning, w.post)), stuck };
}

/** Plays a list of jumps from `cart` until `until`, trouble or the finish. */
export function replay(
  w: World,
  jumps: Jump[],
  cart = newCart(w.ride, w.tuning),
  until = Infinity,
  each?: (c: Cart, next: number) => void,
): Cart {
  let next = 0;
  let release = 0;
  for (
    let step = 0;
    !cart.out && cart.x < until && cart.x < w.ride.finish;
    step++
  ) {
    let pressed = false;
    if (next < jumps.length && cart.x >= jumps[next]!.x - 1e-9) {
      release = step + jumps[next]!.hold;
      pressed = true;
      next++;
    }
    stepCart(w.ride, cart, { held: step < release, pressed }, w.tuning, w.easy);
    each?.(cart, next);
  }
  return cart;
}

function shaker(ms: number) {
  const rng = seeded(7);
  const off = () => ((rng() * 2 - 1) * ms) / 1000;
  return (j: Jump): Jump => ({
    x: j.x + off() * j.speed,
    speed: j.speed,
    hold: Math.max(1, j.hold + (j.hold > 1 ? Math.round(off() / STEP) : 0)),
  });
}

/** Share of runs that finish when each press and release is off by up to `ms`. */
export function forgiveness(
  w: World,
  jumps: Jump[],
  ms: number,
  trials = 100,
): number {
  const shake = shaker(ms);
  let won = 0;
  for (let i = 0; i < trials; i++) if (!replay(w, jumps.map(shake)).out) won++;
  return won / trials;
}

/**
 * Of the runs that get as far as the first bell with presses off by up to
 * `ms`, the share that ring it. A fall before it says nothing about the bell.
 */
export function firstBell(w: World, jumps: Jump[], ms: number, trials = 100) {
  const shake = shaker(ms);
  const bell = w.ride.bells[0]!;
  let reached = 0;
  let rung = 0;
  for (let i = 0; i < trials; i++) {
    const end = replay(w, jumps.map(shake), undefined, bell.x + 1);
    if (end.out) continue;
    reached++;
    if (end.bells.includes(bell.id)) rung++;
  }
  return rung / reached;
}

/**
 * For each jump alone: the share of tries that crash before the next one is
 * made good, when only that jump is off by up to `ms`.
 */
export function spots(w: World, jumps: Jump[], ms: number, trials = 40) {
  // The cart as it stood a little before each press.
  const before: Cart[] = [];
  replay(w, jumps, undefined, Infinity, (c, next) => {
    const j = jumps[next];
    if (j && c.grounded && c.x < j.x - (j.speed * ms) / 1000 - 0.1)
      before[next] = { ...c };
  });
  const shake = shaker(ms);
  return jumps.map((j, i) => {
    // A jump pressed straight off a landing shares the state of the one before.
    let k = i;
    while (k > 0 && !before[k]) k--;
    // Play on to the jump after next: both this one and the next must be good.
    const until = (jumps[i + 2]?.x ?? j.x + 31) - 1;
    let lost = 0;
    for (let n = 0; n < trials; n++) {
      const tried = jumps.slice(k);
      tried[i - k] = shake(j);
      const from = { ...(before[k] ?? newCart(w.ride, w.tuning)) };
      if (replay(w, tried, from, until).out) lost++;
    }
    return { x: Math.round(j.x), fail: lost / trials };
  });
}
