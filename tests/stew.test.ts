import { describe, expect, it } from "vitest";
import { dishKnown } from "../src/core/cooking";
import { dishById } from "../src/core/dishes";
import { newGame, type GameState } from "../src/core/save";
import {
  BEACH_RING,
  buyRing,
  RING_GOLD,
  RING_GOODS,
  ringAt,
  ringOffered,
  ringProblem,
  ringTile,
  sharesHeard,
  STEW_ITEM,
  stewTalk,
  THANKS_LINE,
} from "../src/core/stew";
import { hasFlag } from "../src/core/worldflags";
import { maps } from "../src/content/maps";

const stew = () => dishById(STEW_ITEM)!;
const askAll = (g: GameState) => {
  stewTalk(g, "rosmarin");
  for (const id of ["hattie", "odette", "walter", "cordelia"]) stewTalk(g, id);
};

describe("the Remembrance stew (note 113)", () => {
  it("has its ingredients as real items", () => {
    expect(stew().ingredients).toHaveLength(5);
    const g = newGame();
    for (const i of stew().ingredients)
      expect(g.inventory.add(i.item, i.count)).toBe(true);
  });

  it("no holder says anything before she asks", () => {
    const g = newGame();
    expect(stewTalk(g, "hattie")).toBeUndefined();
    expect(sharesHeard(g)).toBe(0);
  });

  it("teaches the recipe with the fourth share; Hester and Walter count once", () => {
    const g = newGame();
    stewTalk(g, "rosmarin");
    expect(stewTalk(g, "walter")).toBeDefined();
    expect(stewTalk(g, "hester")).toBeUndefined();
    stewTalk(g, "hattie");
    stewTalk(g, "odette");
    expect(dishKnown(g, stew())).toBe(false);
    expect(stewTalk(g, "cordelia")).toContain("all four");
    expect(dishKnown(g, stew())).toBe(true);
  });

  it("takes the stew from the hand, once", () => {
    const g = newGame();
    askAll(g);
    expect(stewTalk(g, "rosmarin")).toBeUndefined();
    expect(stewTalk(g, "rosmarin", STEW_ITEM)).toBeUndefined();
    g.inventory.add(STEW_ITEM, 1);
    expect(stewTalk(g, "rosmarin", STEW_ITEM)).toBe(THANKS_LINE);
    expect(g.inventory.count(STEW_ITEM)).toBe(0);
    expect(ringOffered(g)).toBe(true);
  });

  it("sells the beach ring once, and grows it on the farm", () => {
    const g = newGame();
    askAll(g);
    g.inventory.add(STEW_ITEM, 1);
    stewTalk(g, "rosmarin", STEW_ITEM);
    expect(ringProblem(g)).toContain("more");
    g.money = RING_GOLD + 5;
    expect(buyRing(g)).toBe(false);
    for (const r of RING_GOODS) g.inventory.add(r.item, r.count);
    expect(ringTile(g, "farm")).toBeUndefined();
    expect(buyRing(g)).toBe(true);
    expect(g.money).toBe(5);
    for (const r of RING_GOODS) expect(g.inventory.count(r.item)).toBe(0);
    expect(hasFlag(g, BEACH_RING)).toBe(true);
    expect(ringOffered(g)).toBe(false);
    const t = ringTile(g, "farm")!;
    expect(ringAt(g, "farm", t.x, t.y)).toBe(true);
    expect(ringTile(g, "delta")).toBeUndefined();
  });

  it("stands on open ground on both farms", () => {
    const g = newGame();
    g.flags = [BEACH_RING];
    for (const [type, mapId] of [
      ["standard", "farm"],
      ["woodland", "farm-woodland"],
    ] as const) {
      g.farmType = type;
      const t = ringTile(g, "farm")!;
      const map = maps.get(mapId);
      for (let dy = -1; dy <= 1; dy++)
        for (let dx = -1; dx <= 1; dx++)
          expect(map.isBlocked(t.x + dx, t.y + dy)).toBe(false);
    }
  });
});
