/**
 * A lake frozen for a festival (note 147 W1): a `ground-` layer with the property
 * `surface: ice` says which water cells are ice while it shows. The rules read its tiles as
 * they are (a walkable tile, or water at a fishing hole); this says how the ice is drawn: a
 * field that repeats from map pixel (0, 0), marks strewn over it, and an edge strip laid by
 * the distance to the lake's smoothed outline. Pure: no Phaser, no DOM.
 */
import { scatter, type PlacedStamp, type StampWeights } from "./grounddetail";
import type { TiledLayer } from "./map";
import { SHORE_LAND_ROWS, SHORE_ROWS, type Shore } from "./shore";

/** Whether a layer is ice over the water under it. */
export const isIceLayer = (layer: TiledLayer): boolean =>
  layer.type === "tilelayer" &&
  layer.properties?.some((p) => p.name === "surface" && p.value === "ice") ===
    true;

/** Asks whether a map cell is frozen by one of these layers (a hole in the ice too). */
export function frozenCells(
  layers: readonly TiledLayer[],
  width: number,
): ((x: number, y: number) => boolean) | undefined {
  const ice = layers.filter(isIceLayer);
  if (ice.length === 0) return undefined;
  return (x, y) =>
    x >= 0 && x < width && ice.some((l) => (l.data?.[y * width + x] ?? 0) > 0);
}

/** The row of the edge strip for a distance to the outline (1 is the first ice pixel). */
export function iceEdgeRow(dist: number): number | undefined {
  const row = dist + SHORE_LAND_ROWS - 1;
  return row >= 0 && row < SHORE_ROWS ? row : undefined;
}

/** The marks on the ice by weight. */
export const ICE_STAMPS: StampWeights = [
  ["crack-a", 2],
  ["crack-b", 2],
  ["crack-c", 2],
  ["scratch-a", 2],
  ["scratch-b", 2],
  ["scratch-c", 2],
  ["drift-a", 1],
  ["drift-b", 2],
  ["drift-c", 2],
  ["drift-d", 1],
  ["sheen-a", 2],
  ["sheen-b", 2],
];
/** One mark at most in a square of this many pixels, and how often there is one. */
export const ICE_SPACING = [64, 52] as const;
export const ICE_CHANCE = 0.9;
/** Pixels of ice a mark keeps from the outline: it never lies on the edge strip's rim. */
export const ICE_CLEAR = 12;

/** Where the marks lie, in map pixels: whole, clear of the edge and off the `keep` cells. */
export function iceStamps(
  shore: Pick<Shore, "x0" | "y0" | "w" | "h" | "dist">,
  ts: number,
  seed: string,
  size: (name: string) => { width: number; height: number },
  keep: (tx: number, ty: number) => boolean,
): PlacedStamp[] {
  const { x0, y0, w, h, dist } = shore;
  const fits = (x: number, y: number, sw: number, sh: number) => {
    if (x < x0 || y < y0 || x + sw > x0 + w || y + sh > y0 + h) return false;
    for (let py = y; py < y + sh; py++)
      for (let px = x; px < x + sw; px++)
        if (dist[(py - y0) * w + px - x0]! < ICE_CLEAR) return false;
    for (let ty = Math.floor(y / ts); ty * ts < y + sh; ty++)
      for (let tx = Math.floor(x / ts); tx * ts < x + sw; tx++)
        if (keep(tx, ty)) return false;
    return true;
  };
  return scatter(
    { x0, y0, w, h },
    ICE_SPACING,
    ICE_CHANCE,
    seed,
    ICE_STAMPS,
    size,
    fits,
  );
}
