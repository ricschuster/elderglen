import { describe, expect, it } from "vitest";
import { DRIFT_FIELD, DRIFTS, snowDrifts } from "../src/core/drifts";

const W = 60;
const H = 40;
const water = (x: number, y: number) => x >= 10 && x < 20 && y >= 5 && y < 15;
const map = {
  width: W,
  height: H,
  ground: (x: number, y: number) => !water(x, y),
};

describe("snowDrifts", () => {
  it("is deterministic and seeded by the map id", () => {
    const a = snowDrifts(map, "winter", "farm");
    expect(snowDrifts(map, "winter", "farm")).toEqual(a);
    expect(snowDrifts(map, "winter", "village")).not.toEqual(a);
  });
  it("is none outside winter", () => {
    for (const s of ["spring", "summer", "fall"] as const)
      expect(snowDrifts(map, s, "farm").some((c) => c)).toBe(false);
  });
  it("never lies off the ground", () => {
    const c = snowDrifts(map, "winter", "farm");
    for (let y = 5 * 16; y < 15 * 16; y++)
      for (let x = 10 * 16; x < 20 * 16; x++) expect(c[y * W * 16 + x]).toBe(0);
  });
  it("covers about the set share of the open ground, with a rim", () => {
    const c = snowDrifts(map, "winter", "farm");
    let open = 0;
    let field = 0;
    for (let y = 0; y < H * 16; y++)
      for (let x = 0; x < W * 16; x++)
        if (map.ground(Math.floor(x / 16), Math.floor(y / 16))) {
          open++;
          if (c[y * W * 16 + x] === DRIFT_FIELD || c[y * W * 16 + x] === 2)
            field++;
        }
    expect(field / open).toBeGreaterThan(DRIFTS.cover - 0.05);
    expect(field / open).toBeLessThan(DRIFTS.cover + 0.05);
    expect(c.some((v) => v === 3)).toBe(true);
  });
});
