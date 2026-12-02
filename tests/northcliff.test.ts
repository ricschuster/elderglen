import { describe, expect, it } from "vitest";
import { northCliff } from "../src/core/northcliff";
import farm from "../src/content/maps/farm.json";

// The same stable hash the map art gives passes as `env.rand`.
const rand = (x: number, y: number, salt = 0): number => {
  let h = (x * 374761393 + y * 668265263 + salt * 2147483647) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 0x100000000;
};

const objects = farm.layers.find((l) => l.name === "objects")!.data!;
const id = (x: number, y: number) =>
  x < 0 || y < 0 || x >= farm.width || y >= farm.height
    ? 0
    : objects[y * farm.width + x];
const cliff = northCliff(
  farm.width,
  (x, y) => id(x, y) === 7 || id(x, y) === 9,
  (x, y) => id(x, y) === 9,
  (x, y) => id(x, y) === 6,
  rand,
);
const pieceAt = (x: number) =>
  cliff.pieces.find((p) => x >= p.x && x < p.x + p.span)?.piece;

describe("north cliff (note 119 step 11.2)", () => {
  it("finds the band: rows 0 to 3, open at the Forest gap", () => {
    for (let x = 0; x < farm.width; x++)
      expect(cliff.depth[x]).toBe(x >= 44 && x <= 48 ? 0 : 4);
  });

  it("covers every band column with one piece, and no gap column", () => {
    for (let x = 0; x < farm.width; x++) {
      const n = cliff.pieces.filter((p) => x >= p.x && x < p.x + p.span).length;
      expect(n).toBe(cliff.depth[x]! > 0 ? 1 : 0);
    }
  });

  it("opens the cave's mouth over its two door tiles", () => {
    const caves = cliff.pieces.filter((p) => p.piece === "cave");
    expect(caves).toEqual([{ piece: "cave", x: 38, span: 2, rows: 4 }]);
  });

  it("ends the face at the gap and puts the foot over the side woods", () => {
    expect(pieceAt(43)).toBe("end-r");
    expect(pieceAt(49)).toBe("end-l");
    for (const x of [0, 1, 78, 79]) expect(pieceAt(x)).toBe("foot");
    const variants = new Set(cliff.pieces.map((p) => p.piece));
    for (const v of ["a", "b", "c", "d"])
      expect(variants.has(v as never)).toBe(true);
  });

  it("stands the woods behind the face, two columns or more apart, clear of the gap", () => {
    expect(cliff.trees.length).toBeGreaterThan(20);
    for (const t of cliff.trees) {
      expect(t.x <= 41 || t.x >= 51).toBe(true);
      expect(t.rise).toBeGreaterThanOrEqual(22);
      expect(t.rise).toBeLessThan(30);
    }
    for (let i = 1; i < cliff.trees.length; i++)
      expect(cliff.trees[i]!.x - cliff.trees[i - 1]!.x).toBeGreaterThanOrEqual(
        2,
      );
  });

  it("is empty on a map with no band", () => {
    const none = northCliff(
      10,
      () => false,
      () => false,
      () => false,
      rand,
    );
    expect(none.pieces).toEqual([]);
    expect(none.trees).toEqual([]);
  });
});
