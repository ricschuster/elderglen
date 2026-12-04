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
  [/^stump-large/, 26],
  [/^log-hollow/, 26],
  [/^bin-/, 14],
];

/** The foot width of the shadow under the picture `key`, or undefined when it has none. */
export function objectShadowWidth(key: string): number | undefined {
  return OBJECT_FEET.find(([re]) => re.test(key))?.[1];
}

/**
 * Winter shadows (note 120 package 33): on the pale snow the near black shadow vanishes, so
 * in winter a standing thing casts a lilac grey oval, opaque, with a dithered rim. Pure shape
 * and colour; the scenes draw it.
 */
export const WINTER_SHADOW = {
  /** Lilac grey at full strength; reads softly on the base snow and the white drift fields. */
  rgb: [158, 158, 194],
  /** How wide the checker band at the edge is, in pixels. */
  band: 2,
  /** A tree's or bush's shadow, as a share of the crown's width, and its height as a share of that. */
  crownShare: 0.7,
  heightShare: 0.34,
} as const;

/** Pixel value of a winter shadow mask: none, solid, or the checker band's opaque half. */
export type ShadowCell = 0 | 1;

export interface WinterShadow {
  width: number;
  height: number;
  /** `rows[y][x]` is 1 where the pixel is drawn. */
  rows: ShadowCell[][];
}

/** Size of the winter oval at a tree's or bush's base, from the crown width in pixels. */
export function crownShadowSize(crownWidth: number): {
  width: number;
  height: number;
} {
  const width = Math.max(Math.round(crownWidth * WINTER_SHADOW.crownShare), 8);
  return {
    width,
    height: Math.max(Math.round(width * WINTER_SHADOW.heightShare), 4),
  };
}

/** Size of the winter oval along the base of a building or big object `footWidth` wide. */
export function baseShadowSize(footWidth: number): {
  width: number;
  height: number;
} {
  const width = Math.max(Math.round(footWidth), 1) + 8;
  return { width, height: Math.min(Math.max(Math.round(width * 0.3), 4), 10) };
}

/**
 * An oval mask `width` by `height`: solid inside, then a `band` wide ring where every other
 * pixel is drawn (a 2 pixel checker), nothing outside.
 */
export function winterShadowMask(width: number, height: number): WinterShadow {
  const rx = width / 2;
  const ry = height / 2;
  const b = WINTER_SHADOW.band;
  const rows: ShadowCell[][] = [];
  for (let y = 0; y < height; y++) {
    const row: ShadowCell[] = [];
    for (let x = 0; x < width; x++) {
      const dx = x + 0.5 - rx;
      const dy = y + 0.5 - ry;
      const outside = (dx / rx) ** 2 + (dy / ry) ** 2 > 1;
      const solid =
        (dx / Math.max(rx - b, 1)) ** 2 + (dy / Math.max(ry - b, 1)) ** 2 <= 1;
      row.push(!outside && (solid || (x + y) % 2 === 0) ? 1 : 0);
    }
    rows.push(row);
  }
  return { width, height, rows };
}
