import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import { canStand } from "../src/core/furniture";
import {
  BUILT_IN_WINDOW,
  houseWindowFace,
  houseWindows,
  shownHouseWindows,
} from "../src/core/house-windows";
import { newGame } from "../src/core/save";

describe("built-in house windows (note 135, 2026-12-17)", () => {
  it("one window at tier 0, three at tier 1, seven at tiers 2 and 3", () => {
    expect(houseWindows("house", 0).map((w) => w.name)).toEqual(["A"]);
    expect(houseWindows("house", 1).map((w) => w.name)).toEqual([
      "A",
      "K",
      "B",
    ]);
    expect(houseWindows("house", 2)).toHaveLength(7);
    expect(houseWindows("house", 3)).toEqual(houseWindows("house", 2));
    expect(houseWindows("farm", 2)).toEqual([]);
  });

  it("the hall window leaves the stair gap at tier 2", () => {
    expect(houseWindows("house", 1).find((w) => w.name === "A")?.x).toBe(34);
    expect(houseWindows("house", 2).find((w) => w.name === "A")?.x).toBe(30);
  });

  it("every window hangs on a back wall tile of its tier", () => {
    for (const tier of [0, 1, 2, 3]) {
      const map = maps.get("house", tier);
      for (const w of houseWindows("house", tier))
        expect(map.isBackWall(w.x, w.y), `${w.name} tier ${tier}`).toBe(true);
    }
  });

  it("the lintel strip covers the window's own three face rows only", () => {
    const ws = houseWindows("house", 2);
    expect(houseWindowFace(ws, 45, 25)).toBe(true);
    expect(houseWindowFace(ws, 45, 27)).toBe(true);
    expect(houseWindowFace(ws, 45, 24)).toBe(false);
    expect(houseWindowFace(ws, 34, 29)).toBe(false);
    // The hall window at tier 2 is centred off the grid: plain cells, its lintel drawn moved.
    expect(houseWindowFace(ws, 30, 29)).toBe(false);
  });

  it("only a window hangs on a built-in spot, and it hides the built-in picture", () => {
    const g = newGame();
    g.houseTier = 1;
    const room = maps.get("house", 1);
    expect(canStand(g, room, "house", 45, 27, "country-painting")).toBe(false);
    expect(canStand(g, room, "house", 45, 27, BUILT_IN_WINDOW)).toBe(true);
    const shown = () =>
      shownHouseWindows("house", 1, (x, y) =>
        g.furniture.wallAt("house", x, y),
      );
    expect(shown()).toHaveLength(3);
    g.furniture.add("house", 45, 27, BUILT_IN_WINDOW, 0);
    expect(shown().map((p) => p.x)).toEqual([34, 29]);
  });
});
