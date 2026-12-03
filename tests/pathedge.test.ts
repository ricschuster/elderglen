import { describe, expect, it } from "vitest";
import { pathEdge, WEAR_REACH } from "../src/core/pathedge";

// A 16 by 8 tile map: a path along row 3 (g grass, p path, ~ water, e earth).
const ROWS = [
  "gggggggggggggggg",
  "gggggggggggggggg",
  "gggggggggggggggg",
  "pppppppppppppppp",
  "gggggggggggggggg",
  "gggggggggggg~~gg",
  "ggggeeeeggg~~~gg",
  "gggggggggggggggg",
];
const W = 16;
const H = 8;
const CELL = 16;
const mask = (chars: string) => {
  const m = new Uint8Array(W * CELL * H * CELL);
  for (let y = 0; y < H * CELL; y++)
    for (let x = 0; x < W * CELL; x++)
      m[y * W * CELL + x] = chars.includes(
        ROWS[Math.floor(y / CELL)]![Math.floor(x / CELL)]!,
      )
        ? 1
        : 0;
  return m;
};
const path = mask("p");
const grass = mask("g");
const water = (tx: number, ty: number) => {
  for (let dy = -1; dy <= 1; dy++)
    for (let dx = -1; dx <= 1; dx++)
      if (ROWS[ty + dy]?.[tx + dx] === "~") return true;
  return false;
};
const run = (id = "farm") => pathEdge(W, H, id, path, grass, water);
const rowOf = (y: number) => Math.floor(y / CELL);

describe("path edging (note 119 step 12.14)", () => {
  it("is the same for the same map and differs between maps", () => {
    expect(run()).toEqual(run());
    expect(run("town")).not.toEqual(run());
  });

  it("wears only grass within reach of the path, on both sides", () => {
    const { wear } = run();
    expect(wear.length).toBeGreaterThan(40);
    for (const p of wear) {
      expect(grass[p.y * W * CELL + p.x]).toBe(1);
      const d = p.y < 3 * CELL ? 3 * CELL - 1 - p.y : p.y - 4 * CELL;
      expect(d).toBeLessThan(WEAR_REACH);
    }
    expect(wear.some((p) => p.y < 3 * CELL)).toBe(true);
    expect(wear.some((p) => p.y >= 4 * CELL)).toBe(true);
  });

  it("is sparse: most of the band stays grass, and some tiles stay bare", () => {
    const { wear } = run();
    const band = 2 * W * CELL * WEAR_REACH;
    expect(wear.length).toBeLessThan(band * 0.5);
    const tiles = new Set(
      wear.map((p) => `${Math.floor(p.x / CELL)},${rowOf(p.y)}`),
    );
    expect(tiles.size).toBeLessThan(2 * W);
  });

  it("puts 1 to 3 px pebbles on or just beside the edge, never inside the path", () => {
    const { pebbles } = run();
    expect(pebbles.length).toBeGreaterThan(3);
    expect(pebbles.length).toBeLessThan(2 * W * 2);
    for (const b of pebbles) {
      expect(b.w).toBeGreaterThanOrEqual(1);
      expect(b.w).toBeLessThanOrEqual(3);
      expect(b.h).toBeGreaterThanOrEqual(1);
      expect(b.h).toBeLessThanOrEqual(2);
      for (const y of [b.y, b.y + b.h - 1]) {
        // Within 2 px of the path's edge rows (47 and 64): rows 45..48 and 63..66.
        const near =
          (y >= 3 * CELL - 3 && y <= 3 * CELL + 1) ||
          (y >= 4 * CELL - 2 && y <= 4 * CELL + 2);
        expect(near).toBe(true);
      }
    }
  });

  it("leaves water banks and field earth alone", () => {
    const { wear, pebbles } = run();
    const all = [...wear, ...pebbles];
    // Rows 5 and 6 of the map are well clear of the path; nothing lands there.
    expect(all.every((p) => p.y < 5 * CELL)).toBe(true);
    // And with water beside the path, its tiles and their neighbours are skipped.
    const wet = pathEdge(W, H, "farm", path, grass, (tx, ty) => ty === 4);
    expect(wet.wear.every((p) => p.y < 4 * CELL)).toBe(true);
    expect(wet.pebbles.every((p) => p.y < 4 * CELL)).toBe(true);
  });

  it("does nothing on a map without a path", () => {
    const none = pathEdge(
      W,
      H,
      "farm",
      new Uint8Array(path.length),
      grass,
      water,
    );
    expect(none).toEqual({ wear: [], pebbles: [] });
  });
});
