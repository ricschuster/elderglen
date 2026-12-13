import { describe, expect, it } from "vitest";
import { BANDS } from "../src/core/mines";
import { mineLight } from "../src/core/minelight";

describe("mine light", () => {
  it("gives each band its colour outside the late floors", () => {
    for (const b of BANDS) {
      expect(mineLight(b.floors[0])).toEqual(b.light);
      expect(mineLight(b.floors[1])).toEqual(b.light);
    }
  });
  it("gives the late floors of each band their darker light", () => {
    for (const b of BANDS) {
      const [lo, hi] = b.late.floors;
      expect(mineLight(lo)).toEqual(b.late.light);
      expect(mineLight(hi)).toEqual(b.late.light);
      expect(mineLight(lo - 1)).toEqual(b.light);
      expect(lo).toBeGreaterThan(b.floors[0]);
      expect(hi).toBeLessThan(b.floors[1]);
    }
    expect(mineLight(35)[0]).toBeLessThan(mineLight(10)[0]);
  });
});
