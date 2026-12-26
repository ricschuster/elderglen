import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import { hasGroundArt, isWildGround } from "../src/core/farmtypes";
import {
  EARTH_SHEETS,
  earthKindOf,
  earthSheetsOf,
  hasWoodsArt,
  LONE_TREES,
  waterLookAt,
  waterLookOf,
  woodMasses,
  woodWeightsOf,
} from "../src/core/groundkind";
import { LAKE_ODDS, LAKE_SPACING, lilyPads } from "../src/core/lilypads";

describe("ground kinds (note 147 E1)", () => {
  it("paints the ground of every outdoor map", () => {
    for (const id of ["farm", "hearthwell", "forest", "delta", "hedge-even"])
      expect(hasGroundArt(id)).toBe(true);
    expect(hasGroundArt("house")).toBe(false);
    expect(isWildGround("farm")).toBe(false);
    expect(isWildGround("hearthwell")).toBe(false);
  });

  it("reads the earth cells as sand on the shore, stone in the Quarry and on the Mountain, else earth", () => {
    expect(["delta", "cove"].map(earthKindOf)).toEqual(["sand", "sand"]);
    expect(["quarry", "mountain"].map(earthKindOf)).toEqual(["stone", "stone"]);
    for (const id of ["farm", "hearthwell", "forest", "green"])
      expect(earthKindOf(id)).toBe("earth");
  });

  it("falls back to the earth sheets when a kind's own are not all there", () => {
    expect(earthSheetsOf("delta", () => true).earth).toBe(
      "ground-sand-spring-",
    );
    for (const has of [() => false, (p: string) => !p.includes("-lip-")])
      expect(earthSheetsOf("delta", has)).toEqual({
        kind: "sand",
        ...EARTH_SHEETS.earth,
      });
  });

  it("draws the hedge mazes' walls by their own pass, not as woods", () => {
    // The village has the painted woods without being a wild map (note 147 W2).
    expect(["forest", "green", "farm", "hearthwell"].every(hasWoodsArt)).toBe(
      true,
    );
    expect(["hedge", "hedge-even"].some(hasWoodsArt)).toBe(false);
    expect(woodWeightsOf("mountain")![0]![0]).toBe("pine");
    expect(woodWeightsOf("forest")).toBeUndefined();
  });
});

describe("water looks", () => {
  it("tells the sea, still water and rivers apart by the water zones", () => {
    const delta = maps.get("delta");
    expect(waterLookAt(delta, 23, 40)).toBe("still");
    expect(waterLookAt(delta, 63, 10)).toBe("river");
    expect(waterLookAt(delta, 70, 60)).toBe("sea");
    expect(waterLookAt(delta, 87, 41)).toBe("sea");
    expect(waterLookAt(delta, 5, 5)).toBeUndefined();
    expect(waterLookOf("cove")).toBe("still");
  });

  it("floats pads on the marsh lake only, in sensible numbers", () => {
    const delta = maps.get("delta");
    const still = (x: number, y: number) =>
      waterLookAt(delta, x, y) === "still";
    const pads = lilyPads(100, 70, 16, still, 5, LAKE_ODDS, LAKE_SPACING);
    expect(pads.length).toBeGreaterThan(8);
    expect(pads.length).toBeLessThan(60);
    for (const p of pads)
      expect(still(Math.floor(p.x / 16), Math.floor(p.y / 16))).toBe(true);
  });
});

describe("wood masses", () => {
  const masses = (rows: string[]) => {
    const w = rows[0]!.length;
    const m = woodMasses(w, rows.length, (x, y) => rows[y]![x] === "T");
    return rows.map((_, y) => [...m.slice(y * w, (y + 1) * w)].join(""));
  };

  it("leaves small groups in open ground as lone trees", () => {
    expect(LONE_TREES).toBe(3);
    expect(masses(["......", ".T.TT.", "......"])).toEqual([
      "000000",
      "000000",
      "000000",
    ]);
  });

  it("takes bigger groups, corners touching, and any group on the map's edge", () => {
    expect(masses(["T.......", "...T.T..", "....T.T.", "........"])).toEqual([
      "10000000",
      "00010100",
      "00001010",
      "00000000",
    ]);
  });
});
