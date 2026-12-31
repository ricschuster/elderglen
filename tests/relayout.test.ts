import { afterEach, describe, expect, it, vi } from "vitest";
import { maps } from "../src/content/maps";
import { enterArea, leaveArea } from "../src/core/areas";
import { plantTree } from "../src/core/actions";
import { FarmMap, type TiledMapJson, type TiledObject } from "../src/core/map";
import { relayoutSave, type MapOf } from "../src/core/relayout";
import { deserialize, newGame, serialize } from "../src/core/save";
import { tileKey } from "../src/core/tilekey";

const TS = 16;
const ID = "forest";

const obj = (
  cls: string,
  x: number,
  y: number,
  props: Record<string, unknown> = {},
  name = cls,
): TiledObject => ({
  name,
  class: cls,
  x: x * TS,
  y: y * TS,
  properties: Object.entries(props).map(([n, value]) => ({ name: n, value })),
});

/**
 * A map drawn in text: `#` wall, `~` water (blocked), `=` path, `T` tree,
 * `R` rock, `E` the entry, `.` open ground.
 */
function mapOfRows(rows: string[], rev = 2): FarmMap {
  const width = rows[0]!.length;
  const cells = rows.join("").split("");
  const layer = (name: string, data: number[]) => ({
    name,
    type: "tilelayer",
    data,
  });
  const objects = cells.flatMap((c, i) => {
    const x = i % width;
    const y = Math.floor(i / width);
    if (c === "T") return [obj("tree", x, y, { stage: 5 })];
    if (c === "R") return [obj("rock", x, y)];
    if (c === "E") return [obj("entry", x, y, {}, "door")];
    return [];
  });
  const json: TiledMapJson = {
    width,
    height: rows.length,
    tilewidth: TS,
    tileheight: TS,
    properties: [
      { name: "wild", value: true },
      { name: "layoutRev", value: rev },
    ],
    layers: [
      layer(
        "ground",
        cells.map((c) => (c === "~" ? 4 : 1)),
      ),
      layer(
        "collision",
        cells.map((c) => (c === "#" || c === "~" ? 1 : 0)),
      ),
      layer(
        "paths",
        cells.map((c) => (c === "=" ? 1 : 0)),
      ),
      { name: "markers", type: "objectgroup", objects },
    ],
  };
  return FarmMap.fromTiled(json);
}

/** A game whose forest holds only what a test puts there. */
function emptied() {
  const g = newGame();
  const w = g.areas[ID]!;
  for (const t of [...w.trees.each()]) w.trees.remove(t.x, t.y);
  for (const r of w.rocks.save()) w.rocks.remove(r.x, r.y);
  return g;
}

function only(map: FarmMap, id = ID): MapOf {
  const old = mapOfRows(["E"], 1);
  return (mapId) => (mapId === id ? map : old);
}

const NONE = {};
const at = (p: { x: number; y: number }) => tileKey(p.x, p.y);

afterEach(() => {
  vi.restoreAllMocks();
});

describe("layoutRev", () => {
  it("is 1 when the map has none, and does nothing at an equal revision", () => {
    expect(maps.get("farm").layoutRev).toBe(1);
    const g = emptied();
    const w = g.areas[ID]!;
    w.ground.drop(0, 0, "wood", 1);
    const trees = w.trees;
    const map = mapOfRows(["#E.."], 3);
    relayoutSave(g, { [ID]: 3 }, only(map));
    expect(w.trees).toBe(trees);
    expect(w.ground.at(0, 0)).toHaveLength(1);
    relayoutSave(g, { [ID]: 1 }, only(map));
    expect(w.ground.at(0, 0)).toHaveLength(0);
    expect(w.ground.at(1, 0)).toHaveLength(1);
  });
});

describe("natural things", () => {
  it("are rebuilt from the new map", () => {
    const g = emptied();
    const w = g.areas[ID]!;
    w.weeds.add(3, 0);
    w.twigs.add(4, 0);
    w.rocks.add(5, 0, "stone");
    w.trees.add(1, 1, 5);
    w.creatures = [];
    w.creaturesDay = 1;
    relayoutSave(g, NONE, only(mapOfRows(["E.....", "..T.R."])), {
      [ID]: [[1, 1]],
    });
    expect([...w.trees.each()].map(at)).toEqual(["2,1"]);
    expect(w.rocks.save().map(at)).toEqual(["4,1"]);
    expect(w.weeds.save()).toEqual([]);
    expect(w.twigs.save()).toEqual([]);
    expect(w.creatures).toBeUndefined();
    expect(w.forage.loaded).toBe(false);
  });

  it("keeps the Quarry's grown nodes only on open tiles", () => {
    const g = emptied();
    const w = g.areas.quarry!;
    for (const r of w.rocks.save()) w.rocks.remove(r.x, r.y);
    for (const t of [...w.trees.each()]) w.trees.remove(t.x, t.y);
    w.rocks.add(1, 0, "iron", 2);
    w.rocks.add(3, 0, "gold");
    relayoutSave(g, NONE, only(mapOfRows(["E..#.."]), "quarry"), {});
    expect(w.rocks.save()).toEqual([{ x: 1, y: 0, kind: "iron", hits: 2 }]);
  });
});

describe("owned things", () => {
  const rows = [
    "#########",
    "#E.....~#",
    "#..=...~#",
    "#......##",
    "#########",
  ];

  it("stay on valid tiles and move off walls, water and roads", () => {
    const g = emptied();
    const w = g.areas[ID]!;
    g.chests.add(ID, 2, 3, "chest")!.items.add("wood", 7);
    g.chests.add(ID, 7, 1, "chest")!.items.add("stone", 3);
    g.placed.add(ID, { x: 0, y: 0, id: "torch" });
    g.placed.add(ID, { x: 3, y: 2, id: "campfire", state: { lit: true } });
    w.ground.drop(8, 4, "wood", 2);
    w.ground.drop(8, 4, "stone", 1);
    w.ground.drop(3, 2, "sap", 1);
    w.trees.add(0, 4, 3);
    relayoutSave(g, NONE, only(mapOfRows(rows)), {});
    const map = mapOfRows(rows);
    const chests = [...g.chests.each(ID)];
    expect(chests).toHaveLength(2);
    expect(g.chests.get(ID, 2, 3)!.items.count("wood")).toBe(7);
    expect(chests.reduce((n, c) => n + c.items.count("stone"), 0)).toBe(3);
    const placed = [...g.placed.each(ID)];
    expect(placed.map((p) => p.id).sort()).toEqual(["campfire", "torch"]);
    expect(placed.find((p) => p.id === "campfire")!.state).toEqual({
      lit: true,
    });
    // Goods may stay on a path; a standing thing may not.
    expect(w.ground.at(3, 2).map((p) => p.id)).toEqual(["sap"]);
    expect(w.ground.each()).toHaveLength(3);
    const trees = [...w.trees.each()];
    expect(trees).toHaveLength(1);
    expect(trees[0]!.stage).toBe(3);
    const piles = new Set(w.ground.each().map(at));
    expect(piles.size).toBe(2);
    const stand = [...chests, ...placed, ...trees].map(at);
    expect(new Set([...stand, ...piles]).size).toBe(stand.length + piles.size);
    for (const p of [...chests, ...placed, ...trees])
      expect(map.canPlantTree(p.x, p.y)).toBe(true);
    for (const p of w.ground.each())
      expect(map.isBlocked(p.x, p.y)).toBe(false);
  });

  it("never moves anything behind a wall or to shut a way", () => {
    const g = emptied();
    const w = g.areas[ID]!;
    // The pocket right of the wall cannot be reached; the corridor must stay open.
    g.chests.add(ID, 6, 0, "chest");
    g.chests.add(ID, 2, 0, "chest");
    relayoutSave(g, NONE, only(mapOfRows(["E....#.", "#.####."])), {});
    expect([...g.chests.each(ID)].map(at).sort()).toEqual(["3,0", "4,0"]);
    expect(w.ground.each()).toHaveLength(0);
  });

  it("gives back the tapper and its good when the tree is gone", () => {
    const g = emptied();
    const w = g.areas[ID]!;
    g.day.clock.day = 40;
    for (const x of [2, 4]) {
      w.trees.add(x, 0, 5);
      w.trees.at(x, 0)!.tap = { since: 1 };
    }
    relayoutSave(g, NONE, only(mapOfRows(["E.T...", "......"])), {
      [ID]: [
        [2, 0],
        [4, 0],
      ],
    });
    expect(w.trees.at(2, 0)!.tap).toEqual({ since: 1 });
    expect(w.ground.each().map((p) => p.id)).toEqual(["tapper", "oak-resin"]);
    expect(w.ground.each().every((p) => p.x === 4)).toBe(true);
  });

  it("keeps a tree planted in an area, marked as planted", () => {
    const g = newGame();
    enterArea(g, ID);
    const map = maps.get(ID);
    const spot = map.forageSpots.find(
      (s) =>
        map.canPlantTree(s.x, s.y) &&
        !g.trees.at(s.x, s.y) &&
        !g.forage.itemAt(s.x, s.y),
    )!;
    for (const x of [g.weeds, g.twigs, g.rocks]) x.remove(spot.x, spot.y);
    g.inventory.add("acorn");
    expect(plantTree(g, map, spot.x, spot.y, "acorn").ok).toBe(true);
    expect(g.trees.at(spot.x, spot.y)!.planted).toBe(true);
    leaveArea(g);
    const back = deserialize(serialize(g))!;
    expect(back.areas[ID]!.trees.at(spot.x, spot.y)!.planted).toBe(true);
  });

  it("puts crab pots back on water of their kind", () => {
    const g = emptied();
    g.pots.add(ID, 2, 1, "fresh")!.bait = "worm-bait";
    g.pots.add(ID, 7, 2, "fresh");
    relayoutSave(g, NONE, only(mapOfRows(rows)), {});
    const pots = [...g.pots.each(ID)];
    expect(pots.map(at).sort()).toEqual(["7,1", "7,2"]);
    expect(pots.filter((p) => p.bait === "worm-bait")).toHaveLength(1);
  });

  it("moves the player and the horse off blocked and cut off tiles", () => {
    const g = emptied();
    g.at = { map: ID, x: 6, y: 0 };
    g.animals.horse.parked = { map: ID, x: 5, y: 0 };
    relayoutSave(g, NONE, only(mapOfRows(["E....#."])), {});
    expect(g.at).toEqual({ map: ID, x: 4, y: 0 });
    expect(g.animals.horse.parked).toEqual({ map: ID, x: 3, y: 0 });
  });

  it("leaves flags alone", () => {
    const g = emptied();
    g.flags = ["log-forest"];
    relayoutSave(g, NONE, only(mapOfRows(["E."])), {});
    expect(g.flags).toEqual(["log-forest"]);
  });
});

describe("a saved game on a reshaped real map", () => {
  it("loses nothing owned, and runs once", () => {
    const g = newGame();
    const w = g.areas[ID]!;
    const real = maps.get(ID);
    // Far corners and walls stand for tiles a reshape takes away.
    g.chests.add(ID, 0, 0, "chest")!.items.add("wood", 9);
    g.placed.add(ID, { x: 1, y: 0, id: "torch" });
    g.pots.add(ID, 2, 0, "fresh");
    w.ground.drop(3, 0, "diamond", 4);
    const authored = [...w.trees.each()].length;
    const text = serialize(g);
    const rev = real.layoutRev;
    expect(JSON.parse(text).areas[ID].layoutRev ?? 1).toBe(rev);

    const next = Object.create(real, {
      layoutRev: { value: rev + 1 },
    }) as FarmMap;
    const get = maps.get.bind(maps);
    vi.spyOn(maps, "get").mockImplementation((id, tier) =>
      id === ID ? next : get(id, tier),
    );
    vi.spyOn(maps, "getWith").mockImplementation((id) => maps.get(id));

    const back = deserialize(text)!;
    const area = back.areas[ID]!;
    expect([...back.chests.each(ID)][0]!.items.count("wood")).toBe(9);
    expect([...back.placed.each(ID)].map((p) => p.id)).toEqual(["torch"]);
    expect([...back.pots.each(ID)]).toHaveLength(1);
    expect(area.ground.each().map((p) => [p.id, p.count])).toEqual([
      ["diamond", 4],
    ]);
    expect([...area.trees.each()]).toHaveLength(authored);

    const again = serialize(back);
    expect(JSON.parse(again).areas[ID].layoutRev).toBe(rev + 1);
    const spot = { ...area.ground.each()[0]! };
    const twice = deserialize(again)!;
    expect(twice.areas[ID]!.ground.each()).toEqual([spot]);
    expect([...twice.chests.each(ID)].map(at)).toEqual(
      [...back.chests.each(ID)].map(at),
    );
  });

  it("leaves a player in the mine yard once the mines are open", () => {
    const g = newGame();
    g.day.clock.day = 8;
    g.at = { map: "mountain", x: 70, y: 13 };
    relayoutSave(g, { mountain: 1 });
    expect(g.at).toEqual({ map: "mountain", x: 70, y: 13 });
  });
});

describe("a save from before Hearthwell was dressed (note 147 W2)", () => {
  const town = maps.get("hearthwell");
  // A trunk now, open lawn before.
  const shut = town.scenery.find((m) => m.art === "tree-oak")!;

  it("puts the player and a parked horse back on open ground in reach", () => {
    const g = newGame();
    g.animals.stableBuilt = true;
    const back = deserialize(
      JSON.stringify({
        ...JSON.parse(serialize(g)),
        at: { map: "hearthwell", x: shut.x, y: shut.y },
      }),
    )!;
    back.animals.horse.parked = { map: "hearthwell", x: shut.x, y: shut.y };
    relayoutSave(back, {});
    const seen = town.reachable(town.entry("from_farm")!);
    for (const p of [back.at!, back.animals.horse.parked!]) {
      expect(town.isBlocked(p.x, p.y)).toBe(false);
      expect(seen.has(tileKey(p.x, p.y))).toBe(true);
      expect(Math.hypot(p.x - shut.x, p.y - shut.y)).toBeLessThan(6);
    }
  });

  it("leaves somebody who stands well where they are", () => {
    const g = newGame();
    const text = JSON.stringify({
      ...JSON.parse(serialize(g)),
      at: { map: "hearthwell", x: 75, y: 66 },
    });
    expect(deserialize(text)!.at).toMatchObject({ x: 75, y: 66 });
  });
});

describe("water a map has gained without a new revision", () => {
  it("lifts what the player owns ashore and leaves felled trees felled", () => {
    const g = emptied();
    const w = g.areas[ID]!;
    const map = mapOfRows(["E.~~", "....", "...."]);
    g.chests.add(ID, 2, 0, "chest");
    w.ground.drop(3, 0, "wood", 4);
    w.trees.add(1, 1, 1);
    g.at = { map: ID, x: 2, y: 0 };
    relayoutSave(g, { [ID]: 2 }, only(map));
    const chest = [...g.chests.each(ID)][0]!;
    expect(map.isWater(chest.x, chest.y)).toBe(false);
    const pile = w.ground.each()[0]!;
    expect(map.isWater(pile.x, pile.y)).toBe(false);
    expect(pile.count).toBe(4);
    expect(map.isWater(g.at.x, g.at.y)).toBe(false);
    expect(w.trees.count).toBe(1);
  });
});
