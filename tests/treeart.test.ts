import { describe, expect, it } from "vitest";
import {
  behindCanopy,
  canopyRect,
  canopyTiles,
  grownTreeKey,
  treeArtOf,
} from "../src/core/treeart";

describe("tree art by kind (note 119 step 3)", () => {
  it("maps each kind to its drawn tree", () => {
    expect(treeArtOf("oak")).toBe("oak");
    expect(treeArtOf("maple")).toBe("birch");
    expect(treeArtOf("pine")).toBe("pine");
    expect(treeArtOf("mahogany")).toBe("yew");
  });
  it("draws a tree with no kind as an oak", () => {
    expect(treeArtOf(undefined)).toBe("oak");
    expect(grownTreeKey(undefined, "spring")).toBe("tree-oak-grown-spring");
    expect(grownTreeKey("maple", "summer")).toBe("tree-birch-grown-summer");
  });
});

describe("canopy area", () => {
  // A 48 by 80 tree on tile (10, 10) of 16 px tiles: foot at (168, 176).
  const r = canopyRect(168, 176, 48, 80);
  it("spans the sprite above the trunk base row", () => {
    expect(r).toEqual({ left: 144, top: 96, right: 192, bottom: 176 });
  });
  it("counts feet inside and above the base as behind", () => {
    expect(behindCanopy(r, 168, 150)).toBe(true);
    expect(behindCanopy(r, 144, 96)).toBe(true);
  });
  it("counts feet on or below the base row, or to the side, as not behind", () => {
    expect(behindCanopy(r, 168, 176)).toBe(false);
    expect(behindCanopy(r, 168, 190)).toBe(false);
    expect(behindCanopy(r, 192, 150)).toBe(false);
    expect(behindCanopy(r, 168, 95)).toBe(false);
  });
  it("lists the tiles it touches", () => {
    const tiles = canopyTiles(r, 16);
    expect(tiles).toHaveLength(15);
    expect(tiles[0]).toEqual([9, 6]);
    expect(tiles[14]).toEqual([11, 10]);
  });
});
