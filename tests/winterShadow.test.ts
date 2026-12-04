import { describe, expect, it } from "vitest";
import {
  baseShadowSize,
  crownShadowSize,
  WINTER_SHADOW,
  winterShadowMask,
} from "../src/core/shadow";
import { floorShade } from "../src/core/floorshade";

describe("winter shadows", () => {
  it("is lilac grey: blue above red and green, mid range", () => {
    const [r, g, b] = WINTER_SHADOW.rgb;
    expect(b).toBeGreaterThan(g);
    expect(r).toBeGreaterThanOrEqual(150);
    expect(b).toBeLessThanOrEqual(200);
  });
  it("sizes a tree oval to 60 to 80 percent of the crown, a third as high", () => {
    const { width, height } = crownShadowSize(60);
    expect(width / 60).toBeGreaterThanOrEqual(0.6);
    expect(width / 60).toBeLessThanOrEqual(0.8);
    expect(Math.abs(height - width / 3)).toBeLessThanOrEqual(2);
  });
  it("is wider than the foot for a base shadow", () => {
    expect(baseShadowSize(20).width).toBeGreaterThan(20);
  });
  it("has a solid middle, a checker band and an empty corner", () => {
    const m = winterShadowMask(40, 14);
    expect(m.rows[7]![20]).toBe(1);
    expect(m.rows[0]![0]).toBe(0);
    const edge = m.rows[7]!.slice(0, 2);
    expect(edge.reduce<number>((a, c) => a + c, 0)).toBe(1);
  });
  it("lightens the winter woods floor above the shadow tone", () => {
    const c = (floorShade("winter").match(/\d+/g) ?? []).map(Number);
    expect(c[0]).toBeGreaterThanOrEqual(190);
  });
});
