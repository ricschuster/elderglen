/**
 * Ambient movement (note 119 step 11.7, part B): water glints, lily pads that bob, a wind
 * that sways canopies and grass in gusts, butterflies over the meadows and birds that fly
 * off when the player comes near. Look only: pure rules, free of Phaser and the DOM, all
 * seeded and all a function of a clock in ms, so a frozen clock gives the same picture.
 *
 * Every offset is in whole pixels and nothing turns: a turned sprite drew with holes in
 * the depth sorted world (Phaser 4.2.1, note 119 step 11.7a). The wind's offset is added
 * to the touch wobble's (`src/core/touchmotion.ts`) on the same split sprite.
 */

import type { Band } from "./touchmotion";

/** A seed from a text (the map id), FNV-1a. */
export function seedOf(text: string): number {
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return h >>> 0;
}

/** A stable number from 0 to 1 for a seed and up to three integers. */
export function hash01(seed: number, a: number, b = 0, c = 0): number {
  let h = (seed ^ Math.imul(a | 0, 0x27d4eb2d)) | 0;
  h = Math.imul(h ^ (h >>> 15), 0x85ebca6b) ^ Math.imul(b | 0, 0x165667b1);
  h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35) ^ Math.imul(c | 0, 0x9e3779b1);
  h = Math.imul(h ^ (h >>> 16), 0x7feb352d);
  return ((h ^ (h >>> 15)) >>> 0) / 0x100000000;
}

const TAU = Math.PI * 2;

// ---------------------------------------------------------------- wind

/** What sways: a tree's crown, or a weed, grass tuft or bush. */
export type SwayKind = "tree" | "grass";

/**
 * Placeholder numbers (note 119 step 11.7b). A gust is a band `band` px either side of
 * its front, slanted by `slant` px of x per px of y, that crosses the map at `speed` px a
 * second, west to east or east to west. Between gusts the air is calm for `calmMs` to
 * three times that. In the band a weed or tuft leans 1 px, with a small flutter. Trees
 * move by their own rule (`WindField.crown`, `CROWN`).
 */
export const WIND = {
  speed: 170,
  band: 80,
  slant: 0.35,
  calmMs: 7000,
  flutterMs: 650,
  amp: { tree: 1, grass: 1 } as Readonly<Record<SwayKind, number>>,
} as const;

/**
 * A tree's crown (note 146 G9, note 163): it leans 1 px and comes back, each tree in its
 * own time. The lean runs down the crown from the top row as a ripple, holds a moment and
 * goes back the same way (`rippleSteps`). Each `slotMs` a tree leans once with `odds`;
 * `full` is the share of leans that run all the way down to the still rows, the rest stop
 * part way. A passing gust leans `gust` of the trees it reaches, its way. Rain and storm
 * are livelier. Placeholder numbers.
 */
export const CROWN = {
  calm: { slotMs: 12000, odds: 0.3, full: 0.4, gust: 0.4 },
  rain: { slotMs: 8500, odds: 0.55, full: 0.8, gust: 0.55 },
  storm: { slotMs: 6500, odds: 0.8, full: 1, gust: 0.7 },
  /** The time a lean has to itself; the ripple is over by its end. */
  leanMs: [3000, 4800] as const,
  /** The ripple's time from the top row to the still rows; a lean stopping part way takes less. */
  runMs: 900,
  /** How long a lean stays at its furthest. */
  holdMs: [500, 1500] as const,
  /** A clump of rows moves up to this much off its place in the ripple. */
  jitterMs: 70,
  /** The most rows that move as one. */
  clumpRows: 4,
  /** A tree's own delay after a gust reaches it, up to this. */
  gustLagMs: 700,
  /** An own lean keeps this far from a gust's lean, so the two never meet. */
  gapMs: 400,
  /** Where a part way lean and a full one stop, as shares of the bending rows. */
  topShare: 0.4,
  stillFrom: 0.7,
} as const;

/** One lean of one tree: when it starts, its time, its way, and whether it runs all the way down. */
export interface CrownLean {
  start: number;
  ms: number;
  dir: 1 | -1;
  full: boolean;
}

const within = (l: CrownLean, t: number): boolean =>
  t >= l.start && t < l.start + l.ms;

/** How the crown is drawn from `at` ms into a lean until the next step. */
export interface RippleStep {
  at: number;
  bands: Band[];
}

/**
 * The ripple of one lean (note 163) over the rows `top` to `bottom - 1`, the last of
 * which is by the trunk: the rows the lean reaches are cut into clumps of 1 to
 * `clumpRows`, each moving 1 px at its own moment, the top one first, and back again in
 * the same order after the hold. The steps are every change of the picture, the first at
 * 0 and the last at rest, so a frame only has to find its step. `seed` is the tree's and
 * the lean's own.
 */
export function rippleSteps(
  top: number,
  bottom: number,
  lean: CrownLean,
  seed: number,
): RippleStep[] {
  const span = bottom - top;
  const still: RippleStep = {
    at: 0,
    bands: span > 0 ? [{ from: top, to: bottom, dx: 0 }] : [],
  };
  if (span < 2) return [still];
  const fullRows = Math.max(1, Math.round(span * CROWN.stillFrom));
  const rows = lean.full
    ? fullRows
    : Math.max(1, Math.round(span * CROWN.topShare));
  const run = (CROWN.runMs * rows) / fullRows;
  const jitter = CROWN.jitterMs;
  // A short crown still moves in at least three steps.
  const most = Math.min(CROWN.clumpRows, Math.max(1, Math.floor(rows / 3)));
  const clumps: { from: number; to: number; on: number; off: number }[] = [];
  let lastOn = 0;
  for (let from = 0, i = 0; from < rows; i++) {
    const to = Math.min(rows, from + 1 + Math.floor(hash01(seed, i, 1) * most));
    const at = (run * from) / rows;
    const on =
      i === 0
        ? 0
        : Math.max(20, Math.round(at + (hash01(seed, i, 2) * 2 - 1) * jitter));
    lastOn = Math.max(lastOn, on);
    clumps.push({ from, to, on, off: at });
    from = to;
  }
  const [lo, hi] = CROWN.holdMs;
  const hold = Math.min(
    lo + (hi - lo) * hash01(seed, 0, 3),
    lean.ms - 2 * CROWN.runMs - 3 * jitter,
  );
  clumps.forEach((c, i) => {
    const late = i === 0 ? 0 : 20 + hash01(seed, i, 4) * 2 * jitter;
    c.off = Math.round(lastOn + hold + c.off + late);
  });
  // Only neighbouring clumps may go out of order, so the edge stays in few pieces.
  for (const edge of ["on", "off"] as const)
    for (let i = 2, before = 0; i < clumps.length; i++) {
      before = Math.max(before, clumps[i - 2]![edge]);
      clumps[i]![edge] = Math.max(clumps[i]![edge], before);
    }
  const times = [...new Set(clumps.flatMap((c) => [c.on, c.off]))].sort(
    (a, b) => a - b,
  );
  return times.map((at) => {
    const bands: Band[] = [];
    const add = (from: number, to: number, dx: number) => {
      const last = bands[bands.length - 1];
      if (last && last.dx === dx) last.to = to;
      else if (to > from) bands.push({ from, to, dx });
    };
    for (const c of clumps)
      add(top + c.from, top + c.to, at >= c.on && at < c.off ? lean.dir : 0);
    add(top + rows, bottom, 0);
    return { at, bands };
  });
}

/** The step of a ripple that draws `u` ms into its lean, or undefined while the crown is whole. */
export function rippleAt(
  steps: readonly RippleStep[],
  u: number,
): Band[] | undefined {
  let i = steps.length - 1;
  while (i >= 0 && steps[i]!.at > u) i--;
  const bands = steps[i]?.bands;
  return bands?.some((b) => b.dx !== 0) ? bands : undefined;
}

/**
 * Whether a tree's picture stands still in the wind: a bare winter crown. The pine and
 * the yew keep their needles and move.
 */
export function crownStill(key: string): boolean {
  return /-winter\b/.test(key) && !/-(pine|yew)-/.test(key);
}

/** One gust: when it starts (ms), how long its front takes to cross, and its way. */
export interface Gust {
  start: number;
  travel: number;
  dir: 1 | -1;
}

/** The wind over one map: seeded gusts, each a band crossing the map, calm between. */
export class WindField {
  /** Time from one gust's slot to the next's (ms). */
  readonly cycle: number;
  readonly travel: number;

  constructor(
    readonly seed: number,
    /** The map's size in pixels. */
    readonly width: number,
    readonly height: number,
  ) {
    this.travel =
      ((width + WIND.slant * height + 2 * WIND.band) / WIND.speed) * 1000;
    this.cycle = this.travel + 2 * WIND.calmMs;
  }

  /**
   * The gust of slot `n`: it starts somewhere in the first half of its slot's slack, so
   * the calm between two gusts runs from `calmMs` to three times that.
   */
  gust(n: number): Gust {
    const slack = this.cycle - this.travel;
    return {
      start: n * this.cycle + hash01(this.seed, n, 1) * slack * 0.5,
      travel: this.travel,
      dir: hash01(this.seed, n, 2) < 0.5 ? 1 : -1,
    };
  }

  /** The gust blowing at `t`, if one is. */
  gustAt(t: number): Gust | undefined {
    const g = this.gust(Math.floor(t / this.cycle));
    return t >= g.start && t < g.start + g.travel ? g : undefined;
  }

  /** Whether any gust blows at `t` (calm costs nothing a frame). */
  live(t: number): boolean {
    return this.gustAt(t) !== undefined;
  }

  /** How strong the gust is at map pixel (x, y) at `t`: 0 to 1, signed by its way. */
  strength(t: number, x: number, y: number): number {
    const g = this.gustAt(t);
    if (!g) return 0;
    const along = (g.dir === 1 ? x : this.width - x) + WIND.slant * y;
    const front = ((t - g.start) / 1000) * WIND.speed - WIND.band;
    const d = (along - front) / WIND.band;
    if (d <= -1 || d >= 1) return 0;
    return (g.dir * (1 + Math.cos(Math.PI * d))) / 2;
  }

  /** The lean gust `n` gives the tree with its foot at (x, y). */
  private gustLean(n: number, x: number, y: number): CrownLean {
    const g = this.gust(n);
    const along = (g.dir === 1 ? x : this.width - x) + WIND.slant * y;
    const reach = g.start + ((along + WIND.band) / WIND.speed) * 1000;
    const [lo, hi] = CROWN.leanMs;
    return {
      start: reach + hash01(this.seed, x, y, 71 + (n % 97)) * CROWN.gustLagMs,
      ms: lo + (hi - lo) * 0.25 * hash01(this.seed, x, y, 72),
      dir: g.dir,
      full: true,
    };
  }

  /**
   * The lean the crown of the tree with its foot at (x, y) is in at `t`, in the day's
   * weather: a gust's lean, else the tree's own now and then, else none.
   */
  crown(
    t: number,
    x: number,
    y: number,
    weather: string = "sunny",
  ): CrownLean | undefined {
    const air =
      weather === "stormy"
        ? CROWN.storm
        : weather === "rainy"
          ? CROWN.rain
          : CROWN.calm;
    const k = Math.floor(t / this.cycle);
    for (const n of [k, k - 1]) {
      if (hash01(this.seed, x, y, 173 + (n % 97)) >= air.gust) continue;
      const lean = this.gustLean(n, x, y);
      if (within(lean, t)) return lean;
    }
    const phase = hash01(this.seed, x, y, 73) * air.slotMs;
    const slot = Math.floor((t + phase) / air.slotMs);
    const h = (i: number) => hash01(this.seed ^ Math.imul(x, 8191), y, slot, i);
    if (h(74) >= air.odds) return undefined;
    const [lo, hi] = CROWN.leanMs;
    const ms = lo + (hi - lo) * h(75);
    const own: CrownLean = {
      start:
        slot * air.slotMs -
        phase +
        CROWN.gapMs +
        h(76) * (air.slotMs - ms - 2 * CROWN.gapMs),
      ms,
      dir: h(77) < 0.5 ? 1 : -1,
      full: h(78) < air.full,
    };
    if (!within(own, t)) return undefined;
    const near = [k - 1, k, k + 1].some((n) => {
      const g = this.gustLean(n, x, y);
      return (
        own.start < g.start + g.ms + CROWN.gapMs &&
        g.start < own.start + own.ms + CROWN.gapMs
      );
    });
    return near ? undefined : own;
  }

  /**
   * The sideways lean in whole pixels of a weed or tuft whose foot is at (x, y): 0 in the
   * calm, at most 1 in a gust, leaning the way the gust blows.
   */
  sway(t: number, x: number, y: number, kind: SwayKind): number {
    const s = this.strength(t, x, y);
    if (s === 0) return 0;
    const flutter =
      0.85 +
      0.15 * Math.sin((TAU * t) / WIND.flutterMs + (x * 0.37 + y * 0.23) * 0.5);
    const px = Math.round(WIND.amp[kind] * s * flutter);
    return px === 0 ? 0 : px; // no -0
  }
}

// ---------------------------------------------------------------- meadow flowers

/**
 * The meadow flowers' sway (note 119 step 12.23): the baked tufts and wildflowers are
 * drawn into square chunks of `size` map pixels instead of the ground, each picture into
 * the chunk under its foot (bottom middle), with `pad` pixels of room for an overhang, and
 * split in two: the `feet` bottom rows stay, the rest is the head layer, which shifts by
 * the wind's grass lean at the chunk's middle (`WindField.sway`, at most 1 px, 0 in the
 * calm). A few dozen chunk images move, not thousands of sprites.
 */
export const MEADOW_SWAY = { size: 64, pad: 12, feet: 2 } as const;

/** A picture placed on the map: top left and size, in map pixels. */
export interface PlacedPicture {
  x: number;
  y: number;
  width: number;
  height: number;
}

/** One chunk: its top left in map pixels and the indices of the pictures it draws. */
export interface SwayChunk {
  x: number;
  y: number;
  items: number[];
}

/** The pictures grouped into chunks by their foot, in the pictures' order; only chunks with any. */
export function swayChunks(
  pics: readonly PlacedPicture[],
  size: number = MEADOW_SWAY.size,
): SwayChunk[] {
  const by = new Map<string, SwayChunk>();
  pics.forEach((p, i) => {
    const cx = Math.floor((p.x + Math.floor(p.width / 2)) / size);
    const cy = Math.floor((p.y + p.height - 1) / size);
    const key = `${cx},${cy}`;
    let c = by.get(key);
    if (!c) by.set(key, (c = { x: cx * size, y: cy * size, items: [] }));
    c.items.push(i);
  });
  return [...by.values()];
}

/** Rows of a picture that stay put (its stem feet): `feet`, or 1 for a short picture. */
export function swayFeet(height: number): number {
  return height <= 4 ? 1 : MEADOW_SWAY.feet;
}

/** The head layer's offset of a chunk at `t`: the grass lean at its middle, whole px. */
export function chunkSway(
  wind: WindField,
  t: number,
  c: { x: number; y: number },
  size: number = MEADOW_SWAY.size,
): number {
  return wind.sway(t, c.x + size / 2, c.y + size / 2, "grass");
}

// ---------------------------------------------------------------- water

/** Is the map cell (x, y) water. */
export type IsCell = (x: number, y: number) => boolean;

/** One glint spot: its left pixel in map pixels, and its slow on and off. */
export interface Glint {
  x: number;
  y: number;
  /** One on and off in ms, where in it this spot starts, and how long it shows. */
  period: number;
  phase: number;
  on: number;
}

/** Placeholder numbers: about one open water tile in this many carries a glint spot. */
export const GLINT = {
  odds: 4,
  periodMs: [2600, 5200] as const,
  onMs: [450, 850] as const,
  /** A glint keeps this many px clear of a lily pad's middle. */
  padClear: 8,
} as const;

/**
 * The glint spots on a map's water: on open water tiles (water on all four sides, so a
 * 3 px glint never touches the bank), a seeded one in `GLINT.odds`, at a seeded pixel
 * inside the tile, clear of the lily pads.
 */
export function glintSpots(
  width: number,
  height: number,
  ts: number,
  isWater: IsCell,
  seed: number,
  pads: readonly { x: number; y: number }[] = [],
): Glint[] {
  const out: Glint[] = [];
  const lo = (r: readonly [number, number], v: number) =>
    r[0] + (r[1] - r[0]) * v;
  for (let y = 0; y < height; y++)
    for (let x = 0; x < width; x++) {
      if (!isWater(x, y)) continue;
      if (!(
        isWater(x + 1, y) &&
        isWater(x - 1, y) &&
        isWater(x, y + 1) &&
        isWater(x, y - 1)
      ))
        continue;
      if (hash01(seed, x, y, 11) * GLINT.odds >= 1) continue;
      const gx = x * ts + 2 + Math.floor(hash01(seed, x, y, 12) * (ts - 5));
      const gy = y * ts + 2 + Math.floor(hash01(seed, x, y, 13) * (ts - 4));
      if (
        pads.some(
          (p) => Math.abs(p.x - gx - 1) + Math.abs(p.y - gy) < GLINT.padClear,
        )
      )
        continue;
      const period = Math.round(lo(GLINT.periodMs, hash01(seed, x, y, 14)));
      out.push({
        x: gx,
        y: gy,
        period,
        phase: Math.floor(hash01(seed, x, y, 15) * period),
        on: Math.round(lo(GLINT.onMs, hash01(seed, x, y, 16))),
      });
    }
  return out;
}

/**
 * What a glint shows at `t`: 0 nothing, 1 a single pixel (rising and falling), 2 the
 * full 3 px streak (the middle half of its on time).
 */
export function glintFrame(g: Glint, t: number): 0 | 1 | 2 {
  const pos = (((t + g.phase) % g.period) + g.period) % g.period;
  if (pos >= g.on) return 0;
  const rel = pos / g.on;
  return rel < 0.25 || rel >= 0.75 ? 1 : 2;
}

/** A lily pad's bob: 3 to 4.5 s per pad, seeded by its index. */
export function padPeriod(seed: number, index: number): number {
  return 3000 + Math.round(hash01(seed, index, 0, 21) * 1500);
}

/** The pad's offset at `t`: 0 at rest, -1 (a pixel up) for half its slow bob. */
export function padBob(seed: number, index: number, t: number): 0 | -1 {
  const period = padPeriod(seed, index);
  const phase = hash01(seed, index, 0, 22) * period;
  return Math.cos((TAU * (t + phase)) / period) > 0 ? -1 : 0;
}

// ---------------------------------------------------------------- butterflies

/** A meadow patch (tiles), as `meadowPatches` gives them. */
export interface PatchLike {
  kind?: string;
  x: number;
  y: number;
  r: number;
}

/** Placeholder numbers: butterflies a farm, their reach in a patch, their hours. */
export const BUTTERFLY = {
  count: 5,
  /** The wander reaches this share of the patch's radius, flutter included. */
  reach: 0.6,
  flapMs: 110,
  /** Out from 07:00 to 18:00 (clock minutes). */
  hours: [7 * 60, 18 * 60] as const,
} as const;

/** One butterfly: the patch it keeps to and its seeded wander. */
export interface Butterfly {
  patch: PatchLike;
  index: number;
}

/**
 * A few butterflies, one each over seeded patches (none without patches). Pond and open
 * patches come first, then tree patches, edge patches last: canopies and the edge woods
 * hide a butterfly under them.
 */
export function butterflies(
  patches: readonly PatchLike[],
  seed: number,
): Butterfly[] {
  const order = patches
    .map((p, i) => ({
      p,
      k:
        hash01(seed, i, 0, 31) +
        (p.kind === "edge" ? 2 : p.kind === "tree" ? 1 : 0),
    }))
    .sort((a, b) => a.k - b.k);
  return order
    .slice(0, BUTTERFLY.count)
    .map(({ p }, index) => ({ patch: p, index }));
}

/** Whether butterflies are out at clock minute `minutes`. */
export function butterfliesOut(minutes: number): boolean {
  return minutes >= BUTTERFLY.hours[0] && minutes < BUTTERFLY.hours[1];
}

/**
 * Where a butterfly is at `t`, in whole map pixels, its wing frame (0 open, 1 closed)
 * and whether it flies left. A sum of two slow sines each way under the patch's reach,
 * plus a quick 1 px flutter, so it stays inside its meadow.
 */
export function butterflyAt(
  b: Butterfly,
  ts: number,
  seed: number,
  t: number,
): { x: number; y: number; frame: 0 | 1; left: boolean } {
  const h = (k: number) => hash01(seed, b.index, k, 41);
  // Each way under reach / sqrt 2, so the two together stay inside the reach.
  const reach = Math.max(b.patch.r * ts * BUTTERFLY.reach - 2, 0) / Math.SQRT2;
  const w = (k: number) => TAU / (5000 + h(k) * 6000);
  const p = (k: number) => h(k) * TAU;
  const cx = (b.patch.x + 0.5) * ts;
  const cy = (b.patch.y + 0.5) * ts;
  const dx = (s: number) =>
    reach *
    (0.65 * Math.sin(w(1) * s + p(2)) + 0.35 * Math.sin(w(3) * s + p(4)));
  const dy =
    reach * (0.6 * Math.sin(w(5) * t + p(6)) + 0.4 * Math.sin(w(7) * t + p(8)));
  const flutter = Math.round(Math.sin((TAU * t) / 420 + p(9)) * 1.4);
  const flap = Math.floor((t + h(10) * 1000) / (BUTTERFLY.flapMs + h(11) * 40));
  return {
    x: Math.round(cx + dx(t)),
    y: Math.round(cy + dy) + flutter,
    frame: (flap % 2) as 0 | 1,
    left: dx(t + 50) < dx(t),
  };
}

// ---------------------------------------------------------------- birds

/** Placeholder numbers for the birds (note 119 step 11.7b). */
export const BIRD = {
  count: 4,
  /** A bird flies off when the player comes within this many tiles. */
  fleeTiles: 3,
  /** A bird lands only on a perch at least this many tiles from the player. */
  landTiles: 6,
  speed: 160,
  /** Flying off lasts this long (ms), far enough to leave a zoom 2 screen. */
  flyMs: 3000,
  awayMs: [8000, 16000] as const,
  landMs: 1800,
  flapMs: 90,
  /** Out from 06:00 to 20:00 (clock minutes). */
  hours: [6 * 60, 20 * 60] as const,
} as const;

export type BirdMode = "perched" | "fleeing" | "away" | "landing";

/** What a bird looks like this frame. */
export type BirdFrame = "sit" | "peck" | "up" | "down";

export interface BirdView {
  x: number;
  y: number;
  frame: BirdFrame;
  left: boolean;
  visible: boolean;
  mode: BirdMode;
  /** The kind of perch it sits on, or flies to (a bird that is away keeps its last). */
  kind: PerchKind;
  /** The perch's object's sort line (world y), when it sits on an object. */
  sortY?: number;
}

interface Bird {
  mode: BirdMode;
  since: number;
  perch: number;
  x: number;
  y: number;
  /** Flight: from where, which way (px a ms), or the landing's start. */
  fx: number;
  fy: number;
  vx: number;
  vy: number;
  /** Times it has flown off, for its seeded wait. */
  flights: number;
}

/** Whether birds are out at clock minute `minutes`. */
export function birdsOut(minutes: number): boolean {
  return minutes >= BIRD.hours[0] && minutes < BIRD.hours[1];
}

/** What a bird perches on (note 119 step 12.18). */
export type PerchKind = "grass" | "tree" | "fence" | "hedge" | "roof";

/** A perch: the bird's feet in map pixels, and what it is on. */
export interface PerchLike {
  x: number;
  y: number;
  kind?: PerchKind;
  /** For a perch on an object: the world y the object sorts by (the bird draws just over it). */
  sortY?: number;
}

export type Perch = PerchLike & { kind: PerchKind };

/**
 * A picture standing on the map that a bird can perch on the top edge of: a tree crown, a
 * fence post, a hedgerow, the cottage roof. `tops` is, for each picture column, the first
 * opaque row (-1 for an empty column), read from the picture.
 */
export interface PerchPicture {
  kind: Exclude<PerchKind, "grass">;
  /** World x of the picture's bottom middle and world y of its bottom edge. */
  footX: number;
  footY: number;
  width: number;
  height: number;
  flip?: boolean;
  tops: readonly number[];
  /** The world y the picture sorts by (a bird on it draws just over that). */
  sortY: number;
}

/** Placeholder numbers for the perches on objects. */
export const PERCH = {
  /** Columns whose top is within this many rows of the picture's highest point. */
  slack: { tree: 2, fence: 2, hedge: 2, roof: 4 } as Readonly<
    Record<Exclude<PerchKind, "grass">, number>
  >,
  /** The most perches of each kind on a map, and their least spacing (px). */
  cap: { tree: 4, fence: 2, hedge: 2, roof: 2 } as Readonly<
    Record<Exclude<PerchKind, "grass">, number>
  >,
  spacing: { tree: 48, fence: 48, hedge: 48, roof: 24 } as Readonly<
    Record<Exclude<PerchKind, "grass">, number>
  >,
  /** The feet sink this many rows into the edge so the legs are hidden, not floating. */
  sink: 1,
  /** A perch must be this far inside the map's top edge (px). */
  top: 6,
} as const;

/**
 * The perch points of one picture: every column near its highest point, as the point
 * on its top edge where the feet stand (whole pixels, the flip honoured). Pure.
 */
export function pictureTopPerches(p: PerchPicture): Perch[] {
  const hi = Math.min(...p.tops.filter((t) => t >= 0));
  if (!Number.isFinite(hi)) return [];
  const left = p.footX - Math.floor(p.width / 2);
  const out: Perch[] = [];
  p.tops.forEach((t, c) => {
    if (t < 0 || t > hi + PERCH.slack[p.kind]) return;
    const col = p.flip ? p.width - 1 - c : c;
    out.push({
      x: left + col,
      y: p.footY - p.height + t + PERCH.sink,
      kind: p.kind,
      sortY: p.sortY,
    });
  });
  return out;
}

/** The perch points the pictures on a map offer, by kind (see `pictureTopPerches`). */
export type PerchExtras = Partial<Record<Exclude<PerchKind, "grass">, Perch[]>>;

/** The perch points of many pictures, one list a kind. */
export function perchExtras(pics: readonly PerchPicture[]): PerchExtras {
  const out: PerchExtras = {};
  for (const p of pics) (out[p.kind] ??= []).push(...pictureTopPerches(p));
  return out;
}

/** The order the kinds come in, so the first birds sit on a mix of perches. */
const PERCH_ORDER: readonly PerchKind[] = [
  "grass",
  "tree",
  "roof",
  "fence",
  "grass",
  "hedge",
  "tree",
];

/**
 * Seeded perch spots: `count` open grass cells where `ok` holds (grass with nothing on
 * it), at least 4 tiles apart, each a map pixel at the cell's foot middle; and, from the
 * pictures standing on the map (`extras`, see `perchExtras`), a few on tree crowns, fence
 * posts, hedgerows and the cottage roof (note 119 step 12.18), seeded, each kind spaced
 * and capped (`PERCH`). The list mixes the kinds, so the first birds sit on different ones.
 */
export function perchSpots(
  width: number,
  height: number,
  ts: number,
  ok: IsCell,
  seed: number,
  count = 10,
  extras: PerchExtras = {},
): Perch[] {
  const cells: { x: number; y: number; k: number }[] = [];
  for (let y = 1; y < height - 1; y++)
    for (let x = 1; x < width - 1; x++)
      if (ok(x, y)) cells.push({ x, y, k: hash01(seed, x, y, 51) });
  cells.sort((a, b) => a.k - b.k);
  const grass: { x: number; y: number }[] = [];
  for (const c of cells) {
    if (grass.length >= count) break;
    if (
      grass.some((o) => Math.max(Math.abs(o.x - c.x), Math.abs(o.y - c.y)) < 4)
    )
      continue;
    grass.push({ x: c.x, y: c.y });
  }
  const lists: Record<PerchKind, Perch[]> = {
    grass: grass.map((c) => ({
      x: (c.x + 0.5) * ts,
      y: (c.y + 1) * ts - 3,
      kind: "grass" as const,
    })),
    tree: [],
    fence: [],
    hedge: [],
    roof: [],
  };
  for (const kind of ["tree", "fence", "hedge", "roof"] as const) {
    const found = (extras[kind] ?? [])
      .filter(
        (p) =>
          p.y >= PERCH.top && p.y < height * ts && p.x >= 0 && p.x < width * ts,
      )
      .map((p) => ({ p, k: hash01(seed, p.x, p.y, 52) }))
      .sort((a, b) => a.k - b.k);
    for (const { p } of found) {
      if (lists[kind].length >= PERCH.cap[kind]) break;
      if (
        lists[kind].some(
          (o) => Math.hypot(o.x - p.x, o.y - p.y) < PERCH.spacing[kind],
        )
      )
        continue;
      lists[kind].push(p);
    }
  }
  const out: Perch[] = [];
  const next: Record<PerchKind, number> = {
    grass: 0,
    tree: 0,
    fence: 0,
    hedge: 0,
    roof: 0,
  };
  for (let more = true; more;) {
    more = false;
    for (const kind of PERCH_ORDER) {
      const p = lists[kind][next[kind]++];
      if (!p) continue;
      out.push(p);
      more = true;
    }
  }
  return out;
}

/**
 * The birds: each sits on a perch and pecks; when the player comes within `fleeTiles` it
 * flies off away from the player and up, leaves the screen and stays away a seeded while,
 * then lands again on a free perch far enough from the player. Stepped with the clock;
 * the same clock and player path give the same birds.
 */
export class Birds {
  private birds: Bird[];

  constructor(
    readonly perches: readonly PerchLike[],
    readonly ts: number,
    readonly seed: number,
    count: number = BIRD.count,
  ) {
    this.birds = perches.slice(0, count).map((p, i) => ({
      mode: "perched" as BirdMode,
      since: 0,
      perch: i,
      x: p.x,
      y: p.y,
      fx: p.x,
      fy: p.y,
      vx: 0,
      vy: 0,
      flights: 0,
    }));
  }

  get size(): number {
    return this.birds.length;
  }

  /** Advance to `now` with the player at map pixel (px, py); the birds as they draw. */
  step(now: number, px: number, py: number): BirdView[] {
    const near = BIRD.fleeTiles * this.ts;
    return this.birds.map((b, i) => {
      const dist = Math.hypot(b.x - px, b.y - py);
      if ((b.mode === "perched" || b.mode === "landing") && dist < near)
        this.flee(b, now, px, py);
      else if (b.mode === "fleeing" && now - b.since >= BIRD.flyMs) {
        b.mode = "away";
        b.since = now;
      } else if (
        b.mode === "away" &&
        now - b.since >= this.awayMs(i, b.flights)
      )
        this.land(b, i, now, px, py);
      else if (b.mode === "landing" && now - b.since >= BIRD.landMs) {
        const p = this.perches[b.perch]!;
        b.mode = "perched";
        b.since = now;
        b.x = p.x;
        b.y = p.y;
      }
      return this.view(b, i, now);
    });
  }

  private awayMs(i: number, flights: number): number {
    const [lo, hi] = BIRD.awayMs;
    return lo + (hi - lo) * hash01(this.seed, i, flights, 61);
  }

  private flee(b: Bird, now: number, px: number, py: number): void {
    let dx = b.x - px;
    let dy = b.y - py;
    const len = Math.hypot(dx, dy) || 1;
    dx = dx / len;
    dy = dy / len - 0.6; // away, and up the screen
    const n = Math.hypot(dx, dy) || 1;
    const v = BIRD.speed / 1000;
    b.mode = "fleeing";
    b.since = now;
    b.fx = b.x;
    b.fy = b.y;
    b.vx = (dx / n) * v;
    b.vy = (dy / n) * v;
    b.flights++;
  }

  private land(b: Bird, i: number, now: number, px: number, py: number) {
    const far = BIRD.landTiles * this.ts;
    const taken = new Set(
      this.birds
        .filter((o) => o !== b && o.mode !== "away" && o.mode !== "fleeing")
        .map((o) => o.perch),
    );
    const n = this.perches.length;
    const first = Math.floor(hash01(this.seed, i, b.flights, 62) * n);
    for (let k = 0; k < n; k++) {
      const j = (first + k) % n;
      const p = this.perches[j]!;
      if (taken.has(j) || Math.hypot(p.x - px, p.y - py) < far) continue;
      const side = hash01(this.seed, i, b.flights, 63) < 0.5 ? -1 : 1;
      b.mode = "landing";
      b.since = now;
      b.perch = j;
      b.fx = p.x + side * BIRD.speed * 1.4;
      b.fy = p.y - BIRD.speed * 1.2;
      b.x = b.fx;
      b.y = b.fy;
      return;
    }
    b.since = now - this.awayMs(i, b.flights) + 2000; // no free perch: try again in 2 s
  }

  private view(b: Bird, i: number, now: number): BirdView {
    const t = now - b.since;
    const flap: BirdFrame =
      Math.floor(now / BIRD.flapMs) % 2 === 0 ? "up" : "down";
    if (b.mode === "fleeing") {
      b.x = b.fx + b.vx * t;
      b.y = b.fy + b.vy * t;
      return this.out(b, flap, b.vx < 0, true);
    }
    if (b.mode === "landing") {
      const p = this.perches[b.perch]!;
      const k = Math.min(t / BIRD.landMs, 1);
      const e = 1 - (1 - k) * (1 - k); // slows as it comes down
      b.x = b.fx + (p.x - b.fx) * e;
      b.y = b.fy + (p.y - b.fy) * e;
      return this.out(b, k > 0.9 ? "sit" : flap, p.x < b.fx, true);
    }
    if (b.mode === "away") return this.out(b, "up", false, false);
    // Perched: a short peck now and then, the way it faces seeded per perch.
    const slot = Math.floor(now / 700);
    // Only on grass: a bird on a crown, a roof or a fence just sits (a peck there would
    // read as a bird hammering the tree).
    const peck =
      (this.perches[b.perch]?.kind ?? "grass") === "grass" &&
      hash01(this.seed, i, slot, 64) < 0.3;
    return this.out(
      b,
      peck ? "peck" : "sit",
      hash01(this.seed, b.perch, 0, 65) < 0.5,
      true,
    );
  }

  private out(
    b: Bird,
    frame: BirdFrame,
    left: boolean,
    visible: boolean,
  ): BirdView {
    const perch = this.perches[b.perch];
    return {
      x: Math.round(b.x),
      y: Math.round(b.y),
      frame,
      left,
      visible,
      mode: b.mode,
      kind: perch?.kind ?? "grass",
      sortY: perch?.sortY,
    };
  }
}
