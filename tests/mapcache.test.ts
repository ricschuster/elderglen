import { beforeEach, describe, expect, it } from "vitest";
import {
  cellsKey,
  clearMapCaches,
  hashBytes,
  Memo,
} from "../src/core/mapcache";
import { deepPixels, grassZones } from "../src/core/grasstones";
import { pondShapes } from "../src/core/pondshape";
import { pathEdge } from "../src/core/pathedge";
import { groundShape } from "../src/core/groundshape";
import {
  meadowDecor,
  meadowDensity,
  meadowPatches,
  meadowTufts,
  meadowZones,
  softenSunlit,
  type MeadowMap,
} from "../src/core/meadows";

const W = 24;
const H = 20;
const SIZES = Array.from({ length: 11 }, () => ({ width: 7, height: 6 }));
const TUFTS = Array.from({ length: 4 }, () => ({ width: 5, height: 7 }));

/** A grass map with a pond and a path, as a function of a few cells that tests change. */
function mapOf(blocked: ReadonlySet<string> = new Set()): MeadowMap {
  const grass = (x: number, y: number) =>
    !blocked.has(`${x},${y}`) &&
    !(x > 8 && x < 13 && y > 6 && y < 11) &&
    x !== 20;
  return {
    width: W,
    height: H,
    grass,
    edge: (x, y) => x < 0 || y < 0 || x >= W || y >= H,
    water: (x, y) => x > 8 && x < 13 && y > 6 && y < 11,
    trees: [{ x: 3, y: 3 }],
  };
}

/** Everything the painter's slow steps make for a map. */
function steps(map: MeadowMap) {
  const zones = grassZones(W, H, map.grass, "t");
  const soft = softenSunlit(zones, W, H, map.grass, "t");
  const density = meadowDensity(map, meadowPatches(map, "t"), "t");
  return {
    zones,
    soft,
    density,
    meadow: meadowZones(soft, map, density, "t"),
    decor: meadowDecor(map, "t", SIZES, density),
    tufts: meadowTufts(map, "t", TUFTS, density),
    deep: deepPixels(
      new Uint8Array(W * 16 * H * 16).fill(1),
      W * 16,
      H * 16,
      3,
    ),
  };
}

describe("map cache (note 128, MC2)", () => {
  beforeEach(() => clearMapCaches());

  it("serves exactly what a fresh computation makes", () => {
    const cold = steps(mapOf());
    const warm = steps(mapOf());
    clearMapCaches();
    const fresh = steps(mapOf());
    expect(warm).toEqual(cold);
    expect(fresh).toEqual(cold);
    expect(cold.decor.length).toBeGreaterThan(0);
    expect(cold.tufts.length).toBeGreaterThan(0);
  });

  it("makes a new entry when a cell changes the picture", () => {
    const before = steps(mapOf());
    const after = steps(mapOf(new Set(["2,2", "3,2", "4,2", "5,2"])));
    expect(after.zones).not.toEqual(before.zones);
    // And the first map is still served unchanged from its own entry.
    expect(steps(mapOf())).toEqual(before);
  });

  it("is not changed by a caller that edits its result", () => {
    const first = steps(mapOf());
    const snapshot = steps(mapOf());
    first.zones.fill(9);
    first.decor.forEach((d) => (d.x = -1));
    expect(steps(mapOf())).toEqual(snapshot);
  });

  it("keeps the map id in the key", () => {
    const map = mapOf();
    const a = grassZones(W, H, map.grass, "a");
    const b = grassZones(W, H, map.grass, "b");
    expect(b).not.toEqual(a);
  });

  it("holds at most max entries and drops the oldest", () => {
    const memo = new Memo<number>(2);
    let made = 0;
    const get = (k: string) => memo.get(k, () => ++made);
    get("a");
    get("b");
    get("a");
    get("c");
    expect(memo.size).toBe(2);
    get("a");
    expect(made).toBe(3);
    get("b");
    expect(made).toBe(4);
  });

  it("keys differ for different cells and different bytes", () => {
    expect(cellsKey(2, 2, (x) => x === 0)).not.toBe(
      cellsKey(2, 2, (x) => x === 1),
    );
    expect(cellsKey(2, 2, (x) => x === 0, undefined)).toBe(
      cellsKey(2, 2, (x) => x === 0),
    );
    expect(hashBytes(new Uint8Array([1, 2, 3]))).not.toBe(
      hashBytes(new Uint8Array([1, 2, 4])),
    );
  });
});

describe("map cache of the edge shapes (note 128, MC3b)", () => {
  beforeEach(() => clearMapCaches());
  const water = (set: Set<string>) => (x: number, y: number) =>
    set.has(`${x},${y}`);
  const ponds = (set: Set<string>) => pondShapes(10, 8, 16, water(set));
  const POND = new Set(["2,2", "3,2", "2,3", "3,3", "7,5"]);

  it("serves the same ponds as a fresh computation, with a working owns", () => {
    const cold = ponds(POND);
    const warm = ponds(POND);
    clearMapCaches();
    const fresh = ponds(POND);
    const strip = (l: typeof cold) => l.map((p) => ({ ...p, owns: undefined }));
    expect(strip(warm)).toEqual(strip(cold));
    expect(strip(fresh)).toEqual(strip(cold));
    expect(warm.length).toBe(2);
    expect(warm[0]!.owns(2, 2)).toBe(true);
    expect(warm[0]!.owns(7, 5)).toBe(false);
  });

  it("makes a new entry for another pond and is not changed by an edit", () => {
    const a = ponds(POND);
    const b = ponds(new Set([...POND, "4,2"]));
    expect(b[0]!.inside).not.toEqual(a[0]!.inside);
    a[0]!.inside.fill(9);
    expect(ponds(POND)[0]!.inside.includes(9)).toBe(false);
  });

  it("remembers the path edge by pixels, tiles and map id", () => {
    const w = 8 * 16;
    const path = new Uint8Array(w * 6 * 16);
    const grass = new Uint8Array(path.length);
    for (let y = 0; y < 96; y++)
      for (let x = 0; x < w; x++) (x < 60 ? path : grass)[y * w + x] = 1;
    const none = () => false;
    const cold = pathEdge(8, 6, "m", path, grass, none);
    const warm = pathEdge(8, 6, "m", path, grass, none);
    expect(cold.wear.length).toBeGreaterThan(0);
    expect(warm).toEqual(cold);
    warm.wear.forEach((p) => (p.x = -1));
    warm.pebbles.forEach((p) => (p.x = -1));
    expect(pathEdge(8, 6, "m", path, grass, none)).toEqual(cold);
    expect(pathEdge(8, 6, "other", path, grass, none)).not.toEqual(cold);
    expect(pathEdge(8, 6, "m", path, grass, () => true).wear).toEqual([]);
  });

  it("remembers the ground outline by kinds and seed", () => {
    const kind = (x: number): 0 | 1 | 2 => (x < 4 ? 1 : 0);
    const cold = groundShape(8, 6, 16, kind, 7);
    const warm = groundShape(8, 6, 16, kind, 7);
    expect(warm).toEqual(cold);
    expect(cold.band.some((b) => b === 1)).toBe(true);
    warm.inside.fill(9);
    expect(groundShape(8, 6, 16, kind, 7)).toEqual(cold);
    expect(groundShape(8, 6, 16, kind, 8).inside).not.toEqual(cold.inside);
    expect(groundShape(8, 6, 16, (x) => (x < 3 ? 1 : 0), 7).inside).not.toEqual(
      cold.inside,
    );
  });
});
