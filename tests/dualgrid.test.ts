import { describe, expect, it } from "vitest";
import {
  choosePiece,
  cornerMask,
  pickVariant,
  placeGround,
  placeGroundAt,
  plainPiece,
  stringSalt,
  stripNames,
  variantHash,
  type HasGround,
} from "../src/core/dualgrid";
import preview from "./fixtures/dualgrid-preview.json";

/** A ground from rows of letters: `#` has it, anything else not; off the map is nearest. */
function grid(rows: string[]): HasGround {
  const h = rows.length;
  const w = rows[0]!.length;
  return (x, y) => {
    const cx = Math.min(w - 1, Math.max(0, x));
    const cy = Math.min(h - 1, Math.max(0, y));
    return rows[cy]![cx] === "#";
  };
}

describe("dual grid picker (notes 115, 116, 119 step 6)", () => {
  it("reads the four corners of a spot as tl 8, tr 4, bl 2, br 1", () => {
    const has = grid(["#.", ".."]);
    expect(cornerMask(has, 1, 1)).toBe(8);
    expect(cornerMask(has, 0, 0)).toBe(15); // off the map copies cell (0, 0)
    expect(cornerMask(grid(["..", ".#"]), 1, 1)).toBe(1);
  });

  it("picks the plain pieces around a lone cell and none away from it", () => {
    const has = grid(["...", ".#.", "..."]);
    expect(choosePiece(has, 1, 1)?.names).toEqual(["corner-br"]);
    expect(choosePiece(has, 2, 1)?.names).toEqual(["corner-bl"]);
    expect(choosePiece(has, 1, 2)?.names).toEqual(["corner-tr"]);
    expect(choosePiece(has, 2, 2)?.names).toEqual(["corner-tl"]);
    expect(choosePiece(has, 0, 0)).toBeNull();
  });

  it("draws a full piece inside and straight edges along a block", () => {
    const has = grid(["....", ".##.", ".##.", "...."]);
    expect(choosePiece(has, 2, 2)?.names).toEqual(["full"]);
    expect(choosePiece(has, 2, 1)?.names).toEqual(["edge-bottom"]);
    expect(choosePiece(has, 1, 2)?.names).toEqual(["edge-right"]);
  });

  it("cuts a long 45 degree edge with diagonal pieces, a short one stays square", () => {
    const stairs = grid([
      "#.....",
      "##....",
      "###...",
      "####..",
      "#####.",
      "######",
    ]);
    // Spot (2, 2): cells (1,1) # tr (2,1) . bl (1,2) # br (2,2) #: inner corner, on a run.
    expect(choosePiece(stairs, 2, 2)?.names).toEqual(["diag-inner-tr"]);
    const step = grid(["#...", "##..", "....", "...."]);
    expect(choosePiece(step, 1, 1)?.names).toEqual(["inner-tr"]);
  });

  it("widens a one tile diagonal strip (rules diagonal.strip), grass only", () => {
    const names = ["diag-corner-br"];
    const strip = grid(["#....", ".#...", "..#..", "...#.", "....#"]);
    expect(stripNames(names, strip, 2, 2, "grass")).toEqual([
      "diag-corner-br-strip",
    ]);
    expect(stripNames(names, strip, 2, 2, "path")).toEqual(names);
  });

  it("hashes as px does and keeps neighbouring full variants apart", () => {
    expect(stringSalt("grass")).toBe(98615734);
    expect(variantHash(0, 0, 0)).toBe(0);
    expect(variantHash(3, 5, 7)).toBe(2928421879);
    const cells = new Set([
      "full",
      ...[2, 3, 4, 5, 6, 7, 8].map((v) => `full-v${v}`),
    ]);
    for (let y = 0; y < 8; y++)
      for (let x = 0; x < 8; x++) {
        const here = pickVariant(cells, "full", x, y, "grass");
        expect(here).not.toBe(pickVariant(cells, "full", x + 1, y, "grass"));
        expect(here).not.toBe(pickVariant(cells, "full", x, y + 1, "grass"));
      }
    expect(pickVariant(cells, "edge-top", 0, 0, "grass")).toBeNull();
  });

  it("places the same pieces as px dualgrid on the preview map", () => {
    const rows = preview.rows;
    const letters: Record<string, string[]> = {
      g: ["grass"],
      f: ["grass"],
      T: ["grass"],
      p: ["path"],
    };
    for (const [ground, want] of Object.entries(preview.grounds)) {
      const has: HasGround = (x, y) =>
        (letters[rows[y]![x]!] ?? []).includes(ground);
      const got = placeGround(
        rows[0]!.length,
        rows.length,
        has,
        ground,
        new Set(want.cells),
      ).map((p) => [p.name, p.x, p.y]);
      expect(got).toEqual(want.placed);
    }
  });

  it("keeps a bed's staircase edge on the tile grid when straight", () => {
    // A hoed bed whose lower left edge steps down one tile a row: by default the picker
    // smooths it into a 45 degree line, laying grass over half of each hoed step tile
    // (the owner's report, 2026-12-05). The soil layer asks for straight pieces.
    const rows = [
      "########",
      "########",
      ".#######",
      "..######",
      "...#####",
      "....####",
      ".....###",
      "......##",
    ];
    const has = grid(rows);
    const cells = new Set([
      "corner-tl",
      "corner-tr",
      "corner-bl",
      "corner-br",
      "edge-top",
      "edge-bottom",
      "edge-left",
      "edge-right",
      "inner-tl",
      "inner-tr",
      "inner-bl",
      "inner-br",
      "join-tlbr",
      "join-trbl",
      "full",
      "diag-corner-tl",
      "diag-corner-tr",
      "diag-corner-bl",
      "diag-corner-br",
      "diag-inner-tl",
      "diag-inner-tr",
      "diag-inner-bl",
      "diag-inner-br",
    ]);
    const spots = [];
    for (let y = 0; y <= 8; y++)
      for (let x = 0; x <= 8; x++) spots.push({ x, y });
    const smooth = placeGroundAt(8, 8, has, "tilled", cells, spots);
    expect(smooth.some((p) => p.name.startsWith("diag-"))).toBe(true);
    const straight = placeGroundAt(8, 8, has, "tilled", cells, spots, true);
    expect(straight.some((p) => p.name.startsWith("diag-"))).toBe(false);
    // Every spot takes the plain piece of its own four corners, so a hoed tile's four
    // spots all hold its corner and the grass beside the bed (the complement) never
    // reaches into it.
    for (const p of straight)
      expect(p.name).toBe(plainPiece(has, p.x, p.y)!.plain);
    const grass: HasGround = (x, y) => !has(x, y);
    for (const p of placeGroundAt(8, 8, grass, "grass", cells, spots, true))
      expect(p.name).toBe(plainPiece(grass, p.x, p.y)!.plain);
  });
});
