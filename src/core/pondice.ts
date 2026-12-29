/**
 * Winter pond ice (note 120 W5). The water sheet's edge pieces carry a thin band of ice
 * (3 px) at the bank. This lays a wide shelf over the open water inside the smoothed
 * pond outline: about a tile of ice from the bank, a wavy inner edge onto open water, a
 * rim of pale ice on the open side and a few cracks. A pond too small to hold an open
 * middle freezes over. Pure: no Phaser, no DOM.
 */
import { variantHash } from "./dualgrid";
import { atOnce, drop, type Work } from "./work";
import { distanceWork } from "./pondshape";

/** What an ice map holds per pixel. */
export const ICE_NONE = 0;
export const ICE_BODY = 1;
export const ICE_RIM = 2;
export const ICE_CRACK = 3;
export const ICE_SPECK = 4;

/** The ice starts here (px from the outline): past the edge piece's own ice rows. */
export const ICE_FROM = 8;
/** The shelf's mean width from the outline, and how far its wave swings either way. */
export const ICE_BAND = 17;
export const ICE_SWING = 7;
/** A pond whose deepest pixel is at least this far from the outline keeps open water. */
export const ICE_OPEN_DEPTH = 22;
/** Open water left in the middle of such a pond: pixels of the deepest point. */
export const ICE_OPEN_CORE = 3;

/** Smooth value noise in 0..1, a cell of `cell` pixels. */
function noise(x: number, y: number, cell: number, seed: number): number {
  const gx = Math.floor(x / cell);
  const gy = Math.floor(y / cell);
  const fx = (x - gx * cell) / cell;
  const fy = (y - gy * cell) / cell;
  const s = (t: number) => t * t * (3 - 2 * t);
  const v = (i: number, j: number) =>
    (variantHash(gx + i, gy + j, seed) & 0xffff) / 0xffff;
  const top = v(0, 0) + (v(1, 0) - v(0, 0)) * s(fx);
  const bot = v(0, 1) + (v(1, 1) - v(0, 1)) * s(fx);
  return top + (bot - top) * s(fy);
}

/**
 * The ice over one pond's box: `inside` is 1 inside the pond outline over a `w` by `h`
 * box whose top left is map pixel (x0, y0); the hash and wave use map pixels so the
 * result does not depend on the box. `share` says how much of its width the shelf keeps at a
 * map pixel, 0 to 1: it thins out where a river nears the sea. Returns `ICE_*` per pixel.
 */
export function* pondIceWork(
  inside: Uint8Array,
  w: number,
  h: number,
  x0: number,
  y0: number,
  seed = 0,
  share: (x: number, y: number) => number = () => 1,
): Work<Uint8Array> {
  const dist = yield* distanceWork(inside, w, h, 1, 200);
  let deepest = 0;
  for (let i = 0; i < w * h; i++)
    if (inside[i] && dist[i]! > deepest) deepest = dist[i]!;
  // Where the shelf may reach: all the way in a small pond, else short of the middle.
  const reach = deepest >= ICE_OPEN_DEPTH ? deepest - ICE_OPEN_CORE : Infinity;
  const width = (x: number, y: number) => {
    const n =
      noise(x0 + x, y0 + y, 9, seed) * 0.65 +
      noise(x0 + x, y0 + y, 5, seed + 1) * 0.35;
    return (
      Math.min(reach, ICE_BAND + (n - 0.5) * 2 * ICE_SWING) *
      share(x0 + x, y0 + y)
    );
  };
  const ice = (x: number, y: number) =>
    x >= 0 &&
    y >= 0 &&
    x < w &&
    y < h &&
    inside[y * w + x] === 1 &&
    dist[y * w + x]! >= ICE_FROM &&
    dist[y * w + x]! <= width(x, y);
  const out = new Uint8Array(w * h);
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    for (let x = 0; x < w; x++) {
      if (!ice(x, y)) continue;
      const open =
        inside[y * w + x] === 1 &&
        (!ice(x - 1, y) ||
          !ice(x + 1, y) ||
          !ice(x, y - 1) ||
          !ice(x, y + 1)) &&
        dist[y * w + x]! > ICE_FROM + 1;
      let kind = open ? ICE_RIM : ICE_BODY;
      if (kind === ICE_BODY) {
        // Cracks run 2 px along a row; pale flecks sprinkle the body.
        if (variantHash((x0 + x) >> 1, y0 + y, seed + 7) % 29 === 0)
          kind = ICE_CRACK;
        else if (variantHash(x0 + x, y0 + y, seed + 11) % 9 === 0)
          kind = ICE_SPECK;
      }
      out[y * w + x] = kind;
    }
  }
  drop(dist);
  return out;
}

export const pondIce = atOnce(pondIceWork);
