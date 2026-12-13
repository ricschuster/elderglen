import { describe, expect, it } from "vitest";
import {
  coveringKey,
  floorNinth,
  floorSource,
  wallSource,
} from "../src/core/coverings";

describe("covering pictures (note 135 ruling 3)", () => {
  it("names the texture from the decor id", () => {
    expect(coveringKey("floor-planks")).toBe("int-floor-planks");
  });

  it("cuts the wallpaper strip by face row, clamped", () => {
    expect(wallSource(0)).toEqual([0, 0]);
    expect(wallSource(1)).toEqual([0, 16]);
    expect(wallSource(2)).toEqual([0, 32]);
    expect(wallSource(5)).toEqual([0, 32]);
  });

  it("picks a floor ninth by the cell's place in its 3 by 3 group", () => {
    expect(floorNinth(0, 0)).toBe(0);
    expect(floorNinth(2, 0)).toBe(2);
    expect(floorNinth(1, 1)).toBe(4);
    expect(floorNinth(5, 8)).toBe(8);
    expect(floorNinth(3, 3)).toBe(0);
    expect(floorSource(2, 1)).toEqual([32, 16]);
  });

  it("covers all nine ninths over any 3 by 3 group", () => {
    const groups: [number, number][] = [
      [0, 0],
      [7, 4],
      [30, 21],
    ];
    for (const [bx, by] of groups) {
      const seen = new Set<number>();
      for (let y = 0; y < 3; y++)
        for (let x = 0; x < 3; x++)
          seen.add(
            floorNinth(Math.floor(bx / 3) * 3 + x, Math.floor(by / 3) * 3 + y),
          );
      expect(seen.size).toBe(9);
    }
  });

  it("is continuous: neighbours in a group are neighbours in the block", () => {
    const [ax] = floorSource(3, 4);
    const [bx] = floorSource(4, 4);
    expect(bx - ax).toBe(16);
  });
});
