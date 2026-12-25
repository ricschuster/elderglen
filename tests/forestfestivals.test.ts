import { describe, expect, it } from "vitest";
import iceMarks from "../art/ground/ground-ice-detail-winter.json";
import { maps } from "../src/content/maps";
import forest from "../src/content/maps/forest.json";
import { festivalLayout } from "../src/core/festivalroutes";
import { FESTIVALS } from "../src/core/festivals";
import {
  frozenCells,
  ICE_CLEAR,
  iceEdgeRow,
  iceStamps,
  isIceLayer,
} from "../src/core/lakeice";
import { layersAtTier, type FarmMap, type TiledMapJson } from "../src/core/map";
import { pondShapes } from "../src/core/pondshape";
import { litScenery, sceneryAt, sceneryGlows } from "../src/core/scenerymark";
import { shoreOf } from "../src/core/shore";

const json = forest as unknown as TiledMapJson;
const layoutOf = (id: string) =>
  festivalLayout(FESTIVALS.find((f) => f.id === id)!)!;

/** The tiles walked to from a tile, trees in the way. */
function walked(map: FarmMap, [sx, sy]: [number, number]): Set<string> {
  const trees = new Set(map.trees.map((t) => `${t.x},${t.y}`));
  const seen = new Set([`${sx},${sy}`]);
  const queue = [[sx, sy]];
  for (const [x, y] of queue)
    for (const [dx, dy] of [
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
    ]) {
      const [nx, ny] = [x! + dx!, y! + dy!];
      const key = `${nx},${ny}`;
      if (seen.has(key) || map.isBlocked(nx, ny) || trees.has(key)) continue;
      seen.add(key);
      queue.push([nx, ny]);
    }
  return seen;
}

describe("the Forest's festivals in their own pictures (note 147 W1)", () => {
  const plain = maps.get("forest")!;
  const from = plain.entry("from_farm")!;

  for (const id of ["seedswap-fair", "frostday"]) {
    const l = layoutOf(id);
    const day = maps.getWith("forest", new Set([l.hold!]));

    it(`${id}: draws its scenery that day only, on closed ground`, () => {
      expect(day.scenery.length).toBeGreaterThan(plain.scenery.length + 15);
      expect(day.problems()).toEqual([]);
      const festive = /^(seed|swap|bunting|fair|frost|snow|ice-|brazier|prize)/;
      expect(plain.scenery.filter((m) => festive.test(m.art))).toEqual([]);
      expect(json.layers.some((x) => x.name === `objects-${id}`)).toBe(false);
    });

    it(`${id}: leaves all the ground a visitor needs open and in reach`, () => {
      const reach = walked(day, [from.x, from.y]);
      const need = [
        ...l.starts,
        ...Object.values(l.spots),
        ...(l.hunt?.odd ?? []),
        ...(l.hunt?.even ?? []),
      ];
      expect(need.filter((t) => !reach.has(`${t[0]},${t[1]}`))).toEqual([]);
      // Every exit too, as on any other day.
      const usual = walked(plain, [from.x, from.y]);
      const near = (set: Set<string>, e: { x: number; y: number }) =>
        set.has(`${e.x},${e.y}`);
      for (const e of plain.exits)
        if (near(usual, e)) expect(near(reach, e), e.id).toBe(true);
    });

    it(`${id}: has its stall under the counter's service`, () => {
      const counter = day.services.find((s) => s.kind === "festival-counter")!;
      expect(sceneryAt(day.scenery, counter.x, counter.y)).toBe(true);
      expect(sceneryAt(plain.scenery, counter.x, counter.y)).toBe(false);
    });
  }

  it("leaves every side of a fishing hole free to stand on", () => {
    const l = layoutOf("frostday");
    const day = maps.getWith("forest", new Set([l.hold!]));
    for (const [x, y] of l.holes)
      for (const [dx, dy] of [
        [1, 0],
        [-1, 0],
        [0, 1],
        [0, -1],
      ])
        expect(day.isBlocked(x + dx!, y + dy!), `${x},${y}`).toBe(false);
    expect(
      day.scenery.filter((m) => m.art.startsWith("ice-hole")),
    ).toHaveLength(12);
  });

  it("lights the braziers and the lanterns", () => {
    expect(sceneryGlows([{ x: 1, y: 2, art: "brazier-lit" }])[0]?.radius).toBe(
      3,
    );
    expect(litScenery("snow-lantern")).toBe("snow-lantern-lit");
    expect(litScenery("brazier-lit")).toBeUndefined();
  });
});

describe("the frozen lake (note 147 W1)", () => {
  const w = json.width;
  const frost = layersAtTier(json, 0, new Set(["festival-frostday"]));
  const ground = json.layers.find((l) => l.name === "ground")!.data!;
  const isWater = (x: number, y: number) => ground[y * w + x] === 4;

  it("is ice on that day only", () => {
    expect(frozenCells(layersAtTier(json, 0), w)).toBeUndefined();
    const frozen = frozenCells(frost, w)!;
    expect(frost.filter(isIceLayer)).toHaveLength(1);
    // The whole lake, its holes too, and no land.
    let n = 0;
    for (let y = 0; y < json.height; y++)
      for (let x = 0; x < w; x++)
        if (frozen(x, y)) {
          n++;
          expect(isWater(x, y)).toBe(true);
        }
    expect(n).toBe(541);
    expect(frozen(42, 22)).toBe(true);
    expect(frozen(-1, 22)).toBe(false);
  });

  it("lays the edge strip from the land's snow to the open ice", () => {
    expect(iceEdgeRow(1)).toBe(8);
    expect(iceEdgeRow(-7)).toBe(0);
    expect(iceEdgeRow(-8)).toBeUndefined();
    expect(iceEdgeRow(32)).toBe(39);
    expect(iceEdgeRow(33)).toBeUndefined();
  });

  it("strews its marks whole, clear of the edge and the holes, the same each time", () => {
    const frozen = frozenCells(frost, w)!;
    const lake = pondShapes(w, json.height, 16, isWater).find((s) =>
      s.owns(48, 24),
    )!;
    const shore = shoreOf(lake, 16, { sea: frozen, river: () => false })!;
    const sizes: Record<string, number[]> = iceMarks.sizes;
    const size = (name: string) => {
      const [width, height] = sizes["ground-ice-detail-winter-" + name]!;
      return { width: width!, height: height! };
    };
    const holes = layoutOf("frostday").holes;
    const hole = (x: number, y: number) =>
      holes.some(([hx, hy]) => hx === x && hy === y);
    const marks = iceStamps(shore, 16, "forest:ice", size, hole);
    expect(marks.length).toBeGreaterThan(17);
    expect(marks.length).toBeLessThan(28);
    expect(iceStamps(shore, 16, "forest:ice", size, hole)).toEqual(marks);
    for (const m of marks) {
      const { width, height } = size(m.name);
      for (let y = m.y; y < m.y + height; y++)
        for (let x = m.x; x < m.x + width; x++) {
          const d = shore.dist[(y - shore.y0) * shore.w + x - shore.x0]!;
          if (d < ICE_CLEAR || hole(x >> 4, y >> 4))
            throw new Error(`${m.name} at ${x},${y}`);
        }
    }
  });
});
