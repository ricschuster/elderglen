import { describe, expect, it } from "vitest";
import { chop, clearWeed, plant, type Outcome } from "../src/core/actions";
import { cropById } from "../src/core/crops";
import {
  FARM_TYPES,
  farmMapOf,
  farmTypeById,
  isFarmMap,
  resolveMapId,
} from "../src/core/farmtypes";
import { MAX_ENERGY } from "../src/core/energy";
import { maps } from "../src/content/maps";
import { deserialize, newGame, serialize } from "../src/core/save";
import { startGame } from "../src/core/toolbar";
import { MIXED_SEED } from "../src/core/weeds";
import { seedId } from "../src/core/items";
import { DEFAULT_LOOK } from "../src/core/look";
import { sleep } from "../src/core/sleep";
import { sweep } from "./helpers/sweep";

const dropOf = (o: Outcome) => (o.ok ? o.item : undefined);

const ENTRIES = ["start", "from_house", "from_hearthwell"];

describe("farm type data", () => {
  it("lists Standard and Woodland, each with a real map", () => {
    expect(FARM_TYPES.map((t) => t.id)).toEqual(["standard", "woodland"]);
    for (const t of FARM_TYPES) {
      const map = maps.get(t.map);
      for (const e of ENTRIES)
        expect(map.entry(e), `${t.id} ${e}`).toBeDefined();
      expect(map.problems()).toEqual([]);
      expect(isFarmMap(t.map)).toBe(true);
    }
  });

  it("falls back to Standard for a missing or unknown id", () => {
    expect(farmTypeById(undefined).id).toBe("standard");
    expect(farmTypeById("nope").id).toBe("standard");
  });

  it("turns the interiors' farm exit into the farm type's map", () => {
    expect(resolveMapId("farm", "woodland")).toBe("farm-woodland");
    expect(resolveMapId("farm", "standard")).toBe("farm");
    expect(resolveMapId("hall", "woodland")).toBe("hall");
    for (const id of ["house", "sawmill", "hall", "mine", "cellar"])
      for (const exit of maps.get(id).exits)
        if (exit.map === "farm")
          for (const t of FARM_TYPES)
            expect(maps.get(t.map).entry(exit.entry)).toBeDefined();
  });

  // Standard is the 80 by 65 layout (note 55); Woodland is still the 40 by 30
  // map, so it has much less farmland. Its relayout is a later task.
  it("gives Woodland much less farmland than Standard", () => {
    const std = maps.get("farm").tillableTiles().length;
    const wood = maps.get("farm-woodland").tillableTiles().length;
    expect(wood / std).toBeLessThan(0.5);
  });

  it("puts Woodland's forage in clearings, with more spots than Standard", () => {
    expect(maps.get("farm-woodland").forageSpots.length).toBeGreaterThan(
      maps.get("farm").forageSpots.length,
    );
    // Grown trees: 141 after the pine stand (step 10.5) plus 10 back on the edges (12.10).
    expect(
      maps.get("farm").trees.filter((t) => !t.large && t.stage === 5),
    ).toHaveLength(151);
    expect(maps.get("farm").trees.filter((t) => t.large)).toHaveLength(42);
    expect(maps.get("farm-woodland").trees.filter((t) => t.large)).toHaveLength(
      6,
    );
  });
});

// Note 119 step 10.5: the pine stand's massive logs are 2 by 2, four log tiles
// sharing one flag, so one chop clears the whole log.
it("gives Standard's pine stand 2 by 2 logs, one flag each", () => {
  const logs = maps.get("farm").logs;
  const flags = new Set(logs.map((l) => l.flag));
  expect(flags.size).toBe(6);
  for (const flag of flags) {
    const tiles = logs.filter((l) => l.flag === flag);
    const x = Math.min(...tiles.map((l) => l.x));
    const y = Math.min(...tiles.map((l) => l.y));
    expect(tiles.map((l) => `${l.x - x},${l.y - y}`).sort()).toEqual([
      "0,0",
      "0,1",
      "1,0",
      "1,1",
    ]);
  }
});

describe("a new game by farm type", () => {
  it("saves the look and loads old saves with the default", () => {
    const look = {
      ...DEFAULT_LOOK,
      name: "Ada",
      farmName: "Glen",
      body: "elf-f" as const,
    };
    const g = startGame("standard", Math.random, undefined, look);
    const back = deserialize(serialize(g))!;
    expect(back.look.name).toBe("Ada");
    expect(back.look.body).toBe("elf-f");
    const raw = JSON.parse(serialize(g));
    delete raw.look;
    expect(deserialize(JSON.stringify(raw))!.look).toEqual(DEFAULT_LOOK);
  });

  it("saves the pet and loads old saves with a fresh one", () => {
    const g = startGame("standard", Math.random);
    g.pet.arrived = true;
    g.pet.name = "Pip";
    g.pet.friendship = 340;
    g.pet.bowlFull = true;
    const back = deserialize(serialize(g))!;
    expect(back.pet).toEqual(g.pet);
    const raw = JSON.parse(serialize(g));
    delete raw.pet;
    expect(deserialize(JSON.stringify(raw))!.pet.arrived).toBe(false);
  });

  it("is Standard unless told otherwise", () => {
    expect(newGame().farmType).toBe("standard");
    expect(startGame().inventory.count(seedId("parsnip"))).toBe(15);
  });

  it("starts Woodland with its own trees, stumps and rocks and the normal kit", () => {
    const g = startGame("woodland");
    const map = farmMapOf(g);
    expect(g.farmType).toBe("woodland");
    expect(g.trees.count).toBe(map.trees.length);
    expect(g.rocks.count).toBe(map.rocks.length);
    expect(g.inventory.count(seedId("parsnip"))).toBe(15);
    const stump = map.trees.find((t) => t.large)!;
    expect(g.trees.at(stump.x, stump.y)?.stump).toBe(true);
    expect(g.trees.blocks(stump.x, stump.y)).toBe(true);
  });
});

describe("saving the choice", () => {
  it("round trips the farm type and a chopped large stump", () => {
    const g = startGame("woodland");
    g.toolTiers.axe = 1;
    const stump = farmMapOf(g).trees.find((t) => t.large)!;
    for (let i = 0; i < 8; i++) chop(g, stump.x, stump.y, () => 0.5);
    const back = deserialize(serialize(g))!;
    expect(back.farmType).toBe("woodland");
    expect(back.trees.at(stump.x, stump.y)?.regrow).toBe(4);
  });

  it("loads an old save, with no farm type, as Standard", () => {
    const raw = JSON.parse(serialize(startGame()));
    delete raw.farmType;
    const back = deserialize(JSON.stringify(raw))!;
    expect(back.farmType).toBe("standard");
    expect(back.trees.count).toBe(back.trees.save().length);
  });

  it("loads an unknown farm type as Standard", () => {
    const raw = JSON.parse(serialize(startGame()));
    raw.farmType = "volcano";
    expect(deserialize(JSON.stringify(raw))!.farmType).toBe("standard");
  });
});

describe("large stumps", () => {
  it("need a copper axe, and the basic axe is refused", () => {
    const g = startGame("woodland");
    const s = farmMapOf(g).trees.find((t) => t.large)!;
    expect(chop(g, s.x, s.y)).toEqual({
      ok: false,
      reason: "needs a better axe",
    });
    expect(g.day.energy.current).toBe(MAX_ENERGY);
  });

  it("give 2 hardwood each, then stand aside and regrow after the farm's days", () => {
    const g = startGame("woodland");
    g.toolTiers.axe = 1;
    const map = farmMapOf(g);
    const s = map.trees.find((t) => t.large)!;
    expect(chop(g, s.x, s.y, () => 0.5).ok).toBe(true);
    expect(g.trees.at(s.x, s.y)?.regrow).toBeUndefined(); // more swings needed
    for (let i = 0; i < 12; i++) chop(g, s.x, s.y, () => 0.5);
    sweep(g);
    expect(g.inventory.count("hardwood")).toBe(2);
    expect(g.inventory.count("wood")).toBe(0);
    expect(g.trees.blocks(s.x, s.y)).toBe(false);
    expect(chop(g, s.x, s.y)).toEqual({ ok: false, reason: "nothing to chop" });
    for (let day = 0; day < 4; day++) {
      expect(g.trees.blocks(s.x, s.y)).toBe(false);
      sleep(g, map.forageSpots, () => 0.99, map);
    }
    expect(g.trees.blocks(s.x, s.y)).toBe(true);
    expect(g.trees.at(s.x, s.y)?.regrow).toBeUndefined();
  });

  it("stay cleared on Standard, which has no regrow days", () => {
    const g = startGame();
    g.toolTiers.axe = 1;
    const map = farmMapOf(g);
    const s = map.trees.find((t) => t.large)!;
    expect(g.trees.blocks(s.x, s.y)).toBe(true);
    for (let i = 0; i < 8; i++) chop(g, s.x, s.y, () => 0.5);
    sweep(g);
    expect(g.inventory.count("hardwood")).toBe(2);
    expect(g.trees.at(s.x, s.y)).toBeUndefined();
    for (let day = 0; day < 6; day++)
      sleep(g, map.forageSpots, () => 0.99, map);
    expect(g.trees.at(s.x, s.y)).toBeUndefined();
  });

  it("never spread seeds", () => {
    const g = startGame("woodland");
    const map = farmMapOf(g);
    const before = g.trees.count;
    for (let i = 0; i < 5; i++) sleep(g, map.forageSpots, () => 0, map);
    const stumps = [...g.trees.each()].filter((t) => t.large);
    expect(stumps).toHaveLength(6);
    expect(g.trees.count).toBeGreaterThanOrEqual(before);
  });
});

describe("weeds and mixed seeds", () => {
  it("drop a mixed seed on Woodland whenever they drop no fiber", () => {
    const g = startGame("woodland");
    g.weeds.add(1, 1);
    expect(dropOf(clearWeed(g, 1, 1, "hoe", () => 0.99))).toBe(MIXED_SEED);
    g.weeds.add(2, 1);
    expect(dropOf(clearWeed(g, 2, 1, "hoe", () => 0))).toBe("fiber");
  });

  it("drop one 5 percent of the time when no fiber falls, on Standard", () => {
    const g = startGame();
    g.weeds.add(1, 1);
    g.weeds.add(2, 1);
    const a = [0.9, 0.04];
    expect(dropOf(clearWeed(g, 1, 1, "hoe", () => a.shift()!))).toBe(
      MIXED_SEED,
    );
    const b = [0.9, 0.06];
    expect(dropOf(clearWeed(g, 2, 1, "hoe", () => b.shift()!))).toBeUndefined();
  });

  it("plant a random crop that suits the season", () => {
    const g = startGame("woodland");
    const map = farmMapOf(g);
    const spot = map.tillableTiles()[0]!;
    g.farm.till(spot.x, spot.y);
    g.inventory.add(MIXED_SEED, 1);
    expect(plant(g, spot.x, spot.y, MIXED_SEED, () => 0.5).ok).toBe(true);
    const id = g.farm.plotAt(spot.x, spot.y)!.crop!.id;
    expect(cropById(id)!.seasons).toContain("spring");
    expect(g.inventory.count(MIXED_SEED)).toBe(0);
  });
});

describe("bundles", () => {
  it("keeps Woodland's fiber supply: weeds can appear on its farmland", () => {
    const map = maps.get("farm-woodland");
    expect(map.tillableTiles().length).toBeGreaterThan(30);
  });
});
