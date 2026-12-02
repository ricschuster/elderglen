import { describe, expect, it } from "vitest";
import { farmBoundaries } from "../src/core/boundaries";
import { houseOf } from "../src/core/cottage";
import type { TiledMapJson } from "../src/core/map";
import farm from "../src/content/maps/farm.json";

// The same stable hash the map art gives passes as `env.rand`.
const rand = (x: number, y: number, salt = 0): number => {
  let h = (x * 374761393 + y * 668265263 + salt * 2147483647) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 0x100000000;
};

const layer = (name: string) => farm.layers.find((l) => l.name === name)!.data!;
const objects = layer("objects");
const collision = layer("collision");
const at = (data: number[], x: number, y: number) =>
  x < 0 || y < 0 || x >= farm.width || y >= farm.height
    ? 0
    : data[y * farm.width + x]!;
const id = (x: number, y: number) => at(objects, x, y);
const blocked = (x: number, y: number) => at(collision, x, y) !== 0;
const isBand = (x: number, y: number) => id(x, y) === 7 || id(x, y) === 9;
const isWood = (x: number, y: number) => id(x, y) === 6;
const house = houseOf(farm as unknown as TiledMapJson);
const b = farmBoundaries(farm.width, farm.height, house, isBand, isWood, rand);
const kind = (k: string) => b.pieces.filter((p) => p.art.startsWith(k));

describe("farm boundaries (note 119 step 11.3)", () => {
  it("puts the yard round the house, from the cliff to the row under the door", () => {
    expect(house?.door).toEqual({ x: 62, y: 11 });
    expect(b.yard).toEqual({
      west: 56,
      east: 69,
      north: 4,
      south: 12,
      gate: [61, 63],
    });
  });

  it("runs the south wall from corner to corner, open at the gate", () => {
    const south = kind("wall-")
      .filter((p) => !p.art.startsWith("wall-side"))
      .map((p) => [p.cx - 0.5, p.art] as const);
    const xs = south.map(([x]) => x);
    for (let x = 56; x <= 69; x++)
      expect(xs.includes(x)).toBe(x < 61 || x > 63);
    const art = new Map(south);
    expect(art.get(56)).toBe("wall-end-l");
    expect(art.get(60)).toBe("wall-end-r");
    expect(art.get(64)).toBe("wall-end-l");
    expect(art.get(69)).toBe("wall-end-r");
    for (const p of kind("wall-")) expect(p.sorted).toBe(true);
  });

  it("runs both side walls from the cliff's foot down to the south row", () => {
    const sides = kind("wall-side");
    expect(sides).toHaveLength(2 * 8);
    for (const p of sides) {
      expect([56.5, 69.5]).toContain(p.cx);
      expect(p.row).toBeGreaterThanOrEqual(4);
      expect(p.row).toBeLessThan(12);
    }
  });

  it("stands the fence on the cliff's foot row, which already blocks", () => {
    const posts = kind("post");
    expect(posts.map((p) => p.cx - 0.5)).toEqual(
      Array.from({ length: 12 }, (_, i) => 57 + i),
    );
    expect(kind("rail").map((p) => p.cx)).toEqual(
      Array.from({ length: 13 }, (_, i) => 57 + i),
    );
    for (const p of [...posts, ...kind("rail")]) {
      expect(p.row).toBe(3);
      expect(p.sorted).toBe(false);
      expect(blocked(Math.floor(p.cx - 0.5), p.row)).toBe(true);
    }
  });

  it("lines the south exit with hedgerows on wood tiles that already block", () => {
    const hedges = kind("hedge");
    expect(hedges.map((p) => p.cx - 0.5).sort((a, c) => a - c)).toEqual([
      40, 41, 42, 43, 49, 50, 51, 52,
    ]);
    for (const p of hedges) {
      expect(p.row).toBe(63);
      const x = p.cx - 0.5;
      expect(isWood(x, p.row) && blocked(x, p.row)).toBe(true);
    }
    const art = new Map(hedges.map((p) => [p.cx - 0.5, p.art]));
    expect(art.get(40)).toBe("hedge-end-l");
    expect(art.get(43)).toBe("hedge-end-r");
    expect(art.get(49)).toBe("hedge-end-l");
    expect(art.get(52)).toBe("hedge-end-r");
  });

  it("draws no yard without a house or a cliff, and nothing on an empty map", () => {
    expect(
      farmBoundaries(10, 10, undefined, isBand, isWood, rand).yard,
    ).toBeUndefined();
    const none = farmBoundaries(
      10,
      10,
      { door: { x: 5, y: 6 }, cells: new Set(["4,5", "5,5", "6,5"]) },
      () => false,
      () => false,
      rand,
    );
    expect(none.yard).toBeUndefined();
    expect(none.pieces).toEqual([]);
  });
});
