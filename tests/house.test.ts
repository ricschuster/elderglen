import { describe, expect, it } from "vitest";
import {
  BUILD_DAYS,
  CELLAR_MAP,
  houseHolds,
  houseFrame,
  houseTile5,
  resumeAt,
  houseHasCellar,
  houseVisibleTier,
  nextUpgrade,
  WAITING_ROOMS_LINE,
  isHouseMap,
  MAX_HOUSE_TIER,
  houseOrderProblem,
  houseOrderUpgrade,
  WOOD,
} from "../src/core/house";
import { defaultBed } from "../src/core/homes";
import { maps } from "../src/content/maps";
import oldWalkable from "./fixtures/house-layout4-walkable.json";
import { exitOpen } from "../src/core/map";
import { festivalToday } from "../src/core/festivals";
import { deserialize, newGame, serialize } from "../src/core/save";
import { reportLines } from "../src/core/report";
import { sleep } from "../src/core/sleep";

describe("house tier shown", () => {
  it("shows the start room at tier 0 and the new rooms at tier 1", () => {
    expect(houseVisibleTier(0)).toBe(0);
    expect(houseVisibleTier(1)).toBe(1);
  });

  it("shows the upper band at tier 2, and tier 3 shows tier 2", () => {
    expect(houseVisibleTier(2)).toBe(2);
    expect(houseVisibleTier(MAX_HOUSE_TIER)).toBe(2);
  });

  it("flags the cellar stairs from tier 3 only", () => {
    expect(houseHasCellar(2)).toBe(false);
    expect(houseHasCellar(3)).toBe(true);
  });

  it("clamps tiers out of range", () => {
    expect(houseVisibleTier(-1)).toBe(0);
    expect(houseVisibleTier(NaN)).toBe(0);
  });

  it("knows which maps are house interiors", () => {
    expect(isHouseMap("house")).toBe(true);
    expect(isHouseMap("house-1")).toBe(true);
    expect(isHouseMap("farm")).toBe(false);
  });

  it("has one house map that grows, with no map per tier", () => {
    expect(maps.ids).toContain("house");
    expect(maps.ids).not.toContain("house-1");
    expect(maps.maxTier("house")).toBe(2);
  });
});

/** The cells reachable from the door in the layout 4 map, in its own frame (before the shift). */
const OLD_WALKABLE = oldWalkable as Record<string, string[]>;
const oldCells = (tier: number) => {
  const out: [number, number][] = [];
  OLD_WALKABLE[`tier${tier}`]!.forEach((row, y) =>
    [...row].forEach((c, x) => {
      if (c === "#") out.push([x, y]);
    }),
  );
  return out;
};

/** Old frame cells that fixtures now stand on (note 85, "Fixtures"): the counters, sink and fridge, the weather glass, and the nursery's crib and child beds. */
const FIXTURE_CELLS = new Set([
  "3,11",
  "4,11",
  "7,11",
  "8,11",
  "15,13",
  ...[19, 20, 26, 27, 30, 31].flatMap((x) => [`${x},1`, `${x},2`]),
]);

/** A layout 5 row in the current frame (two rows inserted above each band, layout 6). */
const Y = (y: number) => houseTile5(0, y).y;

describe("house frame shift (layouts 5 and 6, notes 85 and 133)", () => {
  const walk = (tier: number) => {
    const m = maps.get("house", tier);
    return m.reachable(m.entry("door")!);
  };
  const at = (x: number, y: number) => houseFrame(x, y).join(",");

  it("loses nothing walkable at tiers 0 and 1, shifted by (20, 11)", () => {
    for (const tier of [0, 1]) {
      const now = walk(tier);
      for (const [x, y] of oldCells(tier))
        if (!FIXTURE_CELLS.has(`${x},${y}`))
          expect(now.has(at(x, y))).toBe(true);
    }
  });

  it("loses nothing walkable at tier 2 but the old stairs at (6, 10)", () => {
    const now = walk(2);
    for (const [x, y] of oldCells(2))
      if (!(x === 6 && y === 10) && !FIXTURE_CELLS.has(`${x},${y}`))
        expect(now.has(at(x, y))).toBe(true);
    expect(now.has(at(6, 10))).toBe(false);
    expect(maps.get("house", 2).isBlocked(...houseFrame(6, 10))).toBe(true);
  });

  it("opens the kitchen wall from tier 1, x 10 to 11 and y 13 to 20", () => {
    const t1 = walk(1);
    for (let y = 13; y <= 20; y++)
      for (const x of [10, 11]) expect(t1.has(at(x, y))).toBe(true);
    expect(walk(0).has(at(10, 13))).toBe(false);
    expect(maps.get("house", 0).isBlocked(...houseFrame(11, 13))).toBe(true);
  });

  it("widens the bedroom passage to 4 rows, x 21 to 23 and y 14 to 17", () => {
    const t1 = walk(1);
    for (let y = 14; y <= 17; y++)
      for (const x of [21, 22, 23]) expect(t1.has(at(x, y))).toBe(true);
    for (const y of [13, 18])
      for (const x of [22, 23]) expect(t1.has(at(x, y))).toBe(false);
  });

  it("opens the spare room to the nursery over 5 rows at tier 2", () => {
    const t2 = walk(2);
    for (let y = 3; y <= 7; y++) expect(t2.has(at(16, y))).toBe(true);
    for (const y of [2, 8]) expect(t2.has(at(16, y))).toBe(false);
  });

  it("makes the front door 1 wide at every tier", () => {
    for (const tier of [0, 1, 2]) {
      const m = maps.get("house", tier);
      expect(m.isBlocked(...houseFrame(13, 21))).toBe(false);
      expect(m.isBlocked(...houseFrame(14, 21))).toBe(true);
      expect(m.isBlocked(...houseFrame(12, 21))).toBe(true);
      expect(m.isBlocked(...houseFrame(15, 21))).toBe(true);
      const door = m.exits.find((e) => e.map === "farm")!;
      expect([door.x, door.y, door.w, door.h]).toEqual([33, Y(32), 1, 1]);
    }
  });

  it("cuts stairs A, B and C, each 3 wide, at tier 2 only", () => {
    const t2 = walk(2);
    const t1 = walk(1);
    for (const [x0, y1] of [
      [12, 12],
      [18, 12],
      [30, 10],
    ] as const)
      for (let x = x0; x < x0 + 3; x++)
        for (let y = 10; y <= y1; y++) {
          expect(t2.has(at(x, y))).toBe(true);
          expect(t1.has(at(x, y))).toBe(false);
        }
    // Each stair joins a floor above to a floor below.
    expect(t2.has(at(13, 9))).toBe(true);
    expect(t2.has(at(13, 13))).toBe(true);
    expect(t2.has(at(31, 9))).toBe(true);
    expect(t2.has(at(31, 11))).toBe(true);
  });

  it("shifts the markers by (20, 11)", () => {
    const m = maps.get("house", 1);
    expect(m.entry("door")).toMatchObject({ x: 33, y: Y(31) });
    expect(m.services.find((s) => s.kind === "cooking")).toMatchObject({
      x: 25,
      y: Y(22),
    });
  });
});

describe("house tier in the save", () => {
  it("starts at tier 0", () => {
    expect(newGame().houseTier).toBe(0);
  });

  it("round-trips the tier", () => {
    const g = newGame();
    g.houseTier = 1;
    expect(deserialize(serialize(g))!.houseTier).toBe(1);
  });

  it("loads a save without a tier as tier 0", () => {
    const raw = JSON.parse(serialize(newGame()));
    delete raw.houseTier;
    expect(deserialize(JSON.stringify(raw))!.houseTier).toBe(0);
  });

  it("clamps a tier that is too high", () => {
    const raw = JSON.parse(serialize(newGame()));
    raw.houseTier = 50;
    expect(deserialize(JSON.stringify(raw))!.houseTier).toBe(MAX_HOUSE_TIER);
  });
});

describe("house maps", () => {
  const start = () => maps.get("house", 0);
  const tier1 = () => maps.get("house", 1);
  const tier2 = () => maps.get("house", 2);

  it("is one 74 by 52 map at every tier, with the start room 11 by 14 in it", () => {
    for (const m of [start(), tier1(), tier2(), maps.get("house", 3)])
      expect([m.width, m.height]).toEqual([74, 52]);
    expect(start().bounds).toEqual({ x: 31, y: 27, w: 11, h: 14 });
    expect(tier1().bounds).toEqual({ x: 22, y: 25, w: 31, h: 16 });
  });

  it("clamps the camera to the whole house at tiers 2 and 3", () => {
    const whole = { x: 20, y: 13, w: 35, h: 28 };
    expect(tier2().bounds).toEqual(whole);
    expect(maps.get("house", 3).bounds).toEqual(whole);
  });

  it("keeps the start room's walls, floor and door the same at every tier", () => {
    const a = start().reachable(start().entry("door")!);
    const b = tier1().reachable(tier1().entry("door")!);
    expect(start().entry("door")).toEqual(tier1().entry("door"));
    // Everything the start room offers is still there at tier 1.
    for (let y = Y(24); y <= Y(31); y++)
      for (let x = 32; x <= 40; x++)
        if (a.has(`${x},${y}`) && !(x === 40 && y === Y(30)))
          expect(b.has(`${x},${y}`)).toBe(true);
  });

  it("shows nothing unbuilt at tier 0: the rest is void that cannot be walked", () => {
    const m = start();
    const walkable = m.reachable(m.entry("door")!);
    for (const t of walkable) {
      const [x, y] = t.split(",").map(Number) as [number, number];
      expect(x >= 31 && x < 42 && y >= Y(23) - 2 && y < Y(33)).toBe(true);
    }
    expect(m.isBlocked(26, Y(26))).toBe(true); // where the kitchen will be
    expect(m.isBlocked(47, Y(26))).toBe(true); // where the bedroom will be
    expect(m.isBlocked(26, Y(16))).toBe(true); // where the upper band will be
    expect(walkable.has(`26,${Y(26)}`)).toBe(false);
  });

  it("has no bed marker; the plain wake tile of each tier is floor (note 134)", () => {
    for (const [m, tier] of [
      [start(), 0],
      [tier1(), 1],
    ] as const) {
      expect(m.services.filter((s) => s.kind === "bed")).toHaveLength(0);
      const d = defaultBed(tier);
      expect(m.isBlocked(d.x, d.y)).toBe(false);
    }
  });

  it("cuts doorways through the start room's walls at tier 1 only", () => {
    expect(start().isBlocked(31, Y(26))).toBe(true);
    expect(start().isBlocked(41, Y(26))).toBe(true);
    expect(tier1().isBlocked(31, Y(26))).toBe(false);
    expect(tier1().isBlocked(39, Y(26))).toBe(false);
  });

  it("has no problems on either map", () => {
    expect(start().problems()).toEqual([]);
    expect(tier1().problems()).toEqual([]);
    expect(maps.problems()).toEqual([]);
  });

  it("leads each door back to the farm's house entry", () => {
    for (const m of [start(), tier1()]) {
      const door = m.exits.find((e) => e.map === "farm")!;
      expect(door.entry).toBe("from_house");
      expect(m.entry("door")).toBeDefined();
    }
  });

  it("keeps the plain wake tile reachable from the door on both maps", () => {
    for (const [m, tier] of [
      [start(), 0],
      [tier1(), 1],
    ] as const) {
      const d = defaultBed(tier);
      expect(m.reachable(m.entry("door")!).has(`${d.x},${d.y}`)).toBe(true);
    }
  });

  it("lets the player walk from the door into the kitchen and bedroom at tier 1", () => {
    const walkable = tier1().reachable(tier1().entry("door")!);
    expect(walkable.has(`26,${Y(26)}`)).toBe(true); // kitchen
    expect(walkable.has(`47,${Y(26)}`)).toBe(true); // bedroom
  });
});

describe("house tiers 2 and 3", () => {
  const tier2 = () => maps.get("house", 2);
  const walk = (m = tier2()) => m.reachable(m.entry("door")!);

  it("keeps the start room and tier 1 rooms unchanged, and only adds tiles", () => {
    const t1 = maps.get("house", 1);
    const before = walk(t1);
    const after = walk();
    for (const t of before) expect(after.has(t)).toBe(true);
    expect(t1.entry("door")).toEqual(tier2().entry("door"));
    expect(tier2().services.filter((s) => s.kind === "bed")).toHaveLength(0);
  });

  it("is still black void above at tier 1", () => {
    const t1 = maps.get("house", 1);
    expect(t1.isBlocked(26, Y(16))).toBe(true);
    expect(walk(t1).has(`26,${Y(16)}`)).toBe(false);
  });

  it("lets the player climb the stairs into the spare room and on to the nursery", () => {
    const w = walk();
    expect(w.has(`32,${Y(21)}`)).toBe(true); // stairs A
    expect(w.has(`38,${Y(21)}`)).toBe(true); // stairs B
    expect(w.has(`50,${Y(21)}`)).toBe(true); // stairs C
    expect(w.has(`26,${Y(16)}`)).toBe(true); // spare room
    expect(w.has(`36,${Y(16)}`)).toBe(true); // doorway between the rooms
    expect(w.has(`44,${Y(16)}`)).toBe(true); // nursery
  });

  it("widens the kitchen to 9 and the bedroom to 10 at tier 2, and the band to match", () => {
    const t2 = tier2();
    const row = (y: number, x0: number, x1: number) =>
      Array.from({ length: x1 - x0 + 1 }, (_, i) => x0 + i).filter(
        (x) => !t2.isBlocked(x, y),
      );
    // Kitchen interior x 1 to 9 at tier 2 (was 3 to 9), bedroom 24 to 33 (was 24 to 31).
    expect(row(Y(24), 20, 29)).toEqual([21, 22, 23, 24, 25, 26, 27, 28, 29]);
    expect(row(Y(24), 44, 54)).toEqual([
      44, 45, 46, 47, 48, 49, 50, 51, 52, 53,
    ]);
    // Spare room and nursery gain 2 columns each, the divider stays at 16.
    expect(t2.isBlocked(21, Y(14))).toBe(false);
    expect(t2.isBlocked(36, Y(12))).toBe(true);
    expect(t2.isBlocked(53, Y(14))).toBe(false);
    expect(t2.isBlocked(54, Y(14))).toBe(true);
  });

  it("keeps the tier 1 view the same at tier 2 apart from the wider rooms", () => {
    const t1 = maps.get("house", 1);
    const t2 = tier2();
    for (let y = 0; y < 52; y++)
      for (let x = 0; x < 74; x++)
        if (!t1.isBlocked(x, y)) expect(t2.isBlocked(x, y)).toBe(false);
    // Tier 1 itself does not show the widened columns.
    expect(t1.isBlocked(21, Y(24))).toBe(true);
    expect(t1.isBlocked(53, Y(24))).toBe(true);
  });

  it("has no problems at any tier", () => {
    for (let t = 0; t <= 3; t++)
      expect(maps.get("house", t).problems()).toEqual([]);
    expect(maps.problems()).toEqual([]);
  });

  it("orders tier 2 for 65,000g and 100 hardwood, only after tier 1", () => {
    const g = newGame();
    g.money = 200000;
    g.inventory.add(WOOD, 450);
    g.inventory.add("hardwood", 150);
    expect(houseOrderProblem(g)).toBeUndefined();
    g.houseTier = 1;
    expect(nextUpgrade(1)).toEqual({ coin: 65000, wood: 0, hardwood: 100 });
    g.money = 64999;
    expect(houseOrderProblem(g)).toMatch(/1g more/);
    g.money = 65000;
    g.inventory.remove("hardwood", 51);
    expect(houseOrderProblem(g)).toBe("You need 1 more hardwood.");
    g.inventory.add("hardwood", 1);
    expect(houseOrderProblem(g)).toBeUndefined();
    expect(houseOrderUpgrade(g)).toBe(true);
    expect(g.money).toBe(0);
    expect(g.inventory.count("hardwood")).toBe(0);
    expect(g.houseBuild).toEqual({ tier: 2, daysLeft: BUILD_DAYS });
  });

  it("orders tier 3 for 100,000g alone, only after tier 2, and nothing past it", () => {
    const g = newGame();
    g.money = 100000;
    expect(nextUpgrade(2)).toEqual({ coin: 100000, wood: 0, hardwood: 0 });
    g.houseTier = 2;
    expect(houseOrderProblem(g)).toBeUndefined();
    expect(houseOrderUpgrade(g)).toBe(true);
    expect(g.money).toBe(0);
    expect(g.houseBuild).toEqual({ tier: 3, daysLeft: BUILD_DAYS });
    g.houseBuild = undefined;
    g.houseTier = 3;
    g.money = 999999;
    expect(houseOrderProblem(g)).toMatch(/no further upgrade/);
    expect(houseOrderUpgrade(g)).toBe(false);
  });

  it("finishes tier 2 on the third morning with the waiting rooms line", () => {
    const g = newGame();
    g.houseTier = 1;
    g.houseBuild = { tier: 2, daysLeft: BUILD_DAYS };
    for (let i = 1; i <= 3; i++) {
      while (festivalToday(g.day.clock.day + 1)) g.day.clock.day += 1;
      const r = sleep(g, [], () => 0.5);
      expect(r.houseFinished).toBe(i === 3);
      if (i === 3) {
        expect(r.houseTier).toBe(2);
        expect(reportLines(r)).toContain(WAITING_ROOMS_LINE);
      }
    }
    expect(g.houseTier).toBe(2);
  });
});

describe("house upgrade order", () => {
  const rich = () => {
    const g = newGame();
    g.money = 12000;
    g.inventory.add(WOOD, 450);
    return g;
  };
  const noSpots: never[] = [];
  const sleepOnce = (g: ReturnType<typeof newGame>) =>
    sleep(g, noSpots, () => 0.5);
  /** Move the clock so the next sleep wakes on a day with no festival. */
  const toPlainDay = (g: ReturnType<typeof newGame>) => {
    while (festivalToday(g.day.clock.day + 1)) g.day.clock.day += 1;
  };

  it("needs both the coin and the wood", () => {
    const g = newGame();
    expect(houseOrderProblem(g)).toMatch(/9500g more and 450 more wood/);
    g.money = 10000;
    expect(houseOrderProblem(g)).toMatch(/450 more wood/);
    expect(houseOrderProblem(g)).not.toMatch(/g more/);
    g.inventory.add(WOOD, 449);
    expect(houseOrderProblem(g)).toMatch(/1 more wood/);
    g.inventory.add(WOOD);
    expect(houseOrderProblem(g)).toBeUndefined();
  });

  it("takes the payment and starts a three day build", () => {
    const g = rich();
    expect(houseOrderUpgrade(g)).toBe(true);
    expect(g.money).toBe(2000);
    expect(g.inventory.count(WOOD)).toBe(0);
    expect(g.houseBuild).toEqual({ tier: 1, daysLeft: BUILD_DAYS });
    expect(g.houseTier).toBe(0);
  });

  it("refuses a second order while one is building", () => {
    const g = rich();
    houseOrderUpgrade(g);
    g.money = 99999;
    g.inventory.add(WOOD, 450);
    expect(houseOrderUpgrade(g)).toBe(false);
    expect(houseOrderProblem(g)).toMatch(/already at work/);
  });

  it("refuses an upgrade past the last one for sale", () => {
    const g = rich();
    g.houseTier = 3;
    expect(houseOrderProblem(g)).toMatch(/no further upgrade/);
    expect(houseOrderUpgrade(g)).toBe(false);
  });

  it("opens the new rooms on the third morning, not before", () => {
    const g = rich();
    toPlainDay(g);
    houseOrderUpgrade(g);
    for (let i = 1; i <= 2; i++) {
      toPlainDay(g);
      const r = sleepOnce(g);
      expect(r.houseFinished).toBe(false);
      expect(g.houseTier).toBe(0);
    }
    toPlainDay(g);
    const r = sleepOnce(g);
    expect(r.houseFinished).toBe(true);
    expect(g.houseTier).toBe(1);
    expect(g.houseBuild).toBeUndefined();
  });

  it("does not count a festival morning", () => {
    const g = rich();
    houseOrderUpgrade(g);
    g.houseBuild!.daysLeft = 1;
    const fest = [...Array(120).keys()].find((d) => festivalToday(d + 1))! + 1;
    g.day.clock.day = fest - 1;
    expect(sleepOnce(g).houseFinished).toBe(false);
    expect(g.houseBuild!.daysLeft).toBe(1);
    toPlainDay(g);
    expect(sleepOnce(g).houseFinished).toBe(true);
  });

  it("saves and resumes a build in progress", () => {
    const g = rich();
    houseOrderUpgrade(g);
    g.houseBuild!.daysLeft = 2;
    const back = deserialize(serialize(g))!;
    expect(back.houseBuild).toEqual({ tier: 1, daysLeft: 2 });
  });

  it("ignores a saved build that makes no sense", () => {
    for (const bad of [
      { tier: 3, daysLeft: 2 },
      { tier: 1, daysLeft: 0 },
      { tier: 1, daysLeft: 9 },
      { tier: 1, daysLeft: "x" },
    ]) {
      const raw = JSON.parse(serialize(newGame()));
      raw.houseBuild = bad;
      expect(deserialize(JSON.stringify(raw))!.houseBuild).toBeUndefined();
    }
  });
});

describe("sawmill map", () => {
  it("joins Hearthwell's sawmill door both ways", () => {
    expect(
      maps.get("hearthwell").exits.find((e) => e.id === "sawmill"),
    ).toMatchObject({ map: "sawmill", entry: "door" });
    expect(
      maps.get("farm").exits.find((e) => e.id === "sawmill"),
    ).toBeUndefined();
    expect(maps.get("sawmill").exits[0]).toMatchObject({
      map: "hearthwell",
      entry: "from_sawmill",
    });
  });

  it("has a carpenter's counter the player can reach", () => {
    const sawmill = maps.get("sawmill");
    const counter = sawmill.services.find((s) => s.kind === "carpenter")!;
    const walkable = sawmill.reachable(sawmill.entry("door")!);
    expect(walkable.has(`${counter.x},${counter.y + 1}`)).toBe(true);
  });
});

describe("cellar map", () => {
  const tier2 = () => maps.get("house", houseVisibleTier(3));
  const stairsDown = () => tier2().exits.find((e) => e.id === "cellar")!;

  it("is its own small map, not a house map", () => {
    const cellar = maps.get(CELLAR_MAP);
    expect(isHouseMap(CELLAR_MAP)).toBe(false);
    expect(maps.maxTier(CELLAR_MAP)).toBe(0);
    expect([cellar.width, cellar.height]).toEqual([19, 17]);
    expect(maps.problems()).toEqual([]);
  });

  it("joins the house stairs and the cellar stairs both ways", () => {
    expect(stairsDown()).toMatchObject({
      map: CELLAR_MAP,
      entry: "from_above",
    });
    expect(maps.get(CELLAR_MAP).exits[0]).toMatchObject({
      map: "house",
      entry: "from_cellar",
    });
    expect(tier2().entry("from_cellar")).toBeDefined();
  });

  it("has no stairs before tier 2 and keeps them shut until tier 3", () => {
    expect(maps.get("house", 1).exits.some((e) => e.id === "cellar")).toBe(
      false,
    );
    const stairs = stairsDown();
    expect(exitOpen(stairs, new Set(houseHolds(2)))).toBe(false);
    expect(exitOpen(stairs, new Set(houseHolds(3)))).toBe(true);
  });

  it("goes up through a one tile doorway in a 3 row top wall, as the house door (ruling 5)", () => {
    const map = maps.get(CELLAR_MAP);
    const exit = map.exits[0]!;
    expect([exit.w, exit.h]).toEqual([1, 1]);
    expect(exit.y).toBe(0);
    const from = map.entry("from_above")!;
    expect(from.x).toBe(exit.x);
    expect(from.y).toBe(3);
    // the doorway runs through all three wall rows and the room below it is walkable
    const walkable = map.reachable(from);
    for (const y of [0, 1, 2])
      expect(walkable.has(`${exit.x},${y}`)).toBe(true);
    expect(walkable.has(`${exit.x - 1},1`)).toBe(false);
  });

  it("goes down through a one tile doorway, as the front door (owner, 2026-12-13)", () => {
    const s = stairsDown();
    expect([s.w, s.h]).toEqual([1, 1]);
    const door = tier2().exits.find((e) => e.map === "farm")!;
    expect(s.y).toBe(door.y);
  });

  it("is empty and waiting: open floor, no services", () => {
    const cellar = maps.get(CELLAR_MAP);
    expect(cellar.services).toEqual([]);
    expect(cellar.reachable(cellar.entry("from_above")!).size).toBeGreaterThan(
      100,
    );
  });

  it("is reachable from the kitchen", () => {
    const map = tier2();
    const walkable = map.reachable(map.entry("door")!);
    const s = stairsDown();
    expect(walkable.has(`${s.x},${s.y}`)).toBe(true);
  });

  it("loads a save made in the cellar back into the cellar", () => {
    const g = newGame();
    g.houseTier = 3;
    // A record from before `at` holds the cellar marker only.
    const raw = JSON.parse(serialize(g));
    raw.resumeMap = CELLAR_MAP;
    const back = deserialize(JSON.stringify(raw))!;
    expect(resumeAt(back)).toEqual({ map: CELLAR_MAP, entry: "from_above" });
    expect(resumeAt(deserialize(serialize(g))!)).toBeUndefined();
  });

  it("puts a resumed player back on the tile they stood on", () => {
    const g = newGame();
    g.houseTier = 3;
    const raw = JSON.parse(serialize(g, { kind: "resume" }));
    raw.at = { map: CELLAR_MAP, x: 2, y: 2 };
    const back = deserialize(JSON.stringify(raw))!;
    expect(resumeAt(back)).toMatchObject({ map: CELLAR_MAP, x: 2, y: 2 });
    // No stairs open: the cellar spot is not offered.
    expect(resumeAt({ ...back, houseTier: 0 })).toBeUndefined();
  });

  it("starts at the farm if the stairs are not open", () => {
    expect(resumeAt({ resumeMap: CELLAR_MAP, houseTier: 2 })).toBeUndefined();
  });

  it("ignores an unknown saved map", () => {
    const raw = JSON.parse(serialize(newGame()));
    raw.resumeMap = "mine-3";
    expect(deserialize(JSON.stringify(raw))!.resumeMap).toBeUndefined();
  });
});
