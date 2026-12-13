import { describe, expect, it } from "vitest";
import {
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
    expect(base(ROOM, 3, 0)).toBeUndefined();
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
});
