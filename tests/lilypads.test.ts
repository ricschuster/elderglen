import { describe, expect, it } from "vitest";
import { deepWater, lilyPads, padsFloat } from "../src/core/lilypads";
import { maps } from "../src/content/maps";

const TS = 16;

/** A rectangle of water (x0..x1, y0..y1) on a w by h map. */
const pond =
  (x0: number, y0: number, x1: number, y1: number) => (x: number, y: number) =>
    x >= x0 && x <= x1 && y >= y0 && y <= y1;

describe("lily pads (note 119 step 11.5)", () => {
  it("do not float on the frozen pond in winter", () => {
    expect(["spring", "summer", "fall", "winter"].map(padsFloat)).toEqual([
      true,
      true,
      true,
      false,
    ]);
  });

  it("are the same every time for the same water", () => {
    const water = pond(2, 2, 17, 14);
    expect(lilyPads(20, 18, TS, water, 5)).toEqual(
      lilyPads(20, 18, TS, water, 5),
    );
  });

  it("float only over deep water, so no pad touches the bank", () => {
    const water = pond(2, 2, 17, 14);
    const pads = lilyPads(20, 18, TS, water, 5);
    expect(pads.length).toBeGreaterThan(0);
    for (const p of pads) {
      const tx = Math.floor(p.x / TS);
      const ty = Math.floor(p.y / TS);
      expect(deepWater(water, tx, ty)).toBe(true);
      expect(p.picture).toBeGreaterThanOrEqual(0);
      expect(p.picture).toBeLessThan(5);
    }
  });

  it("come in a few clusters, not one pad a tile", () => {
    const water = pond(2, 2, 17, 14);
    const pads = lilyPads(20, 18, TS, water, 5);
    // 16 by 13 tiles of water: a handful of clusters of two to four pads.
    expect(pads.length).toBeLessThan(16 * 13 * 0.15);
  });

  it("give a small pond with open water a cluster of its own", () => {
    const water = pond(3, 3, 6, 6);
    const pads = lilyPads(10, 10, TS, water, 5);
    expect(pads.length).toBeGreaterThan(0);
  });

  it("leave water with no deep tile bare", () => {
    expect(lilyPads(10, 10, TS, pond(3, 3, 4, 8), 5)).toEqual([]);
    expect(lilyPads(10, 10, TS, pond(2, 2, 7, 7), 0)).toEqual([]);
  });

  it("are drawn top to bottom", () => {
    const pads = lilyPads(20, 18, TS, pond(2, 2, 17, 14), 5);
    for (let i = 1; i < pads.length; i++)
      expect(pads[i]!.y).toBeGreaterThanOrEqual(pads[i - 1]!.y);
  });

  it("show on both ponds of the Standard farm", () => {
    const map = maps.get("farm")!;
    const water = (x: number, y: number) => map.isWater(x, y);
    const pads = lilyPads(map.width, map.height, TS, water, 5);
    expect(pads.some((p) => p.x < 50 * TS)).toBe(true);
    expect(pads.some((p) => p.x > 60 * TS)).toBe(true);
  });

  it("never leave a lone pad: every cluster has at least two", () => {
    const map = maps.get("farm")!;
    const water = (x: number, y: number) => map.isWater(x, y);
    const pads = lilyPads(map.width, map.height, TS, water, 5);
    // Pads of a cluster sit within a tile and a half of each other; a lone pad has no
    // neighbour that close.
    for (const p of pads)
      expect(
        pads.some(
          (q) => q !== p && Math.hypot(q.x - p.x, q.y - p.y) < TS * 1.5,
        ),
      ).toBe(true);
    // The small pond by the festival entry keeps a cluster of two to four pads.
    const small = pads.filter((p) => p.x > 60 * TS);
    expect(small.length).toBeGreaterThanOrEqual(2);
    expect(small.length).toBeLessThanOrEqual(4);
  });

  it("give even a pond with one deep tile two pads or none", () => {
    // A 3 by 3 pond has a single deep tile; the offsets that fall off it are swapped
    // for their mirrors, so the cluster holds two or more pads, never one.
    const pads = lilyPads(10, 10, TS, pond(3, 3, 5, 5), 5);
    expect(pads.length === 0 || pads.length >= 2).toBe(true);
  });
});
