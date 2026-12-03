/**
 * Tilled soil wear (note 119 step 12.16): the clods a hoe throws and the prints a walk
 * leaves on dug beds. Look only: nothing here is saved, the marks are passing effects.
 * Everything is whole pixels, in pixels from a tile's top left corner (clods) or in world
 * pixels (prints), and seeded, so the same tile and time throw the same clods.
 */

/** Pixels walked between two prints (the feet alternate). */
export const PRINT_STRIDE = 6;
/** Prints alive at once; the oldest goes first. */
export const PRINT_CAP = 40;
/** How long a clod takes to hop and land, in ms. */
export const HOP_MS = 260;

/** A hash of three integers to 0..1, the seed of every roll below. */
export function roll(a: number, b: number, c: number): number {
  let h = Math.imul(a | 0, 374761393) ^ Math.imul(b | 0, 668265263);
  h = Math.imul(h ^ Math.imul(c | 0, 2147483647), 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1103515245);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

export interface Clod {
  /** Start and landing, in pixels from the tile's top left corner. */
  x0: number;
  y0: number;
  x1: number;
  y1: number;
  /** Highest point of the hop, in pixels above the straight path. */
  lift: number;
  size: 1 | 2 | 3;
  /** The tilled soil's dark pixel (true) or its lit one. */
  dark: boolean;
  /** Time on the ground before it is gone, ms from the throw (1500 to 3000). */
  life: number;
}

/** 4 to 7 clods thrown from a tile hoed at `time`, settling on and around it. */
export function clodsFor(
  tx: number,
  ty: number,
  time: number,
  ts = 16,
): Clod[] {
  const seed = (Math.floor(time / 10) | 0) ^ (tx * 7919);
  const n = 4 + Math.floor(roll(tx, ty, seed) * 4);
  const out: Clod[] = [];
  for (let i = 0; i < n; i++) {
    const r = (k: number) => roll(tx * 31 + i, ty * 17 + k, seed);
    const size = r(1) < 0.5 ? 1 : r(1) < 0.85 ? 2 : 3;
    out.push({
      x0: Math.floor(ts / 2 + (r(2) - 0.5) * 4),
      y0: Math.floor(ts / 2 + (r(3) - 0.5) * 4),
      // Settles within 3 px outside the tile's edge.
      x1: Math.floor(-3 + r(4) * (ts + 6)),
      y1: Math.floor(-3 + r(5) * (ts + 6)),
      lift: 3 + Math.floor(r(6) * 6),
      size: size as 1 | 2 | 3,
      dark: r(7) < 0.55,
      life: 1500 + Math.floor(r(8) * 1500),
    });
  }
  return out;
}

export interface ClodAt {
  x: number;
  y: number;
  /** 0..1 */
  alpha: number;
}

/** Where a clod is `age` ms after the throw, or undefined once it has gone. */
export function clodAt(c: Clod, age: number): ClodAt | undefined {
  if (age < 0 || age >= c.life) return undefined;
  const u = Math.min(1, age / HOP_MS);
  const arc = 4 * c.lift * u * (1 - u);
  const fade = Math.min(1, (c.life - age) / 700);
  return {
    x: Math.round(c.x0 + (c.x1 - c.x0) * u),
    y: Math.round(c.y0 + (c.y1 - c.y0) * u - arc),
    alpha: fade,
  };
}

export interface Print {
  /** World pixels of the print's top left corner. */
  x: number;
  y: number;
  w: 2 | 3;
  h: 2;
  born: number;
  /** ms until it is gone (6000 to 10000). */
  life: number;
}

/**
 * The print for step number `n` of a walk at world pixel (x, y) facing (fx, fy), a unit
 * step on one axis: the feet alternate a few px to either side of the line walked.
 */
export function printAt(
  x: number,
  y: number,
  fx: number,
  fy: number,
  n: number,
  now: number,
): Print {
  const side = n % 2 === 0 ? -2 : 2;
  const px = Math.round(fy !== 0 ? x + side : x);
  const py = Math.round(fx !== 0 ? y + side : y);
  const r = roll(px, py, n);
  const w = fx !== 0 ? 3 : 2;
  return {
    x: px - 1,
    y: py - 1,
    w: w as 2 | 3,
    h: 2,
    born: now,
    life: 6000 + Math.floor(r * 4000),
  };
}

/** The print's opacity at `now`: firm for the first third, then fading to nothing. */
export function printAlpha(p: Print, now: number): number {
  const age = now - p.born;
  if (age < 0 || age >= p.life) return 0;
  const hold = p.life / 3;
  return age < hold ? 0.85 : (0.85 * (p.life - age)) / (p.life - hold);
}

/** Add a print, dropping the oldest past the cap, and any that have faded. */
export function addPrint(
  list: Print[],
  p: Print,
  now: number,
  cap = PRINT_CAP,
): Print[] {
  const live = list.filter((q) => now - q.born < q.life);
  live.push(p);
  return live.length > cap ? live.slice(live.length - cap) : live;
}
