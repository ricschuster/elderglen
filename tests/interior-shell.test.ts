import { describe, expect, it } from "vitest";
import house from "../src/content/maps/house.json";
import { layersAtTier, type TiledMapJson } from "../src/core/map";
import {
  composeShell,
  flagBlock,
  gridFromRows,
  pickCell,
  wallpaperRect,
} from "../src/core/interior-shell";

// A room: a 3 row top wall, a door channel through the bottom wall at x 2.
const ROOM = gridFromRows([
  ".......",
  "WWWWWWW",
  "WWWWWWW",
  "WWWWWWW",
  "WFFFFFW",
  "WFFFFFW",
  "WWFWWWW",
  "WWFWWWW",
]);
const base = (g: ReturnType<typeof gridFromRows>, x: number, y: number) =>
  pickCell(g, x, y, { doors: new Set([7 * g.width + 2]) })?.base;

describe("interior shell picker (note 133 I1e)", () => {
  it("draws a straight top wall as the face strip rows, the cap line on the top row", () => {
    const top = pickCell(ROOM, 3, 1, { strip: () => "post" })!;
    expect(top.base).toBe("face-post-0");
    expect(top.overlays).toEqual(["cap-top"]);
    expect(top.rule).toBeUndefined();
    expect(pickCell(ROOM, 3, 2, { strip: () => "post" })).toMatchObject({
      base: "face-post-1",
      overlays: [],
    });
    expect(base(ROOM, 3, 3)).toMatch(/^face-plain-[01]-2$/);
    // the blank row above the wall is margin: void, not a hole (corner holes, 2026-12-17)
    expect(base(ROOM, 3, 0)).toBe("void");
    expect(base(gridFromRows(["...", "...", "..W"]), 0, 0)).toBeUndefined();
  });

  it("rounds the outer corners and caps the side and bottom walls", () => {
    expect(base(ROOM, 0, 1)).toBe("corner-out-tl");
    expect(base(ROOM, 6, 1)).toBe("corner-out-tr");
    expect(base(ROOM, 0, 4)).toBe("cap-left");
    expect(base(ROOM, 6, 5)).toBe("cap-right");
    expect(base(ROOM, 4, 6)).toBe("cap-bottom");
  });

  it("cuts the door notch, the passage and the doorway", () => {
    expect(base(ROOM, 1, 6)).toBe("notch-left");
    expect(base(ROOM, 3, 6)).toBe("notch-right");
    expect(base(ROOM, 2, 6)).toBe("passage");
    expect(base(ROOM, 2, 7)).toBe("doorway");
    expect(base(ROOM, 1, 7)).toBe("cap-left");
  });

  it("shows a 3 wide partition as two rims with the dark between", () => {
    const g = gridFromRows([
      "WWWWWWWWW",
      "WWWWWWWWW",
      "WWWWWWWWW",
      "WFFFFFFFW",
      "WFFWWWFFW",
      "WFFWWWFFW",
      "WWWWWWWWW",
    ]);
    expect([base(g, 3, 4), base(g, 4, 4), base(g, 5, 4)]).toEqual([
      "notch-right",
      "cap-bottom",
      "notch-left",
    ]);
    expect([base(g, 3, 5), base(g, 4, 5), base(g, 5, 5)]).toEqual([
      "cap-right",
      "void",
      "cap-left",
    ]);
  });

  it("picks a flag block per 3 by 3 group, stable by position", () => {
    expect(flagBlock(0, 0)).toBe("flag-a");
    expect(flagBlock(33, 37)).toBe("flag-c");
    expect(flagBlock(40, 30)).toBe("flag-b");
    expect(flagBlock(25, 28)).toBe("flag-d");
    expect(flagBlock(33, 36)).toBe(flagBlock(35, 38));
    expect(base(ROOM, 2, 4)).toBe(`${flagBlock(2, 4)}-5`);
    expect(base(ROOM, 4, 5)).toBe(`${flagBlock(4, 5)}-7`);
  });

  it("shades the floor next to a wall and papers the face only", () => {
    const corner = pickCell(ROOM, 1, 4)!.shade!;
    expect(corner[0]).toBe(1);
    expect(corner[8 * 16 + 8]).toBe(0);
    expect(wallpaperRect(ROOM, 3, 1)).toEqual([0, 7, 16, 16]);
    expect(wallpaperRect(ROOM, 3, 3)).toEqual([0, 0, 16, 16]);
    expect(wallpaperRect(ROOM, 0, 4)).toBeNull();
  });

  describe("the house stairs (note 133 I2a)", () => {
    const json = house as unknown as TiledMapJson;
    // Every condition on: the renovations, the spouse and the corner stairs.
    const holds = new Set<string>();
    for (const l of json.layers)
      for (const p of (l as { properties?: { name: string; value: unknown }[] })
        .properties ?? [])
        if (p.name === "when") holds.add(String(p.value));
    const tiles = (tier: number, h: ReadonlySet<string>) =>
      layersAtTier(json, tier, h).filter((l) => l.type === "tilelayer");
    const shell = composeShell(json, tiles(2, holds));
    const w = json.width;
    // x of the left column, first row, rows, the layer that holds the stair.
    const STAIRS = [
      ["A", 32, 25, 5, "ground-t2"],
      ["B", 38, 25, 5, "ground-t2"],
      ["C", 50, 25, 3, "ground-t2"],
      ["attic", 27, 12, 4, "ground-reno-attic-t2"],
      ["south", 47, 38, 4, "ground-reno-south-t2"],
      ["corner", 60, 25, 3, "ground-corner-stairs-t2"],
    ] as const;

    it("draws every cell of the six stairs as a stair piece, wall, treads, wall", () => {
      for (const [name, x0, y0, rows, layer] of STAIRS)
        for (let y = y0; y < y0 + rows; y++) {
          const got = [0, 1, 2].map((i) => shell.pick(x0 + i, y)?.base);
          expect({ name, y, got }).toEqual({
            name,
            y,
            got: ["stair-left", "stair-tread", "stair-right"],
          });
          const owner = shell.owner[y * w + x0];
          expect(tiles(2, holds)[owner!]!.name).toBe(layer);
        }
    });

    it("draws the cells beside a stair as floor or wall, not stair", () => {
      for (const [, x0, y0, rows] of STAIRS)
        for (let y = y0 - 1; y <= y0 + rows; y++)
          for (const x of [x0 - 1, x0 + 3])
            expect(shell.pick(x, y)?.base ?? "").not.toMatch(/^stair/);
      // the rows above and below a stair are floor, not stair
      expect(shell.pick(33, 24)?.base).toMatch(/^flag/);
      expect(shell.stairs.size).toBe(STAIRS.reduce((n, s) => n + 3 * s[3], 0));
    });

    it("knows a stair only while its layer is drawn", () => {
      const t1 = composeShell(json, tiles(1, new Set()));
      expect(t1.stairs.size).toBe(0);
      expect(t1.pick(33, 26)?.base ?? "").not.toMatch(/^stair/);
      const bare = composeShell(json, tiles(2, new Set()));
      expect(bare.pick(33, 26)?.base).toBe("stair-tread");
      expect(bare.pick(61, 26)?.base ?? "").not.toMatch(/^stair/);
      expect(bare.pick(28, 13)?.base ?? "").not.toMatch(/^stair/);
    });
  });
});
