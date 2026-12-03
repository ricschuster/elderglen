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
