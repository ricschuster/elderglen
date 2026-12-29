import { describe, expect, it } from "vitest";
import { worldTip } from "../src/core/croptip";
import { tiredWarning } from "../src/core/energyrules";
import { Furniture, isHearth } from "../src/core/furniture";
import { GRASS_STARTER } from "../src/core/items";
import { START } from "../src/core/maps";
import { maps } from "../src/content/maps";
import { BOULDER_STONE } from "../src/core/mining";
import { newGame } from "../src/core/save";
import { offerIds } from "../src/core/shopoffers";
import { grassFree } from "../src/core/sleep";
import { reasonText, useHeld } from "../src/core/tools";
import furniture from "../src/content/furniture.json";

/** The rules of note 150, the owner's play comments round 2. */
const map = maps.get(START.map);
const pickaxe = { kind: "tool", tool: "pickaxe" } as const;
const starter = { kind: "item", id: GRASS_STARTER, count: 1 } as const;

describe("boulders", () => {
  const spot = map.rocks.find((r) => r.boulder)!;

  it("turn a basic pickaxe away, at no cost, and say what breaks them", () => {
    const g = newGame();
    const before = g.day.energy.current;
    const r = useHeld(g, map, pickaxe, spot.x, spot.y);
    expect(r.ok).toBe(false);
    expect(!r.ok && reasonText(r.reason)).toContain("Steel");
    expect(g.day.energy.current).toBe(before);
    expect(worldTip(g, map, "farm", spot.x, spot.y)?.name).toBe("Boulder");
  });

  it("break under a Steel one and give more stone", () => {
    const g = newGame();
    g.toolTiers.pickaxe = 2;
    for (let i = 0; i < 4 && g.rocks.at(spot.x, spot.y); i++)
      expect(useHeld(g, map, pickaxe, spot.x, spot.y).ok).toBe(true);
    expect(g.rocks.at(spot.x, spot.y)).toBeUndefined();
    expect(g.ground.at(spot.x, spot.y)).toMatchObject([
      { id: "stone", count: BOULDER_STONE },
    ]);
  });

  it("a small stone still breaks with the basic one", () => {
    const g = newGame();
    const small = map.rocks.find((r) => !r.boulder)!;
    expect(useHeld(g, map, pickaxe, small.x, small.y).ok).toBe(true);
  });
});

describe("grass", () => {
  it("the store sells a starter, which grows one tile on free farm ground", () => {
    const g = newGame();
    expect(offerIds(g)).toContain(GRASS_STARTER);
    g.inventory.add(GRASS_STARTER, 2);
    let at: { x: number; y: number } | undefined;
    for (let y = 0; y < map.height && !at; y++)
      for (let x = 0; x < map.width && !at; x++)
        if (!g.grass.at(x, y) && grassFree(g, map, x, y)) at = { x, y };
    expect(useHeld(g, map, starter, at!.x, at!.y).ok).toBe(true);
    expect(g.grass.at(at!.x, at!.y)).toBe(true);
    expect(g.inventory.count(GRASS_STARTER)).toBe(1);
    expect(worldTip(g, map, "farm", at!.x, at!.y)?.name).toBe("Grass");
    expect(useHeld(g, map, starter, at!.x, at!.y).ok).toBe(false);
    expect(g.inventory.count(GRASS_STARTER)).toBe(1);
  });
});

describe("energy words", () => {
  it("come at 20, at 10 and at nothing left", () => {
    expect(tiredWarning(21, 19)).toMatch(/tired/);
    expect(tiredWarning(19, 11)).toBeUndefined();
    expect(tiredWarning(11, 9)).toMatch(/very tired/);
    expect(tiredWarning(1, 0)).toMatch(/pass out/);
    expect(tiredWarning(0, -2)).toBeUndefined();
  });
});

describe("the chimney", () => {
  it("has a fire under it only while a hearth is lit", () => {
    const hearth = furniture.find((f) => isHearth(f.id))!.id;
    const f = new Furniture();
    f.add("house", 5, 5, hearth);
    expect(f.fireLit()).toBe(false);
    f.recordAt("house", 5, 5)!.lit = true;
    expect(f.fireLit()).toBe(true);
  });
});
