import { describe, expect, it } from "vitest";
import { FLOOR_SHADES, floorShade } from "../src/core/floorshade";

const rgb = (s: string): number[] => (s.match(/\d+/g) ?? []).map(Number);

describe("floorShade", () => {
  it("keeps spring's built shade", () => {
    expect(floorShade("spring")).toBe("rgb(92, 104, 96)");
  });
  it("has a valid rgb shade for every season", () => {
    for (const s of ["spring", "summer", "fall", "winter"] as const) {
      const c = rgb(FLOOR_SHADES[s]);
      expect(c).toHaveLength(3);
      for (const v of c) expect(v).toBeLessThanOrEqual(255);
    }
  });
  it("fall is not green or red heavy, winter is blue and lighter", () => {
    const [fr, fg, fb] = rgb(floorShade("fall")) as [number, number, number];
    expect(Math.abs(fr - fb)).toBeLessThan(12);
    expect(fg - fr).toBeLessThan(8);
    const [wr, wg, wb] = rgb(floorShade("winter")) as [number, number, number];
    expect(wb).toBeGreaterThan(wg);
    expect(wg).toBeGreaterThan(wr);
  });
});
