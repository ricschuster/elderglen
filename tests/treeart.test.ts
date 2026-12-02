import { describe, expect, it } from "vitest";
import {
  behindCanopy,
  canopyRect,
  canopyTiles,
  FADE_TONE,
  fadedTone,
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
  it("counts a body beside the area as covered when it overlaps", () => {
    expect(behindCanopy(r, 140, 150, 5)).toBe(true);
    expect(behindCanopy(r, 196, 150, 5)).toBe(true);
    expect(behindCanopy(r, 138, 150, 5)).toBe(false);
    expect(behindCanopy(r, 197, 150, 5)).toBe(false);
    expect(behindCanopy(r, 168, 176, 5)).toBe(false);
  });
  it("lists the tiles it touches", () => {
    const tiles = canopyTiles(r, 16);
    expect(tiles).toHaveLength(15);
    expect(tiles[0]).toEqual([9, 6]);
    expect(tiles[14]).toEqual([11, 10]);
  });
});

describe("faded canopy tone (note 119 step 10)", () => {
  it("lifts a dark outline toward light green", () => {
    const [r, g, b] = fadedTone(20, 40, 24);
    expect(g).toBeGreaterThan(r);
    expect(g).toBeGreaterThan(b);
    expect(r + g + b).toBeGreaterThan(20 + 40 + 24 + 150);
  });
  it("keeps the fade tone itself", () => {
    expect(fadedTone(...FADE_TONE)).toEqual([...FADE_TONE]);
  });
  it("keeps the order of light and dark", () => {
    expect(fadedTone(60, 90, 50)[1]).toBeLessThan(fadedTone(120, 160, 90)[1]);
  });
});
