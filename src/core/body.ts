/**
 * The layered player body (note 15): pure rules for which frame to show and
 * how a layer's drawn ramp maps to a look colour. The compositing itself
 * (canvas work) is in `src/scenes/art-body.ts`.
 */

export type BodyDir = "down" | "right" | "up" | "left";

/** Walk frames cycle 0 1 2 3; frame 0 is the idle pose. */
export const WALK_FRAMES = 4;
/**
 * 100 ms a frame: at the player's 80 px/s that is one step (two frames) per
 * 16 px tile, the shortest stride that still reads as walking, not flicker.
 */
export const WALK_FRAME_MS = 100;

/** The ten bodies: five peoples, each male and female (note 121). */
export const BODY_IDS = [
  "human-m",
  "human-f",
  "elf-m",
  "elf-f",
  "wizard-m",
  "wizard-f",
  "halfling-m",
  "halfling-f",
  "dwarf-m",
  "dwarf-f",
] as const;
export type BodyId = (typeof BODY_IDS)[number];
export const DEFAULT_BODY: BodyId = "human-m";

/**
 * The child bodies (note 121 ruling 19): villagers only, never offered by the creator or
 * read from a save, so they are not in `BODY_IDS`. Only halflings have them so far.
 */
export const CHILD_BODY_IDS = ["halfling-child-m", "halfling-child-f"] as const;
export type ChildBodyId = (typeof CHILD_BODY_IDS)[number];
/** Any body a sheet is drawn for: the ten player bodies and the child bodies. */
export type DrawnBodyId = BodyId | ChildBodyId;

/** The child body of an adult body, if that people has one. */
export function childBodyOf(body: BodyId): ChildBodyId | undefined {
  const [people, sex] = body.split("-");
  return CHILD_BODY_IDS.find((c) => c === `${people}-child-${sex}`);
}

/** A body id from text (a URL parameter, a save field); anything else gives the default. */
export function parseBodyId(s: string | null | undefined): BodyId {
  return BODY_IDS.find((b) => b === s) ?? DEFAULT_BODY;
}

export interface BodyFrame {
  /** The drawn direction: left is the right frame mirrored by the caller. */
  dir: BodyDir;
  frame: number;
  /** The frame name in the `player-body` texture, `<dir>-<frame>`. */
  name: string;
}

/**
 * The frame to show. Still, or on the horse: the idle frame of the facing.
 * Walking: frames 0 to 3 in turn, `walkMs` being the time spent walking.
 */
export function bodyFrame(
  facing: BodyDir,
  walking: boolean,
  walkMs: number,
  mounted: boolean,
): BodyFrame {
  const frame =
    walking && !mounted
      ? Math.floor(Math.max(0, walkMs) / WALK_FRAME_MS) % WALK_FRAMES
      : 0;
  return { dir: facing, frame, name: `${facing}-${frame}` };
}

/** The sheet cell for a frame: left uses the right cell, flipped. */
export function sheetCell(
  f: BodyFrame,
  layer: string,
  body: DrawnBodyId = DEFAULT_BODY,
): { key: string; flip: boolean } {
  const dir = f.dir === "left" ? "right" : f.dir;
  return {
    key: `people-${body}-${layer}-${dir}-${f.frame}`,
    flip: f.dir === "left",
  };
}

/** The wire direction (up, down, left, right as 0 to 3) as a facing. */
export function dirFromIndex(i: number): BodyDir {
  return (["up", "down", "left", "right"] as const)[i] ?? "down";
}

/** Mix a colour toward warm white (f > 0) or a dark plum (f < 0). */
export function tone(hex: string, f: number): string {
  const n = parseInt(hex.slice(1), 16);
  const to = f > 0 ? [255, 250, 235] : [26, 16, 32];
  const a = Math.abs(f);
  const mix = (v: number, i: number) => Math.round(v + (to[i]! - v) * a);
  const r = mix((n >> 16) & 255, 0);
  const g = mix((n >> 8) & 255, 1);
  const b = mix(n & 255, 2);
  return `#${((1 << 24) | (r << 16) | (g << 8) | b).toString(16).slice(1)}`;
}

/** Mix per ramp step 0 to 5; the skin's body tone sits a step higher (step 4). */
export const RAMP_MIX = [-0.72, -0.45, -0.22, 0.0, 0.22, 0.42];
export const SKIN_MIX = [-0.62, -0.42, -0.26, -0.12, 0.0, 0.2];

/** The six tones of a look colour for a ramp (`s` is the skin ramp). */
export function lookTones(base: string, ramp: string | undefined): string[] {
  const mix = ramp === "s" ? SKIN_MIX : RAMP_MIX;
  return mix.map((f) => tone(base, f));
}

const rgb = (hex: string): [number, number, number] => {
  const n = parseInt(hex.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
};

/** How a hat with its own picture trims the hair (note 170), in the cell's rows and columns. */
export interface HairTrim {
  /** The last row without hair, where that is not the hat's lowest row at full width. */
  brim?: number;
  /** A hat that wraps the head: hair shows only between these columns, and none below the hat. */
  tuck?: [number, number];
  /** Seen from the side, facing right: a hat's opening has the hat behind it only. */
  side?: boolean;
}

/**
 * Take off the hair a hat would cover or let through (note 150): every hair pixel from the top of
 * the cell down to the hat's brim, its lowest row at full width. Hair below the brim stays. Both
 * are RGBA pixel data of one cell, `width` pixels wide. A hat with a drawn opening (a `brim` of its
 * own) keeps the hair in it, or a strip of bare scalp shows: hat above and behind, and from the
 * front on both sides.
 */
export function hairUnderHat(
  hair: Uint8ClampedArray,
  hat: Uint8ClampedArray,
  width: number,
  trim: HairTrim = {},
): void {
  let brim = -1;
  let widest = 1;
  let last = -1;
  for (let y = 0; y * width * 4 < hat.length; y++) {
    let n = 0;
    for (let x = 0; x < width; x++) if (hat[(y * width + x) * 4 + 3]) n++;
    if (n) last = y;
    if (n >= widest) {
      widest = n;
      brim = y;
    }
  }
  brim = trim.brim ?? brim;
  const on = (x: number, y: number) => hat[(y * width + x) * 4 + 3]! > 0;
  const columns = [...Array(width).keys()];
  const opening = (x: number, y: number) =>
    trim.brim !== undefined &&
    columns.some((c) => c < x && on(c, y)) &&
    (trim.side || columns.some((c) => c > x && on(c, y))) &&
    Array.from({ length: y }, (_, r) => on(x, r)).some(Boolean);
  for (let y = 0; y <= brim && y * width * 4 < hair.length; y++)
    for (const x of columns) {
      const i = (y * width + x) * 4;
      if (hair[i + 3] && !opening(x, y)) hair.fill(0, i, i + 4);
    }
  if (!trim.tuck) return;
  const [lo, hi] = trim.tuck;
  for (let i = 0; i < hair.length; i += 4) {
    const x = (i / 4) % width;
    if (x < lo || x > hi || i >= (last + 1) * width * 4) hair.fill(0, i, i + 4);
  }
}

/**
 * Take off what sticks out of a hood on either side (an elf's ear tips): body pixels outside the `tuck` columns, in the
 * hat's own rows. For the front and back views only; from the side it would cut a nose.
 */
export function headUnderHood(
  body: Uint8ClampedArray,
  hat: Uint8ClampedArray,
  width: number,
  trim: HairTrim = {},
): void {
  if (!trim.tuck) return;
  const [lo, hi] = trim.tuck;
  const row = (i: number) => Math.floor(i / 4 / width);
  let first = Infinity;
  let last = -1;
  for (let i = 0; i < hat.length; i += 4)
    if (hat[i + 3]) {
      first = Math.min(first, row(i));
      last = row(i);
    }
  for (let i = 0; i < body.length; i += 4) {
    const x = (i / 4) % width;
    if ((x < lo || x > hi) && row(i) >= first && row(i) <= last)
      body.fill(0, i, i + 4);
  }
}

/**
 * Swap each `from` colour for the same step of `to`, in RGBA pixel data.
 * Other pixels (eye whites, pupils) and alpha are left as drawn.
 */
export function recolourPixels(
  data: Uint8ClampedArray,
  from: string[],
  to: string[],
): void {
  const src = from.map(rgb);
  const dst = to.map(rgb);
  for (let i = 0; i < data.length; i += 4) {
    if (data[i + 3] === 0) continue;
    for (let s = 0; s < src.length; s++) {
      const c = src[s]!;
      if (data[i] === c[0] && data[i + 1] === c[1] && data[i + 2] === c[2]) {
        const d = dst[s]!;
        data[i] = d[0];
        data[i + 1] = d[1];
        data[i + 2] = d[2];
        break;
      }
    }
  }
}
