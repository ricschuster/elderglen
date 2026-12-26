import fs from "node:fs";
import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import green from "../src/content/maps/green.json";
import hedge from "../src/content/maps/hedge.json";
import hedgeEven from "../src/content/maps/hedge-even.json";
import {
  HEDGE_MARGIN,
  HEDGE_RIM,
  HEDGE_TREE,
  hedgeRows,
  hedgeWood,
  isHedgeMap,
} from "../src/core/hedgemaze";
import { litScenery, sceneryAt, sceneryGlows } from "../src/core/scenerymark";
import { SCENERY_PIECES, isSceneryName } from "../src/core/scenery";
import type { TiledMapJson } from "../src/core/map";

const files = { hedge, "hedge-even": hedgeEven, green } as unknown as Record<
  string,
  TiledMapJson
>;
const wallOf = (id: string) => {
  const { width, layers } = files[id]!;
  const { data } = layers.find((l) => l.name === "objects")!;
  return (x: number, y: number) => data![y * width + x] === 6;
};
const rand = (x: number, y: number, salt = 0) => {
  const n = Math.sin(x * 12.9898 + y * 78.233 + salt * 37.719) * 43758.5453;
  return n - Math.floor(n);
};
const sheet = new Set(
  (
    JSON.parse(fs.readFileSync("art/scenery/hedge-maze-fall.json", "utf8")) as {
      names: string[];
    }
  ).names,
);

describe("the Hollow Eve hedge as drawn (note 147 M7)", () => {
  for (const id of ["hedge", "hedge-even"]) {
    const { width, height } = files[id]!;
    const wall = wallOf(id);
    const rows = hedgeRows(width, height, wall);

    it(`${id}: has a picture for every hedge cell and the rim, and none on a path`, () => {
      expect(isHedgeMap(id)).toBe(true);
      expect(rows.map((r) => r.y)).toEqual(
        Array.from({ length: height + 2 }, (_, i) => i - HEDGE_RIM.top),
      );
      for (const { y, cells } of rows) {
        const at = new Set(cells.map((c) => c.x));
        for (let x = -HEDGE_RIM.left; x < width + HEDGE_RIM.right; x++) {
          const inside = x >= 0 && y >= 0 && x < width && y < height;
          expect(at.has(x), `${x},${y}`).toBe(!inside || wall(x, y));
        }
        for (const c of cells) expect(sheet, c.key).toContain(c.key);
      }
    });

    it(`${id}: keeps the trees round it off every open cell`, () => {
      const trees = hedgeWood(width, height, rand);
      expect(trees.length).toBeGreaterThan(20);
      for (const t of trees) {
        const above = t.y < -HEDGE_RIM.top;
        const beside =
          t.x + 0.5 + HEDGE_TREE.side <= 0.5 ||
          t.x + 0.5 - HEDGE_TREE.side >= width - 0.5;
        const below = t.y + 1 - HEDGE_TREE.up >= height - 1;
        expect(above || beside || below, `${t.x},${t.y}`).toBe(true);
        expect(t.y).toBeLessThan(height + HEDGE_MARGIN.bottom);
      }
    });

    it(`${id}: leaves no placeholder tile, and hangs its pieces on the hedge's front`, () => {
      const map = maps.get(id);
      const objects = files[id]!.layers.find((l) => l.name === "objects")!;
      expect([...new Set(objects.data)].sort()).toEqual([0, 6]);
      expect(map.problems()).toEqual([]);
      const hung = map.scenery.filter((m) => m.art.startsWith("hedge-"));
      expect(hung.length).toBeGreaterThan(20);
      for (const m of hung) {
        expect(wall(m.x, m.y), `${m.art} ${m.x},${m.y}`).toBe(true);
        const ball = m.art === "hedge-ball";
        expect(wall(m.x, m.y + (ball ? -1 : 1)), `${m.art} ${m.x},${m.y}`).toBe(
          ball,
        );
      }
    });
  }
});

describe("the festival maps' pieces (note 147 M7)", () => {
  for (const id of ["green", "hedge", "hedge-even"])
    it(`${id}: gives every service but the chest a picture`, () => {
      const map = maps.get(id);
      for (const s of map.services)
        if (s.kind !== "hedge-chest")
          expect(sceneryAt(map.scenery, s.x, s.y), s.id).toBe(true);
      expect(map.problems()).toEqual([]);
    });

  it("lights every piece that has a lit picture", () => {
    for (const id of ["green", "hedge", "hedge-even"])
      for (const m of maps.get(id).scenery) {
        if (!isSceneryName(m.art)) throw new Error(m.art);
        if (!litScenery(m.art) && !m.art.endsWith("-lit")) continue;
        expect(sceneryGlows([m]), m.art).toHaveLength(1);
        expect(SCENERY_PIECES[m.art].seasons ?? ["fall"]).toContain("fall");
      }
  });

  it("moves the marrow neighbour out from behind the cider stall", () => {
    const at = maps.get("green").services.find((s) => s.id === "sight-0");
    expect(at).toMatchObject({ x: 7, y: 9 });
  });
});
