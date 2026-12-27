import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import { homeWay } from "../src/core/homeway";

const open = (id: string) =>
  maps.get(id).exits.filter((e) => e.requires === undefined);

describe("the way home", () => {
  it("points to the house door on both farms", () => {
    expect(homeWay("farm", { x: 44, y: 2 }, open)).toBe("south-east");
    expect(homeWay("farm", { x: 62, y: 50 }, open)).toBe("north");
    expect(homeWay("farm-woodland", { x: 30, y: 25 }, open)).toBe("north-west");
  });
  it("says nothing beside the house", () => {
    expect(homeWay("farm", { x: 62, y: 14 }, open)).toBeUndefined();
  });
  it("points to the way out toward the farm on every other map", () => {
    const at = (id: string, entry: string) => {
      const e = maps.get(id).entry(entry)!;
      return { x: e.x, y: e.y };
    };
    for (const id of ["forest", "hearthwell", "delta"]) {
      const e = at(id, "from_farm");
      // The way out is right beside the way in, so look from the middle of the map.
      const m = maps.get(id);
      const mid = { x: m.width / 2, y: m.height / 2 };
      const out = homeWay(id, mid, open);
      expect(out, id).toBeDefined();
      if (e.x < 5) expect(out, id).toContain("west");
      if (e.y > m.height - 6) expect(out, id).toContain("south");
    }
  });
  it("is silent where no way leads home", () => {
    expect(homeWay("x", { x: 0, y: 0 }, () => [])).toBeUndefined();
  });
});
