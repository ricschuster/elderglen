import { caskDone, type PlacedCask } from "./cask";
import { jobDone, restingBees, type PlacedMachine } from "./machines";
import type { GameState } from "./save";

/**
 * Working loops of placed machines (note 115, IR16w). Pure frame timing: no Phaser, no DOM.
 * A loop plays its drawn frames in `order`, each for its entry in `durs`; each placed
 * machine starts at its own phase and runs at its own speed, both fixed from its tile.
 */

/** A particle spec as exported; spawn points are cell pixels, colours RGB triples. */
export interface LoopParticles {
  kind: string;
  size: number;
  rise: number;
  life: number;
  every: number;
  colour: [number, number, number];
  wing?: [number, number, number];
  spawn: [number, number][];
}

export interface MachineLoop {
  /** Number of drawn frames (sheet names `machine-<id>-work-<n>`). */
  frames: number;
  /** The play order, as drawn frame indexes. */
  order: number[];
  /** Milliseconds for each played frame, one per `order` entry. */
  durs: number[];
  cellWidth: number;
  particles: LoopParticles | null;
}

export type MachineLoops = Record<string, MachineLoop>;

/** A 32 bit hash of a tile; the same mix as the Python review script. */
export function tileHash(tx: number, ty: number): number {
  let h = (Math.imul(tx, 0x8da6b343) ^ Math.imul(ty, 0xd8163841)) >>> 0;
  h = (h ^ (h >>> 16)) >>> 0;
  h = Math.imul(h, 0x85ebca6b) >>> 0; // murmur3's 32 bit finaliser
  h = (h ^ (h >>> 13)) >>> 0;
  h = Math.imul(h, 0xc2b2ae35) >>> 0;
  return (h ^ (h >>> 16)) >>> 0;
}

/** The loop's length in ms. */
export function loopLength(loop: MachineLoop): number {
  return loop.durs.reduce((a, b) => a + b, 0);
}

/** The tile's start offset into the loop, in ms (0 up to the loop's length). */
export function loopPhase(loop: MachineLoop, tx: number, ty: number): number {
  return tileHash(tx, ty) % loopLength(loop);
}

/** The tile's playback speed, 0.9 to 1.1. */
export function loopSpeed(tx: number, ty: number): number {
  return 0.9 + (0.2 * ((tileHash(tx, ty) >>> 8) & 0xff)) / 255;
}

/** The loop's local time (ms) for a machine on tile (tx, ty); it also drives the particles. */
export function loopLocalTime(
  loop: MachineLoop,
  timeMs: number,
  tx: number,
  ty: number,
): number {
  return loopPhase(loop, tx, ty) + timeMs * loopSpeed(tx, ty);
}

/** The drawn frame index to show at world time `timeMs` for a machine on tile (tx, ty). */
export function loopFrame(
  loop: MachineLoop,
  timeMs: number,
  tx: number,
  ty: number,
): number {
  let t = loopLocalTime(loop, timeMs, tx, ty) % loopLength(loop);
  for (let i = 0; i < loop.order.length; i++) {
    const d = loop.durs[i] ?? 0;
    if (t < d) return loop.order[i] ?? 0;
    t -= d;
  }
  return loop.order[loop.order.length - 1] ?? 0;
}

const isRgb = (v: unknown): boolean =>
  Array.isArray(v) &&
  v.length === 3 &&
  v.every((c) => Number.isInteger(c) && c >= 0 && c <= 255);

/** Checks the shape of machine-loops.json; returns problems (empty when good). */
export function checkMachineLoops(data: unknown): string[] {
  if (typeof data !== "object" || data === null || Array.isArray(data)) {
    return ["machine loops must be an object of loops"];
  }
  const problems: string[] = [];
  for (const [id, raw] of Object.entries(data)) {
    const l = raw as Partial<MachineLoop>;
    if (!Array.isArray(l.order) || !Array.isArray(l.durs)) {
      problems.push(`${id}: needs order and durs lists`);
      continue;
    }
    if (!Number.isInteger(l.frames) || (l.frames as number) < 1) {
      problems.push(`${id}: frames must be a whole number`);
    }
    if (l.order.length < 1 || l.order.length !== l.durs.length) {
      problems.push(`${id}: order and durs differ in length`);
    }
    if (
      l.order.some((i) => !Number.isInteger(i) || i < 0 || i >= (l.frames ?? 0))
    ) {
      problems.push(`${id}: order names a frame that is not drawn`);
    }
    if (l.durs.some((d) => !(typeof d === "number" && d > 0))) {
      problems.push(`${id}: durs must be positive`);
    }
    if (!Number.isInteger(l.cellWidth) || (l.cellWidth as number) < 1) {
      problems.push(`${id}: cellWidth must be a whole number`);
    }
    const p = l.particles;
    if (p !== null && p !== undefined) {
      const ok =
        typeof p.kind === "string" &&
        [p.size, p.rise, p.life, p.every].every((v) => typeof v === "number") &&
        isRgb(p.colour) &&
        (p.wing === undefined || isRgb(p.wing)) &&
        Array.isArray(p.spawn) &&
        p.spawn.length > 0;
      if (!ok) problems.push(`${id}: bad particles`);
    }
  }
  return problems;
}

/** Validates and types machine-loops.json; throws on a bad file. */
export function loadMachineLoops(data: unknown): MachineLoops {
  const problems = checkMachineLoops(data);
  if (problems.length) throw new Error(problems.join("; "));
  return data as MachineLoops;
}

/** The sheet key of drawn frame `n` of a machine's working loop. */
export const workKey = (id: string, n: number): string =>
  `machine-${id}-work-${n}`;

/** The sheet key of drawn frame `n` of a placed light's loop (note 115, ID4b). */
export const lightWorkKey = (id: string, n: number): string =>
  `light-${id}-work-${n}`;

/**
 * True while a machine works: a job in and not done (a worm bin: not full), and not a bee
 * house resting in winter. Finished machines show the ready mark and keep the still frame.
 */
export function machineWorking(g: GameState, m: PlacedMachine): boolean {
  if (!m.job) return false;
  return !jobDone(g, m) && !restingBees(g, m);
}

/** True while a cask ages: a job in and not yet Hearthsilver. */
export function caskWorking(g: GameState, c: PlacedCask): boolean {
  return c.job !== undefined && !caskDone(g, c);
}

/** One live particle: which spawn point, and how long ago it was born (ms). */
export interface ParticleNow {
  spawn: number;
  age: number;
}

/**
 * Pool slot `slot` of `pool` at loop-local time `t`: the particle born every `every` ms, the
 * nth in slot n mod pool. Null when that slot is between lives. Pure, no allocation but the
 * result; pass `out` to reuse one.
 */
export function particleAt(
  p: Pick<LoopParticles, "life" | "every" | "spawn">,
  t: number,
  slot: number,
  pool: number,
  out: ParticleNow = { spawn: 0, age: 0 },
): ParticleNow | null {
  const last = Math.floor(t / p.every);
  const n = last - ((((last - slot) % pool) + pool) % pool);
  const age = t - n * p.every;
  if (n < 0 || age >= p.life) return null;
  out.spawn = n % p.spawn.length;
  out.age = age;
  return out;
}

/** How many pooled particles a spec needs at once. */
export const particlePool = (
  p: Pick<LoopParticles, "life" | "every">,
): number => Math.ceil(p.life / p.every) + 1;
