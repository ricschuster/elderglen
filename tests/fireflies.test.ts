import { describe, expect, it } from "vitest";
import {
  FIREFLIES,
  fireflies,
  fireflyAt,
  fireflyCount,
  fireflyGlow,
} from "../src/core/fireflies";

describe("the cove's fireflies (note 147 M5)", () => {
  it("fly at the cove, not in the Forest, on dry nights, not in winter", () => {
    expect(fireflyCount("cove", "summer", false)).toBeGreaterThan(0);
    expect(fireflyCount("cove", "summer", true)).toBe(0);
    expect(fireflyCount("cove", "winter", false)).toBe(0);
    expect(fireflyCount("forest", "summer", false)).toBe(0);
  });

  it("fly in the Secret Woods too, over the whole floor (M6)", () => {
    expect(fireflyCount("secret-woods", "fall", false)).toBeGreaterThan(0);
    expect(fireflyCount("secret-woods", "winter", false)).toBe(0);
    expect(FIREFLIES.everywhere).toContain("secret-woods");
    expect(FIREFLIES.everywhere).not.toContain("cove");
  });

  it("glow only once it is dark", () => {
    expect(fireflyGlow(0)).toBe(0);
    expect(fireflyGlow(FIREFLIES.depth)).toBe(0);
    expect(fireflyGlow(1)).toBe(1);
  });

  it("keep to the same spots, on banks, two tiles apart", () => {
    const bank = (x: number, y: number) => x > 3 && y < 12;
    const flies = fireflies(30, 20, bank, 12);
    expect(flies).toEqual(fireflies(30, 20, bank, 12));
    expect(flies).toHaveLength(12);
    for (const f of flies) {
      expect(bank(f.x, f.y)).toBe(true);
      for (const g of flies)
        if (f !== g)
          expect(Math.hypot(f.x - g.x, f.y - g.y)).toBeGreaterThanOrEqual(2);
    }
  });

  it("drift near their spot and swell and fade", () => {
    const fly = { x: 10, y: 10, index: 3 };
    const seen: number[] = [];
    for (let t = 0; t < 20000; t += 100) {
      const at = fireflyAt(fly, 16, t);
      expect(Math.abs(at.x - 168)).toBeLessThanOrEqual(24);
      expect(Math.abs(at.y - 155)).toBeLessThanOrEqual(18);
      expect(at.light).toBeGreaterThanOrEqual(0);
      expect(at.light).toBeLessThanOrEqual(1);
      seen.push(at.light);
    }
    expect(Math.min(...seen)).toBe(0);
    expect(Math.max(...seen)).toBe(1);
  });
});
