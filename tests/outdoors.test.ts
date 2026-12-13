import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import { isOutdoorMap } from "../src/core/blocking";
import {
  LAMPS_ON_DEPTH,
  MUSIC_NIGHT_DEPTH,
  NIGHTFALL,
  PET_IN_DEPTH,
  WINDOWS_LIT_DEPTH,
  depthMinute,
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

describe("one dark reference (note 129, ruling 10)", () => {
  const cross = (season: string, depth: number) => depthMinute(season, depth);

  it("depthMinute is the first minute a depth is reached", () => {
    for (const season of ["spring", "summer", "fall", "winter"])
      for (const d of [0.05, 0.1, 0.3, 0.5, 0.9]) {
        const m = depthMinute(season, d);
        expect(nightDepth(season, m)).toBeGreaterThanOrEqual(d);
        expect(nightDepth(season, m - 1)).toBeLessThan(d);
      }
  });

  it("music turns to night mid evening, earlier in winter", () => {
    expect(cross("spring", MUSIC_NIGHT_DEPTH)).toBeGreaterThanOrEqual(
      19 * 60 + 30,
    );
    expect(cross("spring", MUSIC_NIGHT_DEPTH)).toBeLessThanOrEqual(21 * 60);
    expect(cross("winter", MUSIC_NIGHT_DEPTH)).toBeLessThan(
      cross("fall", MUSIC_NIGHT_DEPTH),
    );
    expect(cross("fall", MUSIC_NIGHT_DEPTH)).toBeLessThan(
      cross("spring", MUSIC_NIGHT_DEPTH),
    );
  });

  it("windows start before the pet goes in, which is after lamps", () => {
    for (const s of ["spring", "fall", "winter"]) {
      expect(cross(s, WINDOWS_LIT_DEPTH.from)).toBeLessThan(
        cross(s, LAMPS_ON_DEPTH),
      );
      expect(cross(s, LAMPS_ON_DEPTH)).toBeLessThan(cross(s, PET_IN_DEPTH));
      expect(cross(s, WINDOWS_LIT_DEPTH.full)).toBeLessThanOrEqual(
        cross(s, PET_IN_DEPTH),
      );
    }
  });

  it("the pet goes in later in summer than in winter", () => {
    expect(cross("summer", PET_IN_DEPTH)).toBeGreaterThan(
      cross("winter", PET_IN_DEPTH),
    );
  });
});
