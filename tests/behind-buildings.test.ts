import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";

const strips = maps.ids.flatMap((id) => {
  const map = maps.get(id);
  return map.regions
    .filter((r) => r.id.startsWith("behind-"))
    .map((r) => ({ id, map, r }));
});

describe("the ground behind a building (note 146 G12)", () => {
  // Not the mine: its mouth stands in the rock face, with no ground behind it (note 147 M2).
  // Nor the fisher's hut: the lake lies behind it (note 138).
  it("every Hearthwell house, the cottage and every outlying building has a strip", () => {
    const town = maps.get("hearthwell");
    for (const lot of town.regions.filter((r) => r.id.startsWith("lot-")))
      expect(
        strips.some((s) => s.r.id === `behind-${lot.id.slice(4)}`),
        lot.id,
      ).toBe(true);
    for (const id of ["house", "elf", "farmstead", "hermit", "forge", "tent"])
      expect(
        strips.some((s) => s.r.id === `behind-${id}`),
        id,
      ).toBe(true);
  });

  it("is walkable, reached from an entry, and backs on the solid footprint", () => {
    for (const { id, map, r } of strips) {
      const walk = new Set(map.entries.flatMap((e) => [...map.reachable(e)]));
      for (let x = r.x; x < r.x + r.w; x++) {
        const at = `${id}:${r.id} column ${x}`;
        for (let y = r.y; y < r.y + r.h; y++)
          expect(walk.has(`${x},${y}`), at).toBe(true);
        expect(map.isBlocked(x, r.y + r.h), at).toBe(true);
        expect(map.isPad(x, r.y), at).toBe(true);
      }
    }
  });
});
