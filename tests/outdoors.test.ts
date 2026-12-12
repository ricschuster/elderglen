import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import { isOutdoorMap } from "../src/core/blocking";
import {
  LAMPS_ON_DEPTH,
  NIGHTFALL,
  lampsLit,
  nightDepth,
} from "../src/core/clock";
import { mineMapId } from "../src/core/mines";

const OUTDOORS = [
  "farm",
  "farm-woodland",
  "green",
  "hedge",
  "hedge-even",
  "hearthwell",
  "outpost",
  "forest",
  "cove",
  "delta",
  "mountain",
  "quarry",
  "secret-woods",
];

describe("isOutdoorMap (note 129, N3)", () => {
  it("is true for the open maps and false for every other real map", () => {
    for (const id of maps.ids) {
      expect([id, isOutdoorMap(maps.get(id), id)]).toEqual([
        id,
        OUTDOORS.includes(id),
      ]);
    }
  });

  it("lists only real maps, and never counts a mine floor", () => {
    for (const id of OUTDOORS) expect(maps.ids).toContain(id);
    expect(isOutdoorMap(maps.get("mine"), mineMapId(3))).toBe(false);
  });
});

describe("lamps on (note 129, N3)", () => {
  it("lights at a night depth of LAMPS_ON_DEPTH, not at the fade start", () => {
    for (const season of Object.keys(NIGHTFALL)) {
      const start = NIGHTFALL[season]! - 60;
      expect(lampsLit(season, start)).toBe(false);
      let t = start;
      while (nightDepth(season, t) < LAMPS_ON_DEPTH) t += 10;
      expect(lampsLit(season, t)).toBe(true);
      expect(lampsLit(season, t - 10)).toBe(false);
      expect(t).toBeGreaterThan(start);
    }
  });
});
