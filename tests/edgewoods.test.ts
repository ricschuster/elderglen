import { describe, expect, it } from "vitest";
import { pickWoodTrees, woodKind } from "../src/core/edgewoods";
import farm from "../src/content/maps/farm.json";

// The same stable hash the map art gives passes as `env.rand`.
const rand = (x: number, y: number, salt = 0): number => {
  let h = (x * 374761393 + y * 668265263 + salt * 2147483647) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 0x100000000;
};

const objects = farm.layers.find((l) => l.name === "objects")!.data!;
const isWood = (x: number, y: number) => objects[y * farm.width + x] === 6;
const trees = pickWoodTrees(farm.width, farm.height, isWood, rand);

describe("edge woods (note 119 step 4)", () => {
  it("stands every tree on a wood cell, in draw order", () => {
    for (const t of trees) expect(isWood(t.x, t.y)).toBe(true);
    const order = trees.map((t) => t.y * 1000 + t.x);
    expect(order).toEqual([...order].sort((a, b) => a - b));
  });

  it("thins the farm's woods to a few cells a tree", () => {
    const cells = objects.filter((t) => t === 6).length;
    expect(cells).toBe(379);
    expect(trees.length).toBeGreaterThan(cells / 6);
    expect(trees.length).toBeLessThan(cells / 2.5);
  });

  it("keeps trees at least two cells apart", () => {
    for (const a of trees)
      for (const b of trees)
        if (a !== b)
          expect((a.x - b.x) ** 2 + (a.y - b.y) ** 2).toBeGreaterThanOrEqual(4);
  });

  it("lines the open side: no edge cell is far from a tree", () => {
    const open = (x: number, y: number) =>
      x >= 0 && y >= 0 && x < farm.width && y < farm.height && !isWood(x, y);
    for (let y = 0; y < farm.height; y++)
      for (let x = 0; x < farm.width; x++) {
        if (!isWood(x, y)) continue;
        if (!(
          open(x - 1, y) ||
          open(x + 1, y) ||
          open(x, y - 1) ||
          open(x, y + 1)
        ))
          continue;
        const near = trees.some(
          (t) => (t.x - x) ** 2 + (t.y - y) ** 2 < 2 * 2 + 1,
        );
        expect(near, `edge cell ${x},${y}`).toBe(true);
      }
  });

  it("is the same on every run and keeps jitter inside the cell", () => {
    expect(pickWoodTrees(farm.width, farm.height, isWood, rand)).toEqual(trees);
    for (const t of trees) {
      expect(Math.abs(t.dx)).toBeLessThanOrEqual(4);
      expect(t.dy).toBeLessThanOrEqual(0);
      expect(t.dy).toBeGreaterThanOrEqual(-4);
    }
  });

  it("mixes kinds, mostly oak and birch", () => {
    const count = new Map<string, number>();
    for (const t of trees) count.set(t.kind, (count.get(t.kind) ?? 0) + 1);
    const n = (k: string) => count.get(k) ?? 0;
    expect(n("oak") + n("birch")).toBeGreaterThan(n("pine") + n("yew"));
    expect(n("pine")).toBeGreaterThan(0);
    expect(n("yew")).toBeGreaterThan(0);
    expect(woodKind(3, 4, () => 0)).toBe("oak");
    expect(woodKind(3, 4, () => 0.99)).toBe("yew");
  });

  it("puts inner trees on a wide block about one per 2 by 3 cells", () => {
    // A solid 10 by 12 wood in a 14 by 16 meadow.
    const solid = (x: number, y: number) =>
      x >= 2 && x < 12 && y >= 2 && y < 14;
    const got = pickWoodTrees(14, 16, solid, rand);
    expect(got.length).toBeGreaterThan(120 / 8);
    expect(got.length).toBeLessThan(120 / 3);
    expect(pickWoodTrees(4, 4, () => false, rand)).toEqual([]);
  });
});
