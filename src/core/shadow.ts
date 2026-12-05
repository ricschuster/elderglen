/**
 * Soft ground shadows under standing things (note 119 step 12.20 and 12.17, look only): a
 * flat ellipse a little wider than the foot, two bands of one dark colour so the middle
 * reads darker than the edge. Pure shape; `src/scenes/shadows.ts` draws it.
 */

/** Pixels the shadow is wider than the foot, and its height as a share of its width. */
export const SHADOW = {
  extra: 4,
  minHeight: 3,
  heightShare: 0.28,
  outerAlpha: 0.14,
  innerAlpha: 0.12,
} as const;

/** One row of the shadow: the run of pixels it covers in the outer and the inner band. */
export interface ShadowRow {
  outer: [number, number];
  /** The darker middle band, or undefined on the rim rows. */
  inner?: [number, number];
}

export interface ShadowShape {
  width: number;
  height: number;
  rows: ShadowRow[];
}

/** The shadow under a thing whose foot is `footWidth` pixels wide. Width is always odd. */
export function shadowShape(footWidth: number): ShadowShape {
  const raw = Math.max(Math.round(footWidth), 1) + SHADOW.extra;
  const width = raw % 2 === 0 ? raw + 1 : raw;
  const height = Math.max(
    SHADOW.minHeight,
    Math.round(width * SHADOW.heightShare),
  );
  const cx = (width - 1) / 2;
  const cy = (height - 1) / 2;
  const run = (
    y: number,
    rx: number,
    ry: number,
  ): [number, number] | undefined => {
    const d = (y - cy) / ry;
    if (Math.abs(d) > 1) return undefined;
    const half = rx * Math.sqrt(1 - d * d);
    const a = Math.ceil(cx - half - 0.01);
    const b = Math.floor(cx + half + 0.01);
    return a > b ? undefined : [a, b];
  };
  const rows: ShadowRow[] = [];
  for (let y = 0; y < height; y++) {
    const outer = run(y, width / 2, height / 2) ?? [
      Math.round(cx),
      Math.round(cx),
    ];
    const inner = run(y, width / 2 - 2, height / 2 - 1);
    rows.push(inner ? { outer, inner } : { outer });
  }
  return { width, height, rows };
}

/**
 * Which pictures stand on a soft shadow (step 12.17) and how wide their foot is, in pixels
 * (a little under the picture's width, where it meets the ground). Boulders, every stump
 * kind, the hollow log and the shipping bin; small stones, pebbles, twigs, branches and
 * weeds have none (too busy and too small). Keyed by the sheet key.
 */
const OBJECT_FEET: [RegExp, number][] = [
  [/^rock-boulder-.*-a$/, 20],
  [/^rock-boulder-.*-b$/, 18],
  [/^stump-felled/, 14],
  [/^stump-large/, 23],
  [/^log-hollow/, 26],
  [/^bin-/, 14],
];

/** The foot width of the shadow under the picture `key`, or undefined when it has none. */
export function objectShadowWidth(key: string): number | undefined {
  return OBJECT_FEET.find(([re]) => re.test(key))?.[1];
}

/**
 * Ground shadows, one look in every season (note 120 packages 33 and 33b). Stardew's shadow,
 * from the owner's screenshots (study only, our own pixels): a translucent darkening of the
 * ground below, so dark green on grass, dark orange on fall ground, lilac grey on snow,
 * with a solid edge and no dither. Under a tree it is a broad oval with a ragged, spiky
 * rim; under a building it is a strip along the wall, darkest at the wall and fading out,
 * with rounded corners. Pure shape and colour; the scenes draw it.
 */
export const GROUND_SHADOW = {
  /** Dark violet blue; at `alpha` over pale snow it lands near rgb 148 176 193. */
  rgb: [60, 50, 95],
  /** Strength at the shadow's darkest, over the ground. */
  alpha: 0.38,
  /** A tree's or bush's shadow, as a share of the crown's width, and its height as a share of that. */
  crownShare: 0.7,
  heightShare: 0.34,
  /** How deep the ragged rim cuts in, as a share of the radius, and how many spikes ring it. */
  spikeDepth: 0.14,
  spikes: 16,
} as const;

/**
 * The shadow's colour follows the ground it falls on (note 125 K8, note 99 rule 6): a deep
 * teal on grass (the colour version 3 grass ramps shade toward teal), the dirt's own red
 * brown on dirt and path (dirt 0 and 1 of the field earth ramp), the winter violet blue on
 * snow. Never grey, never one colour on all. Chosen from the ramps' shade direction, not
 * from any sampled colour.
 */
export type ShadowTint = "grass" | "dirt" | "snow";

export const SHADOW_TINTS: Record<
  ShadowTint,
  { rgb: readonly [number, number, number]; alpha: number }
> = {
  grass: { rgb: [10, 56, 64], alpha: 0.52 },
  dirt: { rgb: [84, 32, 30], alpha: 0.6 },
  snow: { rgb: GROUND_SHADOW.rgb, alpha: GROUND_SHADOW.alpha },
};

/** What a ground tile is, for the shadow's tint. */
export type GroundClass = "grass" | "dirt" | "path" | "other";

/**
 * The tint of a shadow whose centre lies over `ground`; snow covers all in winter. Tiles
 * that are neither (water, walls, floors) take `fallback`, the map's own ground.
 */
export function shadowTintFor(
  ground: GroundClass,
  snow: boolean,
  fallback: ShadowTint = "grass",
): ShadowTint {
  if (snow) return "snow";
  if (ground === "grass") return "grass";
  if (ground === "dirt" || ground === "path") return "dirt";
  return fallback;
}

/** The mask's two steps: the centre is two layers deep, the rim one, dithered at its edge. */
export const STEP = { centre: 1, rim: 0.4 } as const;

/** Strength of a ground shadow pixel, 0 (none) to 1 (full `alpha`). */
export type ShadowCell = number;

export interface WinterShadow {
  width: number;
  height: number;
  /** `rows[y][x]` is the pixel's strength, 0 to 1. */
  rows: ShadowCell[][];
}

/** Size of the oval at a tree's or bush's base, from the crown width in pixels. */
export function crownShadowSize(crownWidth: number): {
  width: number;
  height: number;
} {
  const width = Math.max(Math.round(crownWidth * GROUND_SHADOW.crownShare), 8);
  return {
    width,
    height: Math.max(Math.round(width * GROUND_SHADOW.heightShare), 4),
  };
}

/**
 * Size of the strip along the base of a building or big object `footWidth` wide.
 * Centred on the foot line: the top half hides behind the thing, the bottom half fades out.
 */
export function baseShadowSize(footWidth: number): {
  width: number;
  height: number;
} {
  const width = Math.max(Math.round(footWidth), 1) + 8;
  return { width, height: Math.min(Math.max(Math.round(width * 0.4), 6), 18) };
}

/** A fixed little hash of an integer, 0 to 1, so the ragged rim is the same every time. */
function wobble(n: number): number {
  const v = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return v - Math.floor(v);
}

/**
 * A tree's oval mask `width` by `height`: a deep centre, a one step ring and a dithered rim, ragged of
 * spikes (a triangle wave round the angle with a little hashed variation), nothing outside.
 */
export function ovalShadowMask(width: number, height: number): WinterShadow {
  const rx = width / 2;
  const ry = height / 2;
  const { spikeDepth, spikes } = GROUND_SHADOW;
  const rows: ShadowCell[][] = [];
  for (let y = 0; y < height; y++) {
    const row: ShadowCell[] = [];
    for (let x = 0; x < width; x++) {
      const dx = (x + 0.5 - rx) / rx;
      const dy = (y + 0.5 - ry) / ry;
      const angle = Math.atan2(dy, dx) / (2 * Math.PI) + 0.5;
      const t = angle * spikes;
      const tooth = Math.abs(t - Math.floor(t) - 0.5) * 2;
      const cut = spikeDepth * (0.6 * tooth + 0.4 * wobble(Math.floor(t)));
      const d = Math.hypot(dx, dy) / (1 - cut);
      // Two steps: a deep centre, a one step ring, and the outermost ring dithered.
      let v: ShadowCell = 0;
      if (d <= 0.66) v = STEP.centre;
      else if (d <= 0.86) v = STEP.rim;
      else if (d <= 1) v = (x + y) % 2 === 0 ? STEP.rim : 0;
      row.push(v);
    }
    rows.push(row);
  }
  return { width, height, rows };
}

/**
 * A building's strip mask `width` by `height`: full strength down to the middle row (the
 * foot line, where the wall hides it), then fading to nothing at the bottom, with the
 * lower corners rounded.
 */
export function stripShadowMask(width: number, height: number): WinterShadow {
  const half = height / 2;
  const radius = Math.min(half, width / 4);
  const rows: ShadowCell[][] = [];
  for (let y = 0; y < height; y++) {
    const fade = y + 0.5 <= half ? 1 : 1 - (y + 0.5 - half) / half;
    // Horizontal inset of the rounded lower corners on this row.
    const below = y + 0.5 - (height - radius);
    const inset =
      below > 0 ? radius - Math.sqrt(Math.max(radius ** 2 - below ** 2, 0)) : 0;
    const row: ShadowCell[] = [];
    for (let x = 0; x < width; x++) {
      const inside = x + 0.5 >= inset && x + 0.5 <= width - inset;
      let v: ShadowCell = 0;
      if (inside) {
        if (fade > 0.55) v = STEP.centre;
        else if (fade > 0.28) v = STEP.rim;
        else if (fade > 0) v = (x + y) % 2 === 0 ? STEP.rim : 0;
      }
      row.push(v);
    }
    rows.push(row);
  }
  return { width, height, rows };
}
