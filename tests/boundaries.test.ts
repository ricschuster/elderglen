import { describe, expect, it } from "vitest";
import { HEDGE_GAPS, farmBoundaries, inHedgeGap } from "../src/core/boundaries";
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

describe("farm boundaries (note 119 step 11.3, the yard wall gone at 11.8a)", () => {
  it("places no yard wall: only the fence and the hedgerows", () => {
    expect(house?.door).toEqual({ x: 62, y: 11 });
    for (const p of b.pieces) expect(p.art).toMatch(/^(post-|rail|hedge-)/);
    // Nothing stands on the walkable yard rows between the cliff and the hedges.
    for (const p of b.pieces)
      expect(p.row === 3 || p.row === 63 || p.row >= 20).toBe(true);
  });

  it("stands the fence behind the house on the cliff's foot row, which already blocks", () => {
    expect(b.fence).toEqual({ west: 56, east: 69, row: 3 });
    const posts = kind("post");
    expect(posts.map((p) => p.cx - 0.5)).toEqual(
      Array.from({ length: 14 }, (_, i) => 56 + i),
    );
    // Rails only between posts: the fence ends in a post at each end.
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
    const hedges = kind("hedge").filter((p) => p.row === 63);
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

  it("opens 3 or 4 gaps of 4 to 6 rows on the west and east edges, off the exits and the cave", () => {
    expect(HEDGE_GAPS.length).toBeGreaterThanOrEqual(3);
    expect(HEDGE_GAPS.length).toBeLessThanOrEqual(4);
    for (const g of HEDGE_GAPS) {
      const n = g.y1 - g.y0 + 1;
      expect(n).toBeGreaterThanOrEqual(4);
      expect(n).toBeLessThanOrEqual(6);
      const xs = g.side === "west" ? [0, 1] : [farm.width - 2, farm.width - 1];
      for (let y = g.y0; y <= g.y1; y++)
        for (const x of xs) {
          // Edge woods that still block, and no exit marker beside them.
          expect(isWood(x, y) && blocked(x, y)).toBe(true);
        }
      // Clear of the Hearthwell exit (rows 12 to 16) and the cliff's rows.
      expect(g.y0).toBeGreaterThan(18);
    }
    expect(HEDGE_GAPS.some((g) => g.side === "west")).toBe(true);
    expect(HEDGE_GAPS.some((g) => g.side === "east")).toBe(true);
  });

  it("stands a hedgerow with an end piece at each end down every gap, on blocked wood", () => {
    const side = kind("hedge").filter((p) => p.row !== 63);
    for (const g of HEDGE_GAPS) {
      const col = g.side === "west" ? 1 : farm.width - 2;
      const run = side
        .filter((p) => p.cx - 0.5 === col && p.row >= g.y0 && p.row <= g.y1)
        .sort((a, c) => a.row - c.row);
      expect(run.map((p) => p.row)).toEqual(
        Array.from({ length: g.y1 - g.y0 + 1 }, (_, i) => g.y0 + i),
      );
      expect(run[0]!.art).toBe("hedge-end-l");
      expect(run.at(-1)!.art).toBe("hedge-end-r");
      for (const p of run) {
        expect(p.sorted).toBe(true);
        expect(blocked(col, p.row)).toBe(true);
      }
    }
    expect(side).toHaveLength(
      HEDGE_GAPS.reduce((n, g) => n + g.y1 - g.y0 + 1, 0),
    );
  });

  it("keeps trees off the gaps and the margin woods behind them, and nowhere else", () => {
    const g = HEDGE_GAPS[0]!;
    expect(inHedgeGap(0, g.y0, farm.width)).toBe(true);
    expect(inHedgeGap(-2, g.y1, farm.width)).toBe(true);
    expect(inHedgeGap(1, g.y1 + 1, farm.width)).toBe(false);
    expect(inHedgeGap(2, g.y0, farm.width)).toBe(false);
    expect(inHedgeGap(-3, g.y0, farm.width)).toBe(false);
    const e = HEDGE_GAPS.find((x) => x.side === "east")!;
    expect(inHedgeGap(farm.width - 1, e.y0, farm.width)).toBe(true);
    expect(inHedgeGap(farm.width + 1, e.y1, farm.width)).toBe(true);
    expect(inHedgeGap(farm.width - 3, e.y0, farm.width)).toBe(false);
  });

  it("draws no fence without a house or a cliff, and nothing on an empty map", () => {
    expect(
      farmBoundaries(10, 10, undefined, isBand, isWood, rand).fence,
    ).toBeUndefined();
    const none = farmBoundaries(
      10,
      10,
      { door: { x: 5, y: 6 }, cells: new Set(["4,5", "5,5", "6,5"]) },
      () => false,
      () => false,
      rand,
    );
    expect(none.fence).toBeUndefined();
    expect(none.pieces).toEqual([]);
  });
});
