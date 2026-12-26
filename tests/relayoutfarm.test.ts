import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import { tileBlockedNoHorse } from "../src/core/blocking";
import type { Placeable } from "../src/core/placement";
import { placementBlockers } from "../src/core/placement";
import { deserialize, serialize, type GameState } from "../src/core/save";
import { tileKey } from "../src/core/tilekey";
import { startGame } from "../src/core/toolbar";

/** Note 147 F1: a Woodland farm saved before its house took the cottage's ground. */
const ID = "farm-woodland";
const map = maps.get(ID);

/** The 20 tiles the cottage closed, beside the old house, and the five of the ancestors' shrine. */
const CLOSED = [
  ...[2, 3, 4, 5].flatMap((y) => [1, 2, 3, 10, 11].map((x) => ({ x, y }))),
  ...map.services
    .filter((s) => s.kind === "shrine")
    .map(({ x, y }) => ({ x, y })),
];
/** Two tiles of the old fields that the lane runs over now. */
const PAVED = [
  { x: 10, y: 20 },
  { x: 20, y: 18 },
];
const isClosed = (p: { x: number; y: number }) =>
  CLOSED.some((c) => c.x === p.x && c.y === p.y);

/** A Woodland farm with no wild things on it but the six large stumps, two at their old places. */
function oldFarm(): GameState {
  const g = startGame("woodland", () => 0.5);
  for (const t of [...g.trees.each()]) if (!t.large) g.trees.remove(t.x, t.y);
  g.rocks.load([]);
  g.weeds.clear();
  g.twigs.load([]);
  g.grass.clear();
  g.trees.load(
    g.trees.save().map((t) => {
      if (t.x === 2 && t.y === 16) return { ...t, x: 1, y: 1 };
      if (t.x === 25 && t.y === 6) return { ...t, x: 11, y: 3 };
      return t;
    }),
  );
  return g;
}

/** Save as the older game did, with no revision for the farm, and load it with this one. */
function reload(g: GameState, more: object = {}): GameState {
  const raw = JSON.parse(serialize(g));
  expect(raw.farmLayoutRev).toBe(map.layoutRev);
  delete raw.farmLayoutRev;
  return deserialize(JSON.stringify({ ...raw, ...more }))!;
}

/** Tiles walked to from the house door, with everything that stands in the way. */
function reach(g: GameState): Set<string> {
  const seen = new Set([tileKey(6, 6)]);
  const queue = [{ x: 6, y: 6 }];
  const world = {
    ...{ state: g, map, mapId: ID, rocks: g.rocks },
    festivalShut: () => false,
  };
  for (const { x, y } of queue)
    for (const [dx, dy] of [
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
    ] as const) {
      const t = { x: x + dx, y: y + dy };
      const k = tileKey(t.x, t.y);
      if (seen.has(k) || tileBlockedNoHorse(world, t.x, t.y)) continue;
      seen.add(k);
      queue.push(t);
    }
  return seen;
}

const beside = (r: Set<string>, p: { x: number; y: number }) =>
  r.has(tileKey(p.x, p.y)) ||
  r.has(tileKey(p.x + 1, p.y)) ||
  r.has(tileKey(p.x - 1, p.y)) ||
  r.has(tileKey(p.x, p.y + 1)) ||
  r.has(tileKey(p.x, p.y - 1));

describe("an old Woodland farm under the cottage", () => {
  it("names exactly the tiles the map closed", () => {
    for (const c of CLOSED) expect(map.isBlocked(c.x, c.y)).toBe(true);
    // The strip behind the roof stays open.
    for (let x = 1; x <= 11; x++) expect(map.isBlocked(x, 1)).toBe(false);
  });

  it("moves an owned thing off every closed tile, and loses none", () => {
    // Five rounds, so that each kind stands on different tiles; all 25 are full each time.
    for (let round = 0; round < 5; round++) {
      const g = oldFarm();
      for (const t of [...g.trees.each()])
        if ((t.x === 1 && t.y === 1) || (t.x === 11 && t.y === 3))
          g.trees.remove(t.x, t.y);
      CLOSED.forEach(({ x, y }, i) => {
        const n = (i + round * 4) % 10;
        if (n === 0) g.chests.add(ID, x, y, "chest")!.items.add("wood", 7);
        if (n === 1) g.machines.add({ x, y, id: "keg" });
        if (n === 2) g.sprinklers.add(x, y, "sprinkler");
        if (n === 3) g.fruitTrees.add(x, y, "apple", 12);
        if (n === 4) g.teaBushes.add(x, y, 5);
        if (n === 5) g.trees.add(x, y, 5);
        if (n === 6) {
          g.farm.till(x, y);
          g.farm.plant(x, y, "parsnip", "spring");
        }
        if (n === 7) g.ground.drop(x, y, "stone", 3);
        if (n === 8) g.placed.add("farm", { x, y, id: "torch" });
        if (n === 9) g.grass.add(x, y);
      });
      const count = (s: GameState) => ({
        chests: [...s.chests.each(ID)].map((c) => c.items.count("wood")),
        kegs: s.machines.count,
        sprinklers: s.sprinklers.count,
        fruit: [...s.fruitTrees.each()].map((t) => t.age),
        tea: [...s.teaBushes.each()].map((t) => t.age),
        trees: s.trees.count,
        crops: s.farm.cropCount,
        stone: s.ground.each().reduce((n, p) => n + p.count, 0),
        lights: [...s.placed.each("farm")].length,
        grass: s.grass.count,
      });
      const before = count(g);
      expect(before.chests.length + before.kegs).toBeGreaterThan(3);
      expect(before.crops).toBeGreaterThan(1);
      const back = reload(g);
      expect(count(back)).toEqual(before);
      const now = [
        ...back.chests.each(ID),
        ...back.machines.each(),
        ...back.sprinklers.each(),
        ...back.fruitTrees.each(),
        ...back.teaBushes.each(),
        ...back.trees.each(),
        ...back.farm.each(),
        ...back.ground.each(),
        ...back.placed.each("farm"),
        ...back.grass.each(),
      ];
      const r = reach(back);
      for (const p of now) {
        expect(isClosed(p), `${p.x},${p.y}`).toBe(false);
        expect(beside(r, p), `${p.x},${p.y}`).toBe(true);
      }
      for (const p of back.farm.each())
        expect(map.isTillable(p.x, p.y)).toBe(true);
      // A second load changes nothing.
      expect(count(deserialize(serialize(back))!)).toEqual(before);
    }
  });

  it("moves the two stumps with their state, off anything that stands there", () => {
    const g = oldFarm();
    g.trees.at(1, 1)!.regrow = 3;
    g.chests.add(ID, 25, 6, "chest");
    const back = reload(g);
    const large = [...back.trees.each()].filter((t) => t.large);
    expect(large).toHaveLength(6);
    expect(back.trees.at(2, 16)?.regrow).toBe(3);
    expect(back.trees.at(1, 1)).toBeUndefined();
    expect(back.trees.at(11, 3)).toBeUndefined();
    expect(back.chests.at(ID, 25, 6)).toBe("chest");
    for (const t of large)
      for (const [dx, dy] of [
        [0, 0],
        [1, 0],
        [0, 1],
        [1, 1],
      ] as const) {
        expect(map.isBlocked(t.x + dx, t.y + dy)).toBe(false);
        expect(back.chests.at(ID, t.x + dx, t.y + dy)).toBeUndefined();
      }
  });

  it("puts a stump on the soil rather than in the house when nothing else is free", () => {
    const g = oldFarm();
    // A chest in every block of two by two off the soil, with lanes between.
    for (let y = 0; y < map.height; y += 2)
      for (let x = 0; x < map.width; x += 2)
        if (
          !map.isBlocked(x, y) &&
          !map.isTillable(x, y) &&
          !g.trees.at(x, y) &&
          !map.entries.some((e) => e.x === x && e.y === y)
        )
          g.chests.add(ID, x, y, "chest");
    g.chests.add(ID, 25, 6, "chest");
    g.chests.add(ID, 2, 16, "chest");
    const chests = [...g.chests.each(ID)].length;
    const back = reload(g);
    const large = [...back.trees.each()].filter((t) => t.large);
    expect(large).toHaveLength(6);
    expect(large.some((t) => map.isTillable(t.x, t.y))).toBe(true);
    for (const t of large) expect(map.isBlocked(t.x, t.y)).toBe(false);
    expect([...back.chests.each(ID)]).toHaveLength(chests);
  });

  it("clears the step before the cave, which has moved", () => {
    const step = map.entry("from_cave")!;
    expect(map.exitAt(step.x, step.y - 1)?.id).toBe("cave");
    const g = oldFarm();
    g.chests.add(ID, step.x, step.y, "chest");
    const [c] = [...reload(g).chests.each(ID)];
    expect(c!.x === step.x && c!.y === step.y).toBe(false);
    const h = oldFarm();
    h.animals.coopBuilt = true;
    h.animals.sites.coop = { x: step.x - 2, y: step.y };
    const s = reload(h).animals.sites.coop!;
    expect(s).not.toEqual(h.animals.sites.coop);
    expect(placementBlockers(h, map, ID, "coop", s.x, s.y)).toEqual([]);
  });

  it("gives back the seed or the ripe crop when no soil is left", () => {
    const g = oldFarm();
    for (const t of map.tillableTiles()) {
      g.farm.till(t.x, t.y);
      g.farm.plant(t.x, t.y, "parsnip", "spring");
    }
    for (const [x, y] of [
      [10, 4],
      [11, 5],
    ] as const) {
      g.farm.till(x, y);
      g.farm.plant(x, y, "parsnip", "spring");
    }
    g.farm.plotAt(11, 5)!.crop!.daysGrown = 99;
    const back = reload(g);
    const got = back.ground.each().map((p) => p.id);
    expect(got.sort()).toEqual(["parsnip", "parsnip-seed"]);
    expect(back.farm.plotAt(10, 4)).toBeUndefined();
  });

  it("moves the crops, and only the crops, off soil that is a road now", () => {
    const g = oldFarm();
    for (const { x, y } of PAVED) {
      expect(map.isTillable(x, y)).toBe(false);
      expect(map.isBlocked(x, y)).toBe(false);
      g.farm.till(x, y);
      g.farm.plant(x, y, "parsnip", "spring");
      g.farm.plotAt(x, y)!.crop!.daysGrown = 3;
    }
    g.chests.add(ID, PAVED[0]!.x, PAVED[0]!.y, "chest");
    const back = reload(g);
    expect([...back.farm.each()].map((p) => p.plot.crop?.daysGrown)).toEqual([
      3, 3,
    ]);
    for (const p of back.farm.each())
      expect(map.isTillable(p.x, p.y)).toBe(true);
    expect(back.chests.at(ID, PAVED[0]!.x, PAVED[0]!.y)).toBe("chest");
  });

  it("moves a coop, a barn, a stable and a pond that reach under the house", () => {
    for (const b of ["coop", "barn", "stable"] as const) {
      const g = oldFarm();
      g.trees.remove(11, 3);
      if (b === "coop") g.animals.coopBuilt = true;
      if (b === "barn") g.animals.barnBuilt = true;
      if (b === "stable") g.animals.stableBuilt = true;
      g.animals.sites[b] = { x: 10, y: b === "barn" ? 4 : 5 };
      const back = reload(g);
      const s = back.animals.sites[b]!;
      expect(s).not.toEqual(g.animals.sites[b]);
      expect(
        placementBlockers(back, map, ID, b as Placeable, s.x, s.y),
      ).toEqual([]);
    }
    const g = oldFarm();
    g.trees.remove(11, 3);
    g.placed.add("farm", { x: 10, y: 5, id: "fish-pond", state: { count: 2 } });
    g.buildOwners = { "pond:10,5": "guest" };
    const [p] = [...reload(g).placed.each("farm")];
    expect(p!.x === 10 && p!.y === 5).toBe(false);
    for (let y = p!.y; y < p!.y + 5; y++)
      for (let x = p!.x; x < p!.x + 5; x++)
        expect(map.isTillable(x, y)).toBe(true);
  });

  it("puts the player and the horse back on open ground", () => {
    const g = oldFarm();
    g.animals.stableBuilt = true;
    g.animals.sites.stable = { x: 20, y: 14 };
    g.animals.horse.parked = { map: ID, x: 11, y: 5 };
    const back = reload(g, { at: { map: ID, x: 2, y: 4 } });
    const spots = [back.at!, back.animals.horse.parked!];
    for (const s of spots) expect(map.isBlocked(s.x, s.y)).toBe(false);
    expect(spots[0]).not.toEqual(spots[1]);
  });

  it("does not touch the Standard farm", () => {
    const g = startGame("standard", () => 0.5);
    const text = serialize(g);
    expect(JSON.parse(text).farmLayoutRev).toBeUndefined();
    expect(maps.get("farm").layoutRev).toBe(1);
    const back = JSON.parse(serialize(deserialize(text)!));
    for (const k of ["trees", "rocks", "weeds", "twigs", "grass", "placed"])
      expect(back[k]).toEqual(JSON.parse(text)[k]);
  });
});
