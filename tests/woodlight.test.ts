import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import { SEASONS } from "../src/core/calendar";
import { depthMinute, nightDepth } from "../src/core/clock";
import { NIGHT_MULT, NIGHT_MULT_RAIN, nightTint } from "../src/core/clock";
import {
  SHAFTS,
  WOOD_NIGHT,
  WOOD_NIGHT_RAIN,
  nightTintOn,
  shaftPower,
  woodDim,
} from "../src/core/woodlight";

describe("the light of the Secret Woods (note 147 M6)", () => {
  it("keeps a lighter night than elsewhere, dry or wet, on the wood's map only", () => {
    WOOD_NIGHT.forEach((v, i) => {
      expect(v).toBeGreaterThan(NIGHT_MULT[i]!);
      expect(WOOD_NIGHT_RAIN[i]!).toBeGreaterThan(NIGHT_MULT_RAIN[i]!);
      expect(v).toBeLessThan(0.5);
    });
    nightTintOn("secret-woods", 1, false).forEach((v, i) =>
      expect(v).toBeCloseTo(WOOD_NIGHT[i]!),
    );
    expect(nightTintOn("forest", 1, false)).toEqual(nightTint(1, NIGHT_MULT));
  });

  it("dims the woods by day in every season and no other map", () => {
    for (const season of SEASONS) {
      const dim = woodDim("secret-woods", season, 720, false)!;
      for (const v of dim) {
        // Dim, but the player and what can be picked stay easy to see.
        expect(v).toBeLessThan(1);
        expect(v).toBeGreaterThanOrEqual(0.65);
      }
      expect(woodDim("forest", season, 720, false)).toBeUndefined();
    }
    const [r, g, b] = woodDim("secret-woods", "summer", 720, false)!;
    expect(g).toBeGreaterThan(r);
    expect(g).toBeGreaterThan(b);
  });

  it("is weaker in the rain and gone at full night", () => {
    const dry = woodDim("secret-woods", "summer", 720, false)!;
    const wet = woodDim("secret-woods", "summer", 720, true)!;
    dry.forEach((v, i) => expect(wet[i]).toBeGreaterThan(v));
    expect(nightDepth("summer", 1500)).toBe(1);
    expect(woodDim("secret-woods", "summer", 1500, false)).toBeUndefined();
  });

  it("lets the sun in on dry days, over an hour each way, and less in winter", () => {
    for (const season of SEASONS) {
      const full = season === "winter" ? 0.45 : 1;
      const end = depthMinute(season, 0.001);
      expect(shaftPower(season, 360, true)).toBe(0);
      expect(shaftPower(season, 420, true)).toBe(0);
      expect(shaftPower(season, 450, true)).toBeCloseTo(full / 2);
      expect(shaftPower(season, 720, true)).toBe(full);
      expect(shaftPower(season, end - 30, true)).toBeCloseTo(full / 2);
      expect(shaftPower(season, end, true)).toBe(0);
      expect(shaftPower(season, 720, false)).toBe(0);
    }
  });

  it("throws every shaft on open floor", () => {
    for (const [id, shafts] of Object.entries(SHAFTS))
      for (const { x, y } of shafts)
        expect(
          maps.get(id).isBlocked(Math.round(x), Math.round(y)),
          `${id} ${x},${y}`,
        ).toBe(false);
  });
});
