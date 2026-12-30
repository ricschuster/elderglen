/**
 * Footprints that fade behind everyone who walks on snow (note 159). Pure rules, free of
 * Phaser and the DOM: which ground takes a print, when a walker has gone far enough for the
 * next one, which way it is turned, how it fades, and the fixed pool it lives in. Nothing
 * here is saved or sent. The drawing is `scenes/footprint-layer.ts`.
 */
import { snowCoversGround } from "./artseason";
import { areaOf } from "./audio";
import { surfaceAt, type SurfaceQuery } from "./surface";

/** A print is full this long, then fades evenly, and is gone at `PRINT_GONE_MS`. */
export const PRINT_FULL_MS = 5000;
export const PRINT_GONE_MS = 15000;
/** Prints in the one shared pool; the oldest goes first. */
export const PRINT_POOL = 720;
/** A move longer than this between two frames is a jump (door, warp, scene), not a step. */
export const PRINT_JUMP_PX = 16;

export type WalkerKind = "person" | "horse" | "animal" | "small";

/** Pixels walked from one print to the next. */
export const PRINT_STRIDE_PX: Readonly<Record<WalkerKind, number>> = {
  person: 11,
  horse: 14,
  animal: 9,
  small: 7,
};

/** Pixels a print lies to the left or right of the line walked. */
export const PRINT_SIDE_PX: Readonly<Record<WalkerKind, number>> = {
  person: 2,
  horse: 1,
  animal: 1,
  small: 1,
};

/** Open snow, or the snow trodden on a winter road or square: the print's tone follows it. */
export type PrintGround = "snow" | "track";

// Ground tile ids of the placeholder tileset.
const PATH = 3;
const EARTH = 5;

/**
 * Does the ground take a print. Not the footstep sound's rule (`surfaceAt`): Hearthwell's
 * roads and the wild maps' trails sound like earth but are drawn as trodden snow.
 */
export function printGround(q: SurfaceQuery): PrintGround | undefined {
  if (!snowCoversGround(q.season) || q.tilled) return undefined;
  if (!areaOf(q.mapId, q.floor).outdoors) return undefined;
  const surface = surfaceAt(q);
  if (surface !== "snow" && surface !== "dirt") return undefined;
  const id = q.map.groundAt(q.x, q.y);
  if (id === PATH) return "track";
  if (surface === "snow") return "snow";
  return id === EARTH ? "track" : undefined;
}

/** One walker's trail. `printX`, `printY` and `dir` say where the last print goes. */
export interface Trail {
  x: number;
  y: number;
  /** Where the last print was asked for, to take the direction over a whole stride. */
  fromX: number;
  fromY: number;
  walked: number;
  side: 1 | -1;
  printX: number;
  printY: number;
  /** 0 right, 1 down right, 2 down, and on clockwise to 7, up right. */
  dir: number;
}

export function newTrail(x: number, y: number): Trail {
  const t = { side: 1 as const, printX: x, printY: y, dir: 2 };
  return { ...t, x, y, fromX: x, fromY: y, walked: 0 };
}

/** Start again from (x, y): what lies between is not walked. */
export function restartTrail(t: Trail, x: number, y: number): void {
  t.x = t.fromX = x;
  t.y = t.fromY = y;
  t.walked = 0;
}

export const directionOf = (dx: number, dy: number): number =>
  Math.round(Math.atan2(dy, dx) / (Math.PI / 4)) & 7;

/** The walker's feet are now at (x, y). True when a print is due, placed on the trail. */
export function walkTrail(
  t: Trail,
  x: number,
  y: number,
  kind: WalkerKind,
): boolean {
  const dx = x - t.x;
  const dy = y - t.y;
  const d = Math.hypot(dx, dy);
  if (d > PRINT_JUMP_PX) {
    restartTrail(t, x, y);
    return false;
  }
  if (d < 0.01) return false;
  t.x = x;
  t.y = y;
  t.walked += d;
  const stride = PRINT_STRIDE_PX[kind];
  if (t.walked < stride) return false;
  t.walked = Math.min(t.walked - stride, stride / 2);
  let ax = x - t.fromX;
  let ay = y - t.fromY;
  // Turned back within the stride: the last step says which way.
  if (Math.hypot(ax, ay) < stride / 2) {
    ax = dx;
    ay = dy;
  }
  const len = Math.hypot(ax, ay);
  t.side = t.side === 1 ? -1 : 1;
  const off = PRINT_SIDE_PX[kind] * t.side;
  t.printX = x - (ay / len) * off;
  t.printY = y + (ax / len) * off;
  t.dir = directionOf(ax, ay);
  t.fromX = x;
  t.fromY = y;
  return true;
}

/** How strong a print is at an age, from 1 down to 0 (gone). Never rises with age. */
export function printStrength(age: number): number {
  if (age <= PRINT_FULL_MS) return 1;
  if (age >= PRINT_GONE_MS) return 0;
  return (PRINT_GONE_MS - age) / (PRINT_GONE_MS - PRINT_FULL_MS);
}

/** When each slot of the pool was trodden; -1 for an empty one. */
export class PrintPool {
  readonly born: Float64Array;
  private next = 0;

  constructor(readonly size: number = PRINT_POOL) {
    this.born = new Float64Array(size).fill(-1);
  }

  /** The slot for a new print: round the ring, so a full pool gives up its oldest. */
  take(now: number): number {
    const i = this.next;
    this.next = (i + 1) % this.size;
    this.born[i] = now;
    return i;
  }

  drop(i: number): void {
    this.born[i] = -1;
  }

  clear(): void {
    this.born.fill(-1);
    this.next = 0;
  }
}
