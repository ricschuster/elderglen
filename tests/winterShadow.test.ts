import { describe, expect, it } from "vitest";
import {
  baseShadowSize,
  crownShadowSize,
  GROUND_SHADOW,
  SHADOW_TINTS,
  shadowTintFor,
  STEP,
  stripShadowMask,
  ovalShadowMask,
} from "../src/core/shadow";
import { floorShade } from "../src/core/floorshade";

describe("ground shadows", () => {
  it("is a translucent dark violet blue, lilac grey over the snow", () => {
    const [r, g, b] = GROUND_SHADOW.rgb;
    expect(b).toBeGreaterThan(r);
    expect(GROUND_SHADOW.alpha).toBeGreaterThan(0.25);
    expect(GROUND_SHADOW.alpha).toBeLessThan(0.55);
    const snow = [199, 255, 255];
    const over = [r, g, b].map(
      (c, i) => c * GROUND_SHADOW.alpha + snow[i]! * (1 - GROUND_SHADOW.alpha),
    );
    expect(over[0]).toBeGreaterThan(140);
    expect(over[0]).toBeLessThan(175);
    // And it darkens grass without turning it blue.
    const grass = [100, 160, 70];
    const dark = [r, g, b].map(
      (c, i) => c * GROUND_SHADOW.alpha + grass[i]! * (1 - GROUND_SHADOW.alpha),
    );
    expect(dark[1]).toBeGreaterThan(dark[2]!);
    expect(dark[1]).toBeLessThan(grass[1]!);
    expect(over[2]).toBeGreaterThan(over[0]!);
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
  it("has a deep centre, a one step ring, a dithered rim and an empty corner", () => {
    const m = ovalShadowMask(40, 14);
    expect(m.rows[7]![20]).toBe(1);
    expect(m.rows[0]![0]).toBe(0);
    expect(new Set(m.rows.flat())).toEqual(new Set([0, STEP.rim, 1]));
    expect(ovalShadowMask(10, 4).width).toBe(10);
    // The rim is not a clean oval: the row widths step unevenly.
    const widths = m.rows.map((r) => r.reduce<number>((a, c) => a + c, 0));
    expect(new Set(widths).size).toBeGreaterThan(4);
  });
  it("is the same every time", () => {
    expect(ovalShadowMask(40, 14)).toEqual(ovalShadowMask(40, 14));
  });
  it("fades a building strip from the wall, with rounded lower corners", () => {
    const { width, height } = baseShadowSize(60);
    const m = stripShadowMask(width, height);
    const mid = Math.floor(width / 2);
    expect(m.rows[0]![mid]).toBe(1);
    expect(m.rows[height - 1]![mid]).toBeLessThan(0.6);
    expect(new Set(m.rows.flat())).toEqual(new Set([0, STEP.rim, 1]));
    expect(m.rows.length).toBe(height);
    expect(m.rows[0]!.length).toBe(width);
    expect(m.rows[0]![0]).toBe(1);
    expect(m.rows[height - 2]![0]).toBe(0);
  });
  it("lightens the winter woods floor above the shadow tone", () => {
    const c = (floorShade("winter").match(/\d+/g) ?? []).map(Number);
    expect(c[0]).toBeGreaterThanOrEqual(190);
  });
  it("tints by the ground under the centre: teal on grass, red brown on dirt and path", () => {
    expect(shadowTintFor("grass", false)).toBe("grass");
    expect(shadowTintFor("dirt", false)).toBe("dirt");
    expect(shadowTintFor("path", false)).toBe("dirt");
    expect(shadowTintFor("other", false)).toBe("grass");
    expect(shadowTintFor("other", false, "dirt")).toBe("dirt");
    expect(shadowTintFor("dirt", true)).toBe("snow");
    const [gr, gg, gb] = SHADOW_TINTS.grass.rgb;
    const [dr, dg, db] = SHADOW_TINTS.dirt.rgb;
    expect(gb).toBeGreaterThan(gr);
    expect(gg).toBeGreaterThan(gr);
    expect(dr).toBeGreaterThan(dg);
    expect(dr).toBeGreaterThan(db);
    expect(SHADOW_TINTS.snow.rgb).toEqual(GROUND_SHADOW.rgb);
  });
});
