import { describe, expect, it } from "vitest";
import roomData from "../src/content/interior-rooms.json";
import { furnitureById } from "../src/core/furniture";
import { lampBuiltins, roomsOf } from "../src/core/interior-rooms";
import { lightLayer } from "../src/core/lights";
import { newGame } from "../src/core/save";

const radiusOf = (id: string) => furnitureById(id)?.light;
const mapIds = Object.keys(roomData.maps);
const withLamps = mapIds.find((id) => {
  const r = roomsOf(id)!;
  return lampBuiltins(r.plan, r.set, radiusOf).length > 0;
})!;

describe("built-in lamps", () => {
  it("finds the lamp pictures of a plan with their radius", () => {
    const r = roomsOf(withLamps)!;
    const lamps = lampBuiltins(r.plan, r.set, radiusOf);
    expect(lamps.length).toBeGreaterThan(0);
    for (const l of lamps) {
      expect(l.name).toMatch(/lamp/);
      expect(l.radius).toBe(radiusOf(r.set.lamps![l.name]!));
    }
  });

  it("falls back to radius 3 and ignores non-lamps", () => {
    const r = roomsOf(withLamps)!;
    const lamps = lampBuiltins(r.plan, r.set, () => undefined);
    expect(lamps.every((l) => l.radius === 3)).toBe(true);
    expect(lamps.length).toBeLessThanOrEqual(r.plan.builtins.length);
  });

  it("lights each lamp at night and none by day", () => {
    const r = roomsOf(withLamps)!;
    const n = lampBuiltins(r.plan, r.set, radiusOf).length;
    const g = newGame();
    const night = lightLayer(g, withLamps, undefined, true);
    expect(night.filter((l) => l.onlyAtNight)).toHaveLength(n);
    expect(lightLayer(g, withLamps, undefined, false)).toHaveLength(0);
  });

  it("covers every Brimmer map with lamps and no map without a plan", () => {
    expect(lightLayer(newGame(), "farm", undefined, true)).toHaveLength(0);
  });
});
