import { describe, expect, it } from "vitest";
import {
  BARE,
  NO_ROAD,
  onRoad,
  ROAD,
  roadTone,
  snowRoad,
} from "../src/core/wildroad";

const TS = 16;
/** A road three cells wide going down, a trail leaving it to the east. */
const cell = (x: number, y: number) =>
  x >= 2 && x < 5 ? ROAD : y >= 4 && y < 7 && x >= 5 ? BARE : NO_ROAD;

describe("the wild maps' roads (note 147 E4)", () => {
  it("is road on the road and on the grass beside it, trail on the trail", () => {
    expect(onRoad(56, 88, TS, cell, 1)).toBe(true);
    expect(onRoad(28, 20, TS, cell, 1)).toBe(true);
    expect(onRoad(110, 88, TS, cell, 1)).toBe(false);
  });

  it("meets the trail in a wandering seam, not a straight line", () => {
    const ends = new Set<number>();
    for (let y = 68; y < 108; y++) {
      let x = 64;
      while (x < 100 && onRoad(x, y, TS, cell, 1)) x++;
      ends.add(x);
      expect(Math.abs(x - 80)).toBeLessThan(14);
    }
    expect(ends.size).toBeGreaterThan(4);
  });

  it("is paler than the earth it is made of", () => {
    const [r, g, b] = roadTone(190, 140, 90);
    expect(r + g + b).toBeGreaterThan(190 + 140 + 90);
  });

  it("is never blue in winter, and stronger than a trail", () => {
    let road = 0;
    let trail = 0;
    for (let y = 0; y < 32; y++)
      for (let x = 0; x < 32; x++) {
        const a = snowRoad(x, y, true);
        expect(a[2] - a[0]).toBeLessThan(5);
        road += a[0];
        trail += snowRoad(x, y, false)[0];
      }
    expect(road).toBeLessThan(trail);
  });
});
