import { describe, expect, it } from "vitest";
import {
  EARTH,
  GRASS,
  groundShape,
  OTHER,
  type GroundKind,
} from "../src/core/groundshape";

const TS = 16;
const W = 24;
const H = 18;
/** A 14 by 9 tile earth rectangle in grass. */
const rect = (x: number, y: number): GroundKind =>
  x >= 5 && x <= 18 && y >= 4 && y <= 12 ? EARTH : GRASS;

/** The longest straight run of the outline, in pixels, along rows and columns. */
function longestRun(inside: Uint8Array, w: number, h: number): number {
  let best = 0;
  // Horizontal edges: inside here, outside the pixel above (or below).
  for (const dy of [-1, 1])
    for (let y = 1; y < h - 1; y++) {
      let run = 0;
      for (let x = 0; x < w; x++) {
        const e = inside[y * w + x] === 1 && inside[(y + dy) * w + x] === 0;
        run = e ? run + 1 : 0;
        best = Math.max(best, run);
      }
    }
  for (const dx of [-1, 1])
    for (let x = 1; x < w - 1; x++) {
      let run = 0;
      for (let y = 0; y < h; y++) {
        const e = inside[y * w + x] === 1 && inside[y * w + x + dx] === 0;
        run = e ? run + 1 : 0;
        best = Math.max(best, run);
      }
    }
  return best;
}

describe("field earth outlines (note 125 step 2)", () => {
  it("is stable per seed and differs between seeds", () => {
    const a = groundShape(W, H, TS, rect, 7);
    const b = groundShape(W, H, TS, rect, 7);
    const c = groundShape(W, H, TS, rect, 8);
    expect(a.inside).toEqual(b.inside);
    expect(a.inside).not.toEqual(c.inside);
  });

  it("has no straight run over four tiles on a rectangle", () => {
    for (const seed of [1, 2, 3, 99, 12345]) {
      const s = groundShape(W, H, TS, rect, seed);
      expect(longestRun(s.inside, s.w, s.h)).toBeLessThanOrEqual(4 * TS);
    }
  });

  it("stays within one tile of the tile mask", () => {
    for (const seed of [1, 2, 3]) {
      const s = groundShape(W, H, TS, rect, seed);
      for (let y = 0; y < s.h; y++)
        for (let x = 0; x < s.w; x++) {
          const tx = Math.floor(x / TS);
          const ty = Math.floor(y / TS);
          let earth = false;
          let grass = false;
          for (let dy = -1; dy <= 1; dy++)
            for (let dx = -1; dx <= 1; dx++) {
              if (rect(tx + dx, ty + dy) === EARTH) earth = true;
              else grass = true;
            }
          if (s.inside[y * s.w + x]) expect(earth).toBe(true);
          else expect(grass).toBe(true);
        }
    }
  });

  it("keeps the tile edge next to anything else", () => {
    // A path column at x 10 through the rectangle: its tiles and their neighbours keep
    // the tile mask.
    const kind = (x: number, y: number): GroundKind =>
      x === 10 ? OTHER : rect(x, y);
    const s = groundShape(W, H, TS, kind, 5);
    for (const tx of [9, 10, 11])
      for (const ty of [3, 4, 12, 13]) {
        expect(s.band[ty * W + tx]).toBe(0);
        const px = tx * TS + 8 + (ty * TS + 8) * s.w;
        expect(s.inside[px]).toBe(kind(tx, ty) === EARTH ? 1 : 0);
      }
    expect(s.band[4 * W + 5]).toBe(1);
  });
});
