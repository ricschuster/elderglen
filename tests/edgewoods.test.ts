import { describe, expect, it } from "vitest";
import {
  inMargin,
  marginCells,
  marginSource,
  marginWoodTrees,
  PATH_END_ROWS,
  pastPathEnd,
  pickWoodTrees,
  roadExits,
  WOOD_MARGIN,
  woodKind,
} from "../src/core/edgewoods";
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

describe("woods past the farm edge (note 119 step 11.8b)", () => {
  const solid = (x: number, y: number) => {
    const id = objects[y * farm.width + x];
    return id === 6 || id === 7;
  };
  const m = WOOD_MARGIN;
  const cells = marginCells(farm.width, farm.height, m, solid);
  const margin = marginWoodTrees(farm.width, farm.height, m, solid, rand);

  it("fills every margin cell once, none on the map", () => {
    const w = farm.width + m.left + m.right;
    const h = farm.height + m.top + m.bottom;
    expect(cells.length).toBe(w * h - farm.width * farm.height);
    const keys = new Set(cells.map((c) => `${c.x},${c.y}`));
    expect(keys.size).toBe(cells.length);
    for (const c of cells)
      expect(inMargin(c.x, c.y, farm.width, farm.height, m)).toBe(true);
  });

  it("continues the border: woods beside woods and cliff, open at the paths", () => {
    const open = cells.filter((c) => !c.wood);
    // The Forest gap over the top and the south exit below (both x 44 to 48), and the
    // road east to the Village Green (rows 12 to 16 on x 79).
    const ns = open.filter((c) => c.y < 0 || c.y >= farm.height);
    const east = open.filter((c) => c.x >= farm.width);
    expect(new Set(ns.map((c) => c.x))).toEqual(new Set([44, 45, 46, 47, 48]));
    expect(ns.length).toBe(5 * (m.top + m.bottom));
    expect(new Set(east.map((c) => c.y))).toEqual(
      new Set([12, 13, 14, 15, 16]),
    );
    expect(east.length).toBe(5 * m.right);
    expect(open.length).toBe(ns.length + east.length);
    for (const c of cells.filter((c) => c.x < 0)) expect(c.wood).toBe(true);
  });

  it("maps a margin cell to its nearest border cell", () => {
    expect(marginSource(-3, 20, 80, 65)).toEqual({ x: 0, y: 20 });
    expect(marginSource(85, 70, 80, 65)).toEqual({ x: 79, y: 64 });
    expect(marginSource(46, -2, 80, 65)).toEqual({ x: 46, y: 0 });
  });

  it("stands its trees on margin wood cells only, stable from run to run", () => {
    expect(margin.length).toBeGreaterThan(50);
    const wood = new Set(
      cells.filter((c) => c.wood).map((c) => `${c.x},${c.y}`),
    );
    for (const t of margin) expect(wood.has(`${t.x},${t.y}`)).toBe(true);
    expect(marginWoodTrees(farm.width, farm.height, m, solid, rand)).toEqual(
      margin,
    );
  });

  it("thins the margin as the woods, two cells or more apart", () => {
    for (const a of margin)
      for (const b of margin)
        if (a !== b)
          expect(Math.hypot(a.x - b.x, a.y - b.y)).toBeGreaterThanOrEqual(2);
  });

  it("ends the paths short of the drawn edge, the woods closing in (step 12.21)", () => {
    const ended = marginCells(farm.width, farm.height, m, solid, PATH_END_ROWS);
    const open = ended.filter((c) => !c.wood);
    // Each path loses its last two rows: 5 columns over the top and under the bottom,
    // 5 rows of the east road.
    const ns = open.filter((c) => c.y < 0 || c.y >= farm.height);
    const east = open.filter((c) => c.x >= farm.width);
    expect(ns.length).toBe(5 * (m.top + m.bottom - 2 * PATH_END_ROWS));
    expect(east.length).toBe(5 * (m.right - PATH_END_ROWS));
    expect(Math.min(...ns.map((c) => c.y))).toBe(-m.top + PATH_END_ROWS);
    expect(Math.max(...ns.map((c) => c.y))).toBe(
      farm.height + m.bottom - 1 - PATH_END_ROWS,
    );
    // No cell turns from wood to open, and the map's own cells are never past the end.
    for (const c of ended)
      if (!c.wood)
        expect(cells.find((o) => o.x === c.x && o.y === c.y)!.wood).toBe(false);
    expect(pastPathEnd(0, 0, farm.width, farm.height, m)).toBe(false);
    expect(pastPathEnd(-m.left, 5, farm.width, farm.height, m)).toBe(true);
    expect(pastPathEnd(-1, 5, farm.width, farm.height, m)).toBe(false);
  });

  it("keeps trees off nothing new on the map and stable with path ends", () => {
    const a = marginWoodTrees(farm.width, farm.height, m, solid, rand, 4, 2);
    const b = marginWoodTrees(farm.width, farm.height, m, solid, rand, 4, 2);
    expect(a).toEqual(b);
    for (const t of a)
      expect(inMargin(t.x, t.y, farm.width, farm.height, m)).toBe(true);
  });
});

describe("a wild map's woods (note 147 E1)", () => {
  const m = WOOD_MARGIN;

  it("runs water on through the margin to its end, with no tree in it", () => {
    // A border of woods with water leaving at the south.
    const solid = (x: number) => x < 4 || x > 7;
    const water = (x: number, y: number) => y === 9 && x >= 4 && x <= 7;
    const cells = marginCells(12, 10, m, solid, PATH_END_ROWS, water);
    const south = cells.filter((c) => c.y >= 10 && c.x >= 4 && c.x <= 7);
    expect(south).toHaveLength(4 * m.bottom);
    expect(south.some((c) => c.wood)).toBe(false);
    const stand = marginWoodTrees(
      12,
      10,
      m,
      solid,
      rand,
      4,
      PATH_END_ROWS,
      water,
    );
    expect(stand.some((t) => t.y >= 10 && t.x >= 4 && t.x <= 7)).toBe(false);
  });

  it("runs a road and its verges on, but no meadow and no wood", () => {
    const solid = (x: number, y: number) => y === 0 && (x < 3 || x > 7);
    const road = (x: number, y: number) => x === 5 && y === 0;
    const at = [...roadExits(12, 10, solid, road)].sort();
    expect(at).toEqual(["3,0", "4,0", "5,0", "6,0", "7,0"]);
    const runs = (x: number, y: number) => at.includes(`${x},${y}`);
    const cells = marginCells(12, 10, m, solid, PATH_END_ROWS, runs);
    const north = cells.filter((c) => c.y < 0 && c.x >= 3 && c.x <= 7);
    expect(north).toHaveLength(5 * m.top);
    expect(north.some((c) => c.wood)).toBe(false);
    expect(cells.some((c) => c.wood && c.y < 0 && c.x === 8)).toBe(true);
  });

  it("picks from a map's own mix of kinds", () => {
    const all = pickWoodTrees(20, 20, () => true, rand, 4, [["pine", 1]]);
    expect(all.length).toBeGreaterThan(20);
    expect(all.every((t) => t.kind === "pine")).toBe(true);
  });
});
