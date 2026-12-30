import { describe, expect, it } from "vitest";
import {
  directionOf,
  newTrail,
  PRINT_FULL_MS,
  PRINT_GONE_MS,
  PRINT_JUMP_PX,
  PRINT_STRIDE_PX,
  printGround,
  PrintPool,
  printStrength,
  walkTrail,
  type Trail,
} from "../src/core/footprints";
import { FarmMap, type TiledMapJson } from "../src/core/map";
import type { SurfaceQuery } from "../src/core/surface";
import farm from "../src/content/maps/farm.json";
import hearthwell from "../src/content/maps/hearthwell.json";
import house from "../src/content/maps/house.json";

/** Walk a straight line in steps of 1 px of (dx, dy), and give the trail at each print. */
function walk(t: Trail, dx: number, dy: number, steps: number) {
  const prints: Trail[] = [];
  for (let i = 0; i < steps; i++)
    if (walkTrail(t, t.x + dx, t.y + dy, "person")) prints.push({ ...t });
  return prints;
}

describe("a walker's trail", () => {
  it("prints once a stride, left and right of the line", () => {
    const stride = PRINT_STRIDE_PX.person;
    const prints = walk(newTrail(0, 100), 1, 0, stride * 4);
    expect(prints.map((p) => p.x)).toEqual([1, 2, 3, 4].map((n) => n * stride));
    expect(prints.map((p) => Math.sign(p.printY - 100))).toEqual([
      -1, 1, -1, 1,
    ]);
    expect(prints.every((p) => p.dir === 0)).toBe(true);
  });

  it("turns the print the way walked, slanted too", () => {
    expect(walk(newTrail(0, 0), 0, -1, 12)[0]!.dir).toBe(6);
    expect(walk(newTrail(0, 0), 0.7, 0.7, 12)[0]!.dir).toBe(1);
    expect(walk(newTrail(0, 0), -0.7, 0.7, 12)[0]!.dir).toBe(3);
    expect(directionOf(-1, 0)).toBe(4);
    expect(directionOf(1, -1)).toBe(7);
  });

  it("leaves nothing for a walker who stands", () => {
    expect(walk(newTrail(5, 5), 0, 0, 100)).toEqual([]);
  });

  it("starts anew after a jump and prints nothing for it", () => {
    const t = newTrail(0, 0);
    walk(t, 1, 0, PRINT_STRIDE_PX.person - 1);
    expect(walkTrail(t, t.x + PRINT_JUMP_PX + 1, 0, "person")).toBe(false);
    expect(t.walked).toBe(0);
    expect(walk(t, 1, 0, PRINT_STRIDE_PX.person - 1)).toEqual([]);
    expect(walk(t, 1, 0, 1)).toHaveLength(1);
  });
});

describe("fading and the pool", () => {
  it("is full, then fades evenly and never rises", () => {
    expect(printStrength(0)).toBe(1);
    expect(printStrength(PRINT_FULL_MS)).toBe(1);
    expect(printStrength((PRINT_FULL_MS + PRINT_GONE_MS) / 2)).toBe(0.5);
    expect(printStrength(PRINT_GONE_MS)).toBe(0);
    let last = 1;
    for (let age = 0; age <= PRINT_GONE_MS + 1000; age += 250) {
      expect(printStrength(age)).toBeLessThanOrEqual(last);
      last = printStrength(age);
    }
  });

  it("gives up the oldest when full", () => {
    const pool = new PrintPool(3);
    expect([1, 2, 3, 4].map((now) => pool.take(now))).toEqual([0, 1, 2, 0]);
    expect([...pool.born]).toEqual([4, 2, 3]);
    pool.clear();
    expect([...pool.born]).toEqual([-1, -1, -1]);
  });
});

describe("the ground that takes prints", () => {
  const maps = Object.fromEntries(
    Object.entries({ farm, hearthwell, house }).map(([id, json]) => [
      id,
      FarmMap.fromTiled(json as TiledMapJson),
    ]),
  );
  const on = (
    mapId: string,
    id: number | [number, number],
    more: Partial<SurfaceQuery> = {},
  ) => {
    const map = maps[mapId]!;
    let [x, y] = typeof id === "number" ? [-1, -1] : id;
    for (let j = 0; j < map.height && x < 0; j++)
      for (let i = 0; i < map.width && x < 0; i++)
        if (map.groundAt(i, j) === id) [x, y] = [i, j];
    return printGround({ mapId, season: "winter", x, y, map, ...more });
  };

  it("is snow, and the trodden roads and square, in winter only", () => {
    expect(on("farm", 1)).toBe("snow");
    expect(on("farm", 3)).toBe("track");
    expect(on("hearthwell", 1)).toBe("snow");
    expect(on("hearthwell", 5)).toBe("track");
    expect(on("farm", 1, { season: "summer" })).toBeUndefined();
    expect(on("hearthwell", 5, { season: "fall" })).toBeUndefined();
  });

  it("is not water, a bridge, a pier, tilled soil or a floor", () => {
    expect(on("farm", 4)).toBeUndefined();
    expect(on("hearthwell", [59, 61])).toBeUndefined();
    expect(on("hearthwell", [63, 67], { marketPier: true })).toBeUndefined();
    expect(on("farm", 1, { tilled: true })).toBeUndefined();
    expect(on("house", [3, 3])).toBeUndefined();
  });
});
