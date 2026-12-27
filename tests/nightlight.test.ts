import { describe, expect, it } from "vitest";
import {
  DAY_END,
  NIGHT_MULT,
  NIGHT_MULT_INDOORS,
  NIGHT_MULT_RAIN,
  RAIN_CAST,
  darknessIndoors,
  windowLight,
  nightDepth,
  nightTint,
  outdoorNightTint,
  rainLayers,
} from "../src/core/clock";

describe("nightDepth", () => {
  it("is 0 by day and until the fade starts (18:00, 18:00, 17:00, 15:00)", () => {
    expect(nightDepth("spring", 12 * 60)).toBe(0);
    expect(nightDepth("spring", 18 * 60)).toBe(0);
    expect(nightDepth("summer", 18 * 60)).toBe(0);
    expect(nightDepth("fall", 17 * 60)).toBe(0);
    expect(nightDepth("winter", 15 * 60)).toBe(0);
    expect(nightDepth("winter", 15 * 60 + 30)).toBeGreaterThan(0);
  });
  it("rises smoothly and reaches 1 285 minutes after the start", () => {
    expect(nightDepth("spring", 20 * 60)).toBeGreaterThan(0.2);
    expect(nightDepth("spring", 20 * 60)).toBeLessThan(0.6);
    expect(nightDepth("spring", 18 * 60 + 285)).toBe(1);
    expect(nightDepth("winter", 15 * 60 + 284)).toBeLessThan(1);
    expect(nightDepth("winter", 15 * 60 + 285)).toBe(1);
  });
  it("holds flat after full dark to the day's end", () => {
    expect(nightDepth("spring", 23 * 60)).toBe(1);
    expect(nightDepth("spring", 25 * 60)).toBe(1);
    expect(nightDepth("spring", DAY_END)).toBe(1);
    expect(nightDepth("winter", 22 * 60)).toBe(1);
  });
  it("moves with the season", () => {
    expect(nightDepth("winter", 18 * 60)).toBeGreaterThan(
      nightDepth("spring", 18 * 60),
    );
  });
});

describe("darknessIndoors", () => {
  it("is 0 until the outdoor fade starts, rises straight over two hours, then holds", () => {
    expect(darknessIndoors("spring", 12 * 60)).toBe(0);
    expect(darknessIndoors("spring", 18 * 60)).toBe(0);
    expect(darknessIndoors("spring", 19 * 60)).toBeCloseTo(0.5, 5);
    expect(darknessIndoors("spring", 20 * 60)).toBe(1);
    expect(darknessIndoors("spring", 25 * 60)).toBe(1);
    expect(darknessIndoors("winter", 15 * 60)).toBe(0);
    expect(darknessIndoors("winter", 17 * 60)).toBe(1);
  });
});

describe("nightTint", () => {
  it("is white at 0 and the wine lean at 1", () => {
    expect(nightTint(0)).toEqual([1, 1, 1]);
    const [r, g, b] = nightTint(1);
    expect(r).toBeCloseTo(0.24, 5);
    expect(g).toBeCloseTo(0.18, 5);
    expect(b).toBeCloseTo(0.44, 5);
  });
  it("uses the rain colour while it rains outdoors, the clear one otherwise", () => {
    expect(outdoorNightTint(1, true)).toEqual(nightTint(1, NIGHT_MULT_RAIN));
    expect(outdoorNightTint(1, false)).toEqual(nightTint(1, NIGHT_MULT));
    expect(outdoorNightTint(1, true)[1]).toBeCloseTo(0.32, 5);
    expect(outdoorNightTint(0, true)).toEqual([1, 1, 1]);
  });
  it("has an indoor blue violet that keeps blue", () => {
    const [r, g, b] = nightTint(1, NIGHT_MULT_INDOORS);
    expect(r).toBeCloseTo(0.52, 5);
    expect(g).toBeCloseTo(0.34, 5);
    expect(b).toBeCloseTo(0.88, 5);
  });
});

describe("rain cast", () => {
  it("is Stardew's scale and offset", () => {
    expect(RAIN_CAST.scale).toEqual([0.73, 0.79, 0.78]);
    expect(RAIN_CAST.offset).toEqual([-29, -3, 52]);
  });
  it("renders as a multiply and an additive layer, adding only the blue lift", () => {
    const { mul, add } = rainLayers();
    expect(add).toEqual([0, 0, 52]);
    expect(mul[0]).toBeLessThan(0.73);
    expect(mul[1]).toBeLessThan(0.79);
    expect(mul[2]).toBe(0.78);
    for (const m of mul) expect(m).toBeGreaterThan(0);
  });
});

describe("windowLight", () => {
  it("is full by day, gone at full indoor night, and mirrors the indoor dark between", () => {
    expect(windowLight("winter", 12 * 60)).toBe(1);
    expect(windowLight("winter", 18 * 60)).toBe(0);
    expect(windowLight("winter", 16 * 60)).toBeCloseTo(
      1 - darknessIndoors("winter", 16 * 60),
    );
    expect(windowLight("winter", 16 * 60)).toBeGreaterThan(0);
    expect(windowLight("winter", 16 * 60)).toBeLessThan(1);
  });
});
