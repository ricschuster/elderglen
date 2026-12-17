import { describe, expect, it } from "vitest";
import {
  finishBuild,
  giveItem,
  giveMoney,
  giveXp,
  refillEnergy,
  setWeather,
  stepHouseTier,
  debugHours,
  debugPlaces,
} from "../src/core/debug";
import { maps } from "../src/content/maps";
import { MAX_HOUSE_TIER, houseOrderUpgrade, WOOD } from "../src/core/house";
import { allItems } from "../src/core/items";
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

  it("offers whole hours from 6:00 to 1:00, inside the day", () => {
    const h = debugHours();
    expect(h[0]).toBe(6 * 60);
    expect(h.at(-1)).toBe(25 * 60);
    expect(h.every((m) => m % 60 === 0)).toBe(true);
  });
});
