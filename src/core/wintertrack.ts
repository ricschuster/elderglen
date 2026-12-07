/**
 * The winter track (note 127 G9): in winter the earth roads, the village square and the
 * farm's paths draw as a smooth pale blue trodden snow track with a soft darker rim, as
 * Stardew's dirt paths in winter. Pure palette and rim rules; the painter in
 * `art-terrain.ts` recolours the earth and path pieces with `trackPixel` and rims the
 * finished ground with `trackRim`. The colours are used by nothing else in the ground,
 * so the track can be found again by colour.
 */

/** Track fill: the body, then two rare tints for a few specks. RGB. */
export const TRACK_FILL: readonly (readonly [number, number, number])[] = [
  [176, 218, 244],
  [192, 230, 248],
  [164, 208, 240],
];

/** Rim tones: the ring against the snow (1 px), then the softer ring inside it. RGB. */
export const TRACK_RIM: readonly (readonly [number, number, number])[] = [
  [112, 172, 224],
  [142, 192, 232],
];

/** The pale blue a track piece pixel becomes: mostly the body, about 1 in 24 a speck. */
export function trackPixel(
  x: number,
  y: number,
): readonly [number, number, number] {
  const h = Math.imul((x * 73856093) ^ (y * 19349663), 0x9e3779b1) >>> 0;
  const v = (h >>> 8) % 24;
  if (v === 0) return TRACK_FILL[1]!;
  if (v === 1) return TRACK_FILL[2]!;
  return TRACK_FILL[0]!;
}

const KEYS = new Set<number>();
for (const c of [...TRACK_FILL, ...TRACK_RIM])
  KEYS.add((c[0] << 16) | (c[1] << 8) | c[2]);

/** Whether an opaque RGBA pixel is one of the track's colours. */
export function isTrackColour(r: number, g: number, b: number): boolean {
  return KEYS.has((r << 16) | (g << 8) | b);
}

/**
 * The track mask of an RGBA image: 1 where an opaque pixel has a track colour.
 */
export function trackMask(
  data: Uint8ClampedArray,
  w: number,
  h: number,
): Uint8Array {
  const m = new Uint8Array(w * h);
  for (let i = 0; i < m.length; i++)
    if (
      data[i * 4 + 3] === 255 &&
      isTrackColour(data[i * 4]!, data[i * 4 + 1]!, data[i * 4 + 2]!)
    )
      m[i] = 1;
  return m;
}

/**
 * Rims the track in place: a track pixel next to the snow (within 1 px, 8 neighbours)
 * takes the rim tone, and one 2 px in takes the softer tone on a checker of every other
 * pixel, so the edge is soft rather than a hard line. The image border counts as track.
 */
export function trackRim(data: Uint8ClampedArray, w: number, h: number): void {
  const mask = trackMask(data, w, h);
  const out = (x: number, y: number) =>
    x >= 0 && y >= 0 && x < w && y < h && mask[y * w + x] === 0;
  const near = (x: number, y: number, r: number) => {
    for (let dy = -r; dy <= r; dy++)
      for (let dx = -r; dx <= r; dx++) if (out(x + dx, y + dy)) return true;
    return false;
  };
  const paint = (i: number, c: readonly number[]) => {
    data[i * 4] = c[0]!;
    data[i * 4 + 1] = c[1]!;
    data[i * 4 + 2] = c[2]!;
  };
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const i = y * w + x;
      if (!mask[i]) continue;
      if (near(x, y, 1)) paint(i, TRACK_RIM[0]!);
      else if (near(x, y, 2) && (x + y) % 2 === 0) paint(i, TRACK_RIM[1]!);
    }
}
