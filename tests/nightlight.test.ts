import { describe, expect, it } from "vitest";
import { DAY_END, nightDepth, nightTint } from "../src/core/clock";

describe("nightDepth", () => {
  it("is 0 by day and until an hour before nightfall", () => {
    expect(nightDepth("spring", 12 * 60)).toBe(0);
    expect(nightDepth("spring", 19 * 60)).toBe(0);
  });
  it("reaches 0.6 at an hour after nightfall", () => {
    expect(nightDepth("spring", 21 * 60)).toBeCloseTo(0.6, 5);
  });
  it("keeps rising to 1 at the day's end", () => {
    expect(nightDepth("spring", 22 * 60)).toBeCloseTo(0.7, 1);
    expect(nightDepth("spring", 25 * 60)).toBeCloseTo(0.93, 1);
    expect(nightDepth("spring", DAY_END)).toBe(1);
  });
  it("moves with the season", () => {
    expect(nightDepth("winter", 18 * 60)).toBeGreaterThan(
      nightDepth("spring", 18 * 60),
    );
    expect(nightDepth("winter", 17 * 60)).toBe(0);
  });
});

describe("nightTint", () => {
  it("is white at 0 and the wine lean at 1", () => {
    expect(nightTint(0)).toEqual([1, 1, 1]);
    const [r, g, b] = nightTint(1);
    expect(r).toBeCloseTo(0.13, 5);
    expect(g).toBeCloseTo(0.09, 5);
    expect(b).toBeCloseTo(0.3, 5);
  });
});
