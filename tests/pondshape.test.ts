import { describe, expect, it } from "vitest";
import { DEPTH_CAP, pondShapes } from "../src/core/pondshape";
import { maps } from "../src/content/maps";

const TS = 16;

const rect =
  (x0: number, y0: number, x1: number, y1: number) => (x: number, y: number) =>
    x >= x0 && x <= x1 && y >= y0 && y <= y1;

describe("pond outlines (note 119 step 12.3)", () => {
  it("find one shape for each pond", () => {
    const water = (x: number, y: number) =>
      rect(2, 2, 6, 6)(x, y) || rect(12, 3, 16, 8)(x, y);
    expect(pondShapes(20, 12, TS, water)).toHaveLength(2);
    expect(pondShapes(20, 12, TS, () => false)).toEqual([]);
  });

  it("keep a straight edge on the tile edge", () => {
    const [s] = pondShapes(20, 20, TS, rect(4, 4, 14, 14));
    const at = (px: number, py: number) =>
      s!.inside[(py - s!.y0) * s!.w + (px - s!.x0)];
    // Mid way along the north edge (tile row 4 starts at pixel 64): the level is a
    // little under a half, so the outline sits at most a pixel out.
    expect(at(144, 65)).toBe(1);
    expect(at(144, 61)).toBe(0);
    expect(at(144, 80)).toBe(1);
  });

  it("round a square corner", () => {
    const [s] = pondShapes(20, 20, TS, rect(4, 4, 14, 14));
    const at = (px: number, py: number) =>
      s!.inside[(py - s!.y0) * s!.w + (px - s!.x0)];
    expect(at(64, 64)).toBe(0);
    expect(at(72, 72)).toBe(1);
  });

  it("round a stair into a curve with no run of a whole tile step", () => {
    // A diagonal stair of 2 by 1 tile steps.
    const stair = (x: number, y: number) =>
      y >= 10 + Math.floor(x / 2) && x < 16;
    const [s] = pondShapes(24, 24, TS, stair);
    // The top row of the outline per column moves by at most 2 px between neighbours.
    const top = (px: number) => {
      for (let py = 0; py < s!.h; py++)
        if (s!.inside[py * s!.w + (px - s!.x0)]) return py;
      return -1;
    };
    let worst = 0;
    for (let px = s!.x0 + 40; px < 15 * TS - 20; px++)
      worst = Math.max(worst, Math.abs(top(px + 1) - top(px)));
    expect(worst).toBeLessThanOrEqual(2);
  });

  it("measure depth inside and distance outside", () => {
    const [s] = pondShapes(20, 20, TS, rect(4, 4, 14, 14));
    const i = (px: number, py: number) => (py - s!.y0) * s!.w + (px - s!.x0);
    // The first inside row of the north edge, mid way along it.
    let top = 40;
    while (!s!.inside[i(144, top)]) top++;
    expect(Math.abs(top - 64)).toBeLessThanOrEqual(2);
    expect(s!.depth[i(144, top)]).toBe(1);
    expect(s!.depth[i(144, top + 2)]).toBe(3);
    expect(s!.depth[i(144, 144)]).toBe(DEPTH_CAP);
    expect(s!.outer[i(144, top - 1)]).toBe(1);
    expect(s!.outer[i(144, 42)]).toBe(0);
    expect(s!.depth[i(144, top - 1)]).toBe(0);
    expect(s!.outer[i(144, top + 2)]).toBe(0);
  });

  it("stay near the tiles on both ponds of the Standard farm", () => {
    const map = maps.get("farm")!;
    const water = (x: number, y: number) => map.isWater(x, y);
    const shapes = pondShapes(map.width, map.height, TS, water);
    expect(shapes).toHaveLength(2);
    for (const s of shapes) {
      let inside = 0;
      let tiles = 0;
      for (let y = 0; y < s.h; y++)
        for (let x = 0; x < s.w; x++) {
          const wet = water(
            Math.floor((s.x0 + x) / TS),
            Math.floor((s.y0 + y) / TS),
          );
          if (wet) tiles++;
          if (s.inside[y * s.w + x]) inside++;
        }
      // The outline keeps most of the pond's area (within a sixth either way).
      expect(inside / tiles).toBeGreaterThan(0.85);
      expect(inside / tiles).toBeLessThan(1.15);
    }
  });

  it("tell a pond's own tiles from a neighbour's inside a shared box", () => {
    // A long river (x 1) and a short pond (x 4) apart: the long box spans the pond.
    const water = (x: number, y: number) =>
      (x === 1 && y < 12) || (x >= 3 && x <= 5 && y >= 4 && y <= 6);
    const shapes = pondShapes(8, 12, 16, water);
    expect(shapes).toHaveLength(2);
    const [river, pond] = shapes;
    expect(river!.owns(1, 3)).toBe(true);
    expect(river!.owns(4, 5)).toBe(false);
    expect(pond!.owns(4, 5)).toBe(true);
  });
});
