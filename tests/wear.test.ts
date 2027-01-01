import { describe, expect, it } from "vitest";
import {
  ACHIEVEMENTS,
  buyHat,
  hatsOnSale,
  lostHats,
} from "../src/core/achievements";
import { clearWear, giveAllWear, wearNow } from "../src/core/debugedit";
import { giftable } from "../src/core/giftable";
import { HATS, isWearItem, wearId, wearParts } from "../src/core/hats";
import { Inventory } from "../src/core/inventory";
import { itemById } from "../src/core/items";
import { itemTip } from "../src/core/itemtip";
import { openLetter } from "../src/core/mail";
import { canTrash, needsTrashConfirm } from "../src/core/packmenu";
import { applyScreenIntent } from "../src/core/screenintents";
import { deserialize, newGame, serialize } from "../src/core/save";
import type { GameState } from "../src/core/save";
import { giveHatOnce, giveWear, hasWear, noteCarried } from "../src/core/wear";

const HAT = "hat:straw-boater";
const RED = "shirt:plain-shirt#0.800.900";
const BLUE = "shirt:plain-shirt#220.800.900";
const equip = (g: GameState, what: object) =>
  applyScreenIntent(g, "p1", { kind: "equip", ...what } as never);
const fill = (g: GameState) => {
  for (let n = 0; g.inventory.add(`filler-${n}`); n++);
};

describe("hats and clothes as items (note 169)", () => {
  it("carries the dye in the id, one id to a look", () => {
    expect(wearId("shirt", "plain-shirt", { h: 220, s: 0.8, v: 0.9 })).toBe(
      BLUE,
    );
    expect(wearParts(BLUE)).toEqual({
      kind: "shirt",
      id: "plain-shirt",
      tint: { h: 220, s: 0.8, v: 0.9 },
    });
    for (const bad of [
      "hat:nope",
      "shirt:straw-boater",
      `${HAT}#1.2`,
      `${HAT}#007.1.1`,
      `${HAT}#900.1.1`,
      "wool",
    ])
      expect(isWearItem(bad), bad).toBe(false);
  });

  it("has a name and a tip, cannot be sold or given away, and asks before the bin", () => {
    for (const id of [HAT, RED, "pants:work-trousers"]) {
      const def = itemById(id)!;
      expect(def.sellPrice, id).toBe(0);
      expect(def.keep, id).toBe(true);
      expect(giftable(id), id).toBe(false);
      if (canTrash(id)) expect(needsTrashConfirm(id, 1), id).toBe(true);
    }
    expect(itemById(RED)!.name).toBe("Dyed plain shirt");
    expect(JSON.stringify(itemTip("pants:work-trousers", 0))).toContain(
      "Trousers",
    );
  });

  it("takes a slot each, duplicates and all", () => {
    const inv = new Inventory(3);
    expect(inv.add(HAT, 2)).toBe(true);
    expect(inv.slot(0)).toEqual({ id: HAT, count: 1 });
    expect(inv.slot(1)).toEqual({ id: HAT, count: 1 });
    expect(inv.room(HAT)).toBe(1);
    expect(inv.add(HAT, 2)).toBe(false);
  });

  it("wears from a full pack, the old one taking its slot, and refuses to take off", () => {
    const g = newGame();
    g.inventory.add(RED);
    g.inventory.add(BLUE);
    fill(g);
    expect(equip(g, { id: RED })).toBeUndefined();
    g.inventory.add("one-more");
    expect(equip(g, { id: BLUE, slot: "hat" })).toMatch(/cannot be worn/);
    expect(equip(g, { id: BLUE, slot: "shirt" })).toBeUndefined();
    expect(g.wardrobe.wornItem("shirt")).toBe(BLUE);
    expect([g.inventory.count(RED), g.inventory.count(BLUE)]).toEqual([1, 0]);
    expect(equip(g, { slot: "shirt" })).toBe("The pack is full.");
    expect(g.wardrobe.wornItem("shirt")).toBe(BLUE);
    g.inventory.remove("one-more");
    expect(equip(g, { slot: "shirt" })).toBeUndefined();
    expect(g.inventory.count(BLUE)).toBe(1);
    expect(equip(g, { id: HAT })).toBe("You do not have that.");
    expect(equip(g, { id: BLUE, from: 1.5 })).toBe("bad equip");
  });

  it("gives a once-only hat once, even when it was lost", () => {
    const g = newGame();
    expect(giveHatOnce(g, "straw-boater")).toBe(true);
    g.inventory.remove(HAT);
    expect(giveHatOnce(g, "straw-boater")).toBe(false);
    expect(g.wardrobe.has("straw-boater")).toBe(true);
    expect(hasWear(g, "hat", "straw-boater")).toBe(false);
  });

  it("posts a prize when the pack is full, through a save, and hands it over once", () => {
    const g = newGame();
    fill(g);
    expect(giveWear(g, HAT)).toBe("post");
    expect(giveWear(g, RED)).toBe("post");
    expect(hasWear(g, "hat", "straw-boater")).toBe(true);
    const back = deserialize(serialize(g))!;
    back.mail.deliver(back.day.clock.day + 1);
    const pending = openLetter(back, "wear-gift-1");
    expect(pending.ok && pending.pending).toBe(true);
    back.inventory.remove("filler-0");
    openLetter(back, "wear-gift-1");
    expect(openLetter(back, "wear-gift-1")).toBeDefined();
    expect(back.inventory.count(HAT)).toBe(1);
  });

  it("sells a lost hat again at the hatter, and not one put away", () => {
    const g = newGame();
    const a = ACHIEVEMENTS.find((x) => x.hat)!;
    const item = `hat:${a.hat!.id}`;
    g.achievements.award(a.id);
    g.money = 1e6;
    expect(buyHat(g, a.hat!.id)).toBeUndefined();
    expect(hatsOnSale(g)).toEqual([]);
    g.inventory.remove(item);
    expect(hatsOnSale(g)).toHaveLength(1);
    fill(g);
    const money = g.money;
    expect(buyHat(g, a.hat!.id)).toBe("Your pack is full.");
    expect(g.money).toBe(money);
    g.wardrobe.note("hat:parade-ribbon");
    expect(lostHats(g).map((h) => h.id)).toEqual(["parade-ribbon"]);
  });

  it("knows by morning what was picked up, and the debug menu gives and forgets all", () => {
    const g = newGame();
    g.inventory.add(HAT);
    noteCarried(g);
    expect(g.wardrobe.has("straw-boater")).toBe(true);
    expect(giveAllWear(g, "hat")).toBe(HATS.length);
    expect(wearNow(g, "hat", "wool-beret")).toBe(true);
    clearWear(g, "hat");
    expect(g.wardrobe.list()).toEqual([]);
    expect(hasWear(g, "hat", "straw-boater")).toBe(false);
  });
});
