import { describe, expect, it } from "vitest";
import {
  buyAnimal,
  isAdult,
  isBuilt,
  siteOf,
  SPECIES,
  tierOf,
} from "../src/core/animals";
import { cabinRect, MAX_CABINS } from "../src/core/cabins";
import { farmMapOf, farmTypeById, FARM_TYPES } from "../src/core/farmtypes";
import { greenhouseRepaired } from "../src/core/greenhouse";
import { doorAt, placementProblem } from "../src/core/placement";
import {
  addAnimal,
  gladAnimals,
  removeAnimal,
  resetAnimalDay,
  addCabin,
  debugBuildingTier,
  removeFreeCabin,
  repairGreenhouse,
  setBuildingTier,
  setSilo,
  finishBuild,
  giveItem,
  giveMoney,
  giveXp,
  refillEnergy,
  setWeather,
  stepHouseTier,
  debugHours,
  debugFloors,
  debugPlaces,
  DEBUG_QUICK_GO,
} from "../src/core/debug";
import { maps } from "../src/content/maps";
import { MAX_HOUSE_TIER, houseOrderUpgrade, WOOD } from "../src/core/house";
import { allItems } from "../src/core/items";
import { BUILT_FLOORS } from "../src/core/mines";
import { newGame } from "../src/core/save";

describe("debug edits", () => {
  it("adds money and never goes below zero", () => {
    const g = newGame();
    const start = g.money;
    giveMoney(g, 1000);
    expect(g.money).toBe(start + 1000);
    giveMoney(g, -g.money - 50);
    expect(g.money).toBe(0);
  });

  it("gives items, refusing unknown ids and a full backpack", () => {
    const g = newGame();
    expect(giveItem(g, WOOD, 450)).toBe("ok");
    expect(g.inventory.count(WOOD)).toBe(450);
    expect(giveItem(g, "nonsense", 1)).toBe("unknown");
    const room = g.inventory.room(WOOD);
    expect(giveItem(g, WOOD, room + 1)).toBe("full");
    expect(g.inventory.count(WOOD)).toBe(450);
  });

  it("gives items with a quality suffix", () => {
    const g = newGame();
    expect(giveItem(g, "parsnip@gold", 3)).toBe("ok");
    expect(g.inventory.count("parsnip@gold")).toBe(3);
  });

  it("lists items once each, wood included", () => {
    const ids = allItems().map((i) => i.id);
    expect(ids).toContain(WOOD);
    expect(new Set(ids).size).toBe(ids.length);
  });

  it("reports a level-up from XP", () => {
    const g = newGame();
    expect(giveXp(g, "farming", 100)).toBe(1);
    expect(giveXp(g, "farming", 1)).toBeUndefined();
  });

  it("sets the weather", () => {
    const g = newGame();
    setWeather(g, "rainy");
    expect(g.weather).toBe("rainy");
  });

  it("steps the house tier within range", () => {
    const g = newGame();
    stepHouseTier(g, -1);
    expect(g.houseTier).toBe(0);
    for (let i = 0; i < 10; i++) stepHouseTier(g, 1);
    expect(g.houseTier).toBe(MAX_HOUSE_TIER);
  });

  it("finishes a build now, and says so when there is none", () => {
    const g = newGame();
    expect(finishBuild(g)).toBe(false);
    giveMoney(g, 10000);
    giveItem(g, WOOD, 450);
    expect(houseOrderUpgrade(g)).toBe(true);
    expect(finishBuild(g)).toBe(true);
    expect(g.houseTier).toBe(1);
    expect(g.houseBuild).toBeUndefined();
  });

  it("refills energy", () => {
    const g = newGame();
    g.day.energy.spend(100);
    refillEnergy(g);
    expect(g.day.energy.current).toBe(270);
  });
});

describe("item groups for the picker", () => {
  it("every item has a group, so none falls into Other", () => {
    const loose = allItems().filter((i) => i.group === undefined);
    expect(loose.map((i) => i.id)).toEqual([]);
  });
});

describe("Go to and Time lists (note 42)", () => {
  it("lists every map with entries, houses at their door first", () => {
    const places = debugPlaces(maps);
    const by = new Map(places.map((p) => [p.map, p]));
    expect(by.get("general-store")).toMatchObject({ group: "Indoors" });
    expect(by.get("general-store")!.entries[0]).toBe("door");
    expect(by.get("hearthwell")!.group).toBe("Outdoors");
    expect(by.get("hearthwell")!.entries).toContain("from_farm");
    for (const p of places) {
      expect(p.entries.length).toBeGreaterThan(0);
      expect(new Set(p.entries).size).toBe(p.entries.length);
    }
  });

  it("has quick jumps that name real entries", () => {
    for (const q of DEBUG_QUICK_GO)
      expect(maps.get(q.map).entries.map((e) => e.name)).toContain(q.entry);
  });

  it("lists every mine floor once, in tens", () => {
    const floors = debugFloors().flatMap((t) => t.floors.map((f) => f.floor));
    expect(floors).toEqual(
      Array.from({ length: BUILT_FLOORS }, (_, i) => i + 1),
    );
  });

  it("offers whole hours from 6:00 to 1:00, inside the day", () => {
    const h = debugHours();
    expect(h[0]).toBe(6 * 60);
    expect(h.at(-1)).toBe(25 * 60);
    expect(h.every((m) => m % 60 === 0)).toBe(true);
  });
});

describe("Farm buildings (note 42)", () => {
  it("builds each building on every farm type, on a spot the rules allow", () => {
    for (const t of FARM_TYPES)
      for (const b of ["coop", "barn", "stable"] as const) {
        const g = newGame();
        g.farmType = t.id;
        expect(setBuildingTier(g, b, 1)).toBeUndefined();
        expect(isBuilt(g.animals, b)).toBe(true);
        const s = siteOf(g, b, t.map)!;
        expect(
          placementProblem(g, farmMapOf(g), t.map, b, s.x, s.y),
        ).toBeUndefined();
      }
  });

  it("steps a coop up and down, and takes it away", () => {
    const g = newGame();
    expect(debugBuildingTier(g, "coop")).toBe(0);
    for (const tier of [1, 2, 3, 2, 0]) {
      expect(setBuildingTier(g, "coop", tier)).toBeUndefined();
      expect(debugBuildingTier(g, "coop")).toBe(tier);
    }
    expect(g.animals.sites.coop).toBeUndefined();
    expect(setBuildingTier(g, "coop", 4)).toBeDefined();
  });

  it("keeps a coop that has an animal in it", () => {
    const g = newGame();
    setBuildingTier(g, "coop", 1);
    g.money = 100000;
    expect(buyAnimal(g, "chicken", "Pip")).toBeTruthy();
    expect(setBuildingTier(g, "coop", 0)).toMatch(/animals/);
    expect(debugBuildingTier(g, "coop")).toBe(1);
  });

  it("builds and removes the silo, and repairs the greenhouse", () => {
    const g = newGame();
    setSilo(g, true);
    expect(g.animals.silo).toBe(true);
    setSilo(g, false);
    expect(g.animals.silo).toBe(false);
    expect(repairGreenhouse(g)).toBeUndefined();
    expect(greenhouseRepaired(g)).toBe(true);
  });

  it("never stands a cabin in front of the coop door", () => {
    const g = newGame();
    setBuildingTier(g, "coop", 1);
    for (let i = 0; i < MAX_CABINS; i++) addCabin(g, "log");
    const s = siteOf(g, "coop", farmTypeById(g.farmType).map)!;
    const door = doorAt("coop", s.x, s.y);
    for (const c of g.cabins!.cabins.map((c) => cabinRect(c)))
      expect(
        door.x >= c.x &&
          door.x < c.x + c.w &&
          door.y + 1 >= c.y &&
          door.y + 1 < c.y + c.h,
      ).toBe(false);
  });

  it("adds cabins up to the cap for free, and removes empty ones", () => {
    const g = newGame();
    const money = g.money;
    expect(removeFreeCabin(g)).toBe(false);
    for (let i = 0; i < MAX_CABINS; i++)
      expect(addCabin(g, "log")).toBeUndefined();
    expect(addCabin(g, "stone")).toBeDefined();
    expect(g.money).toBe(money);
    expect(removeFreeCabin(g)).toBe(true);
    expect(g.cabins!.cabins).toHaveLength(MAX_CABINS - 1);
  });
});

describe("Farm animals (note 42)", () => {
  it("adds a pig for free on a farm with no barn, and builds the barn it needs", () => {
    const g = newGame();
    const money = g.money;
    expect(addAnimal(g, "pig", true, () => 0)).toBeUndefined();
    expect(tierOf(g.animals, "barn")).toBe(SPECIES.pig.tier);
    expect(isAdult(g.animals.animals[0]!)).toBe(true);
    expect(g.money).toBe(money);
    expect(addAnimal(g, "cow", false, () => 0)).toBeUndefined();
    expect(isAdult(g.animals.animals[1]!)).toBe(false);
  });
  it("grows the coop as it fills, and refuses past the last tier", () => {
    const g = newGame();
    for (let i = 0; i < 12; i++)
      expect(addAnimal(g, "chicken", true, () => 0)).toBeUndefined();
    expect(tierOf(g.animals, "coop")).toBe(3);
    expect(addAnimal(g, "chicken", true, () => 0)).toMatch(/full/);
    expect(g.animals.animals).toHaveLength(12);
  });
  it("takes one away, and resets and raises the care", () => {
    const g = newGame();
    addAnimal(g, "chicken", true, () => 0);
    expect(removeAnimal(g, "duck")).toBe(false);
    const a = g.animals.animals[0]!;
    a.fed = a.petted = true;
    resetAnimalDay(g);
    expect([a.fed, a.petted]).toEqual([false, false]);
    gladAnimals(g);
    expect(a.friendship).toBe(1000);
    expect(removeAnimal(g, "chicken")).toBe(true);
    expect(g.animals.animals).toHaveLength(0);
  });
});
