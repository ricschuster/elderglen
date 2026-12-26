/**
 * Path edging (note 119 step 12.14): the worn edge and the stray pebbles where a path
 * meets the grass. Pure and seeded by the map id and the tile, so a map wears the same
 * on every run. Free of Phaser and the DOM.
 *
 * It works on the pixels the ground painter finished: a mask of the path pixels still
 * showing and a mask of the grass pixels, in world pixels (row major, 16 px a tile). Only
 * grass within `WEAR_REACH` pixels of a path pixel wears, so field earth edges (never
 * path) and water banks (a tile of margin, `noWear`) are left alone.
 */
import { stringSalt, variantHash } from "./dualgrid";
import { cellsKey, hashBytes, mapMemo } from "./mapcache";

const CELL = 16;
/** How far into the grass the wear reaches, in pixels. */
export const WEAR_REACH = 3;

/** Wear kinds: bare earth (the path's bulk), a fleck (its second tone), a soft step. */
export const WEAR_BARE = 0;
export const WEAR_FLECK = 1;
export const WEAR_SOFT = 2;

export interface WornPixel {
  x: number;
  y: number;
  kind: number;
}

/** A pebble's top left and size in pixels, 1 to 3 wide and 1 to 2 high. */
export interface Pebble {
  x: number;
  y: number;
  w: number;
  h: number;
}

export interface PathEdge {
  wear: WornPixel[];
  pebbles: Pebble[];
}

/** Share of the tiles that wear at all is left to the hash: 1 in 8 tiles stays bare. */
const NO_WEAR_ONE_IN = 8;
/** Chance by depth (1 to 3 px from the path) that a grass pixel wears, times the tile's amount. */
const WEAR_CHANCE = [0, 0.6, 0.25, 0.08];
/** Chance that a tile on the edge drops pebbles. */
const PEBBLE_CHANCE = 0.45;

/**
 * Distance (1 to `max`) of every pixel of `region` from the nearest pixel of `from`, by 4
 * neighbour steps; 0 for pixels of `from` and pixels too far.
 */
function reach(
  from: Uint8Array,
  region: Uint8Array,
  w: number,
  h: number,
  max: number,
): Uint8Array {
  const dist = new Uint8Array(from.length);
  let front: number[] = [];
  // The first step from the region's side: the paths and their rims are a small part of a
  // map, the grass most of it.
  for (let i = 0; i < region.length; i++) {
    if (!region[i] || from[i]) continue;
    const x = i % w;
    if (
      (x > 0 && from[i - 1]) ||
      (x < w - 1 && from[i + 1]) ||
      (i >= w && from[i - w]) ||
      (i + w < from.length && from[i + w])
    ) {
      dist[i] = 1;
      front.push(i);
    }
  }
  for (let d = 2; d <= max; d++) {
    const next: number[] = [];
    const visit = (j: number) => {
      if (!region[j] || dist[j] || from[j]) return;
      dist[j] = d;
      next.push(j);
    };
    for (const i of front) {
      const x = i % w;
      if (x > 0) visit(i - 1);
      if (x < w - 1) visit(i + 1);
      if (i >= w) visit(i - w);
      if (i + w < region.length) visit(i + w);
    }
    front = next;
  }
  return dist;
}

/**
 * The worn pixels and pebbles of a map: `path` marks the path pixels showing, `grass` the
 * grass pixels (both width * 16 by height * 16), `noWear` the tiles to leave alone (the
 * painter marks water and its neighbours).
 */
export function pathEdge(
  width: number,
  height: number,
  mapId: string,
  path: Uint8Array,
  grass: Uint8Array,
  noWear: (tx: number, ty: number) => boolean,
): PathEdge {
  // Slow and pure: remembered under the map id, both pixel masks and the tiles left
  // alone (note 128, MC3b).
  return edgeMemo.get(
    `${mapId}|${cellsKey(width, height, noWear)}|${hashBytes(path)}|${hashBytes(grass)}`,
    () => computePathEdge(width, height, mapId, path, grass, noWear),
  );
}

const edgeMemo = mapMemo<PathEdge>(4, (e) => ({
  wear: e.wear.map((p) => ({ ...p })),
  pebbles: e.pebbles.map((p) => ({ ...p })),
}));

function computePathEdge(
  width: number,
  height: number,
  mapId: string,
  path: Uint8Array,
  grass: Uint8Array,
  noWear: (tx: number, ty: number) => boolean,
): PathEdge {
  const w = width * CELL;
  const h = height * CELL;
  const salt = stringSalt(`${mapId}:pathedge`);
  const out: PathEdge = { wear: [], pebbles: [] };
  const gd = reach(path, grass, w, h, WEAR_REACH);
  const pd = reach(grass, path, w, h, 2);
  const tileOk = (px: number, py: number) =>
    !noWear(Math.floor(px / CELL), Math.floor(py / CELL));
  // The pixels a pebble may sit on: grass within 2 px of the path, path within 2 px of grass.
  const spot = new Uint8Array(w * h);
  const cand = new Map<number, number[]>();
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const i = y * w + x;
      if (!gd[i] && !pd[i]) continue;
      const tx = Math.floor(x / CELL);
      const ty = Math.floor(y / CELL);
      if (noWear(tx, ty)) continue;
      const tile = variantHash(tx, ty, salt);
      if (gd[i] && tile % NO_WEAR_ONE_IN !== 0) {
        const amount = 0.5 + ((tile >>> 8) & 0xff) / 255;
        const hv = variantHash(x, y, salt + 7);
        if ((hv & 0xff) / 255 < WEAR_CHANCE[gd[i]!]! * amount) {
          const bit = (hv >>> 8) & 3;
          out.wear.push({
            x,
            y,
            kind: gd[i]! >= 2 ? WEAR_SOFT : bit === 0 ? WEAR_FLECK : WEAR_BARE,
          });
        }
      }
      if ((gd[i] && gd[i]! <= 2) || pd[i]) {
        spot[i] = 1;
        const key = ty * width + tx;
        const list = cand.get(key);
        if (list) list.push(i);
        else cand.set(key, [i]);
      }
    }
  for (const [key, list] of [...cand].sort((a, b) => a[0] - b[0])) {
    const tx = key % width;
    const ty = (key - tx) / width;
    const hv = variantHash(tx, ty, salt + 31);
    if ((hv & 0xff) / 255 >= PEBBLE_CHANCE) continue;
    const count = ((hv >>> 8) & 0xff) / 255 < 0.3 ? 2 : 1;
    for (let n = 0; n < count; n++) {
      const pv = variantHash(tx * 4 + n, ty, salt + 53);
      const i = list[pv % list.length]!;
      const x = i % w;
      const y = (i - x) / w;
      const r = ((pv >>> 8) & 0xff) / 255;
      const pw = r < 0.55 ? 1 : r < 0.85 ? 2 : 3;
      const ph = r >= 0.55 && r < 0.7 ? 1 : pw === 1 ? 1 : r < 0.92 ? 1 : 2;
      let ok = x + pw <= w && y + ph <= h;
      for (let dy = 0; dy < ph && ok; dy++)
        for (let dx = 0; dx < pw && ok; dx++)
          ok = spot[(y + dy) * w + x + dx] === 1 && tileOk(x + dx, y + dy);
      if (ok) out.pebbles.push({ x, y, w: pw, h: ph });
    }
  }
  return out;
}
