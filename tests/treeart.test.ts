import { describe, expect, it } from "vitest";
import {
  behindCanopy,
  COVER_END,
  COVER_START,
  coverShare,
  canopyRect,
  canopyTiles,
  FADE_TONE,
  fadedTone,
  felledStumpKey,
  grownTreeKey,
  treeArtOf,
  treePartKeys,
  youngLookOf,
  youngTreeKey,
  standingTreeKey,
} from "../src/core/treeart";
import youngSheet from "../art/trees/young-spring.json";
import treesSheet from "../art/trees/trees-spring.json";
import partsSheet from "../art/trees/trees-parts-spring.json";
import objectsSheet from "../art/objects/objects-spring.json";
import { MATURE_STAGE, SEED_STAGE, YOUNG_STAGE } from "../src/core/trees";
import type { TreeKind } from "../src/core/map";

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

describe("young trees and stumps by kind (note 119 step 12.9)", () => {
  const kinds: (TreeKind | undefined)[] = [
    "oak",
    "maple",
    "pine",
    "mahogany",
    undefined,
  ];
  it("maps the rules' stages 1 to 4 onto seed, sprout, sapling and bush", () => {
    expect(youngLookOf(SEED_STAGE)).toBe("seed");
    expect(youngLookOf(2)).toBe("sprout");
    expect(youngLookOf(3)).toBe("sapling");
    expect(youngLookOf(YOUNG_STAGE)).toBe("bush");
    expect(youngLookOf(MATURE_STAGE)).toBeUndefined();
    expect(youngLookOf(0)).toBeUndefined();
  });
  it("names a young tree by its drawn tree, and none when grown", () => {
    expect(youngTreeKey("maple", 2, "spring")).toBe("tree-birch-sprout-spring");
    expect(youngTreeKey(undefined, 1, "spring")).toBe("tree-oak-seed-spring");
    expect(youngTreeKey("pine", MATURE_STAGE, "spring")).toBeUndefined();
  });
  it("gives the oak the first drawn stump and the others their own", () => {
    expect(felledStumpKey("oak", "spring")).toBe("stump-felled-spring");
    expect(felledStumpKey(undefined, "spring")).toBe("stump-felled-spring");
    expect(felledStumpKey("mahogany", "spring")).toBe(
      "stump-felled-yew-spring",
    );
  });
  it("finds every spring key in the sheets", () => {
    for (const kind of kinds) {
      for (let stage = SEED_STAGE; stage < MATURE_STAGE; stage++)
        expect(youngSheet.names).toContain(youngTreeKey(kind, stage, "spring"));
      expect(objectsSheet.names).toContain(felledStumpKey(kind, "spring"));
    }
  });
});

describe("trees as two pictures (note 119 step 12.19)", () => {
  it("names a trunk and a crown for a grown key", () => {
    expect(treePartKeys("tree-oak-grown-spring")).toEqual({
      trunk: "tree-oak-grown-spring-trunk",
      crown: "tree-oak-grown-spring-crown",
    });
  });
  it("gives every grown tree both parts, in its cell and on its anchor", () => {
    expect(partsSheet.cell).toEqual(treesSheet.cell);
    for (const key of treesSheet.names) {
      const { trunk, crown } = treePartKeys(key);
      const anchors = partsSheet.anchors as Record<string, number[]>;
      const own = (treesSheet.anchors as Record<string, number[]>)[key];
      expect(anchors[trunk]).toEqual(own);
      expect(anchors[crown]).toEqual(own);
    }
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

describe("a building fades only where it is drawn (note 146 G11)", () => {
  // A 40 by 40 gable: opaque inside the triangle, clear in the two top corners.
  const gable = (x: number, y: number) =>
    x >= 0 && y >= 0 && x < 40 && y < 40 && Math.abs(x - 20) <= y / 2;

  it("counts opaque pixels over the body, not the rectangle", () => {
    expect(coverShare(gable, 0, 0, 20, 34)).toBeGreaterThan(COVER_START);
    expect(coverShare(gable, 0, 0, 3, 28)).toBeLessThan(COVER_END);
    expect(coverShare(gable, 100, 0, 20, 34)).toBe(0);
  });

  it("is 1 behind a solid wall and 0 above it", () => {
    const wall = (x: number, y: number) => x >= 0 && y >= 0 && x < 60 && y < 60;
    expect(coverShare(wall, 0, 0, 30, 50)).toBe(1);
    expect(coverShare(wall, 0, 0, 30, 0)).toBe(0);
  });
});

describe("a tree as it stands (note 147 R4)", () => {
  it("shows its stump, its young look or the grown tree of its season", () => {
    const t = { stage: MATURE_STAGE, stump: false, kind: "pine" as const };
    expect(standingTreeKey(t, "fall")).toBe("tree-pine-grown-fall");
    expect(standingTreeKey({ ...t, stage: SEED_STAGE }, "fall")).toBe(
      "tree-pine-seed-fall",
    );
    expect(standingTreeKey({ ...t, stump: true }, "winter")).toBe(
      "stump-felled-pine-winter",
    );
    const large = { stage: MATURE_STAGE, stump: true, large: true };
    expect(standingTreeKey(large, "summer")).toBe("stump-large-summer");
    expect(standingTreeKey({ ...large, regrow: 3 }, "summer")).toBeUndefined();
  });
});
