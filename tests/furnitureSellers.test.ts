import { describe, expect, it } from "vitest";
import {
  FURNITURE,
  catalogueItemOf,
  catalogueStock,
  dailyStock,
  furnitureById,
  furnitureProblem,
  inDailyPool,
  sellerPieces,
  type FurnitureStyle,
} from "../src/core/furniture";
import { newGame } from "../src/core/save";
import { offerIds, offerPrice, shopBuy } from "../src/core/shopoffers";
import { applyRestIntent } from "../src/core/restintents";
import { LOCAL_PLAYER } from "../src/core/players";
import type { ShopStock } from "../src/core/shopoffers";

const CORNERS: [ShopStock, FurnitureStyle][] = [
  ["furn-human", "human"],
  ["furn-elf", "elf"],
  ["furn-dwarf", "dwarf"],
  ["furn-wizard", "wizard"],
];

describe("furniture sellers (note 132)", () => {
  it("has three fixed pieces for each of the five peoples", () => {
    for (const style of ["brimmer", "human", "elf", "dwarf", "wizard"] as const)
      expect(sellerPieces(style)).toHaveLength(3);
    expect(FURNITURE.filter((f) => f.seller)).toHaveLength(15);
  });

  it("keeps fixed pieces out of the daily pool and every catalogue", () => {
    for (const f of FURNITURE.filter((p) => p.seller)) {
      expect(f.catalogue).toBeUndefined();
      expect(inDailyPool(f)).toBe(false);
      for (const s of ["brimmer", "human", "elf", "dwarf", "wizard"] as const)
        expect(catalogueStock(s).some((c) => c.id === f.id)).toBe(false);
    }
    for (let day = 1; day < 60; day++)
      expect(dailyStock(day).some((f) => f.seller)).toBe(false);
  });

  it.each(CORNERS)(
    "%s offers its pieces, then the catalogue at tier 1",
    (stock, style) => {
      const g = newGame();
      const pieces = sellerPieces(style).map((f) => f.id);
      expect(offerIds(g, stock)).toEqual(pieces);
      g.houseTier = 1;
      expect(offerIds(g, stock)).toEqual([...pieces, catalogueItemOf(style)]);
      expect(offerPrice(g, stock, pieces[0]!)).toBe(
        furnitureById(pieces[0]!)!.price,
      );
    },
  );

  it.each(CORNERS)("%s drops the catalogue once owned", (stock, style) => {
    const g = newGame();
    g.houseTier = 1;
    g.money = 1_000_000;
    expect(shopBuy(g, stock, catalogueItemOf(style), 1)).toBeUndefined();
    expect(g.inventory.count(catalogueItemOf(style))).toBe(1);
    expect(offerIds(g, stock)).not.toContain(catalogueItemOf(style));
    expect(shopBuy(g, stock, catalogueItemOf(style), 1)).toBe(
      "That is not on sale here.",
    );
  });

  it("sells a fixed piece for its price and refuses without money", () => {
    const g = newGame();
    const id = sellerPieces("elf")[0]!.id;
    g.money = 100;
    expect(shopBuy(g, "furn-elf", id, 1)).toBe("Not enough money.");
    g.money = 5000;
    expect(shopBuy(g, "furn-elf", id, 1)).toBeUndefined();
    expect(g.money).toBe(5000 - furnitureById(id)!.price);
    expect(g.inventory.count(id)).toBe(1);
    expect(shopBuy(g, "furn-elf", sellerPieces("dwarf")[0]!.id, 1)).toBe(
      "That is not on sale here.",
    );
  });

  it("buying a catalogue at a corner matches buying at the carpenter", () => {
    const corner = newGame();
    const carp = newGame();
    for (const g of [corner, carp]) {
      g.houseTier = 1;
      g.money = 1_000_000;
    }
    expect(shopBuy(corner, "furn-human", "human-catalogue", 1)).toBeUndefined();
    expect(corner.money).toBe(1_000_000 - 100_000);
    expect(corner.inventory.count("human-catalogue")).toBe(1);
    // The carpenter now sells the Brimmer one only.
    expect(
      applyRestIntent(carp, LOCAL_PLAYER, {
        kind: "carp-catalogue",
        style: "human",
      } as never),
    ).toBe("bad carp-catalogue");
    expect(
      applyRestIntent(carp, LOCAL_PLAYER, {
        kind: "carp-catalogue",
        style: "brimmer",
      } as never),
    ).toBeUndefined();
    expect(carp.catalogue).toBe(true);
    expect(carp.inventory.count("furniture-catalogue")).toBe(1);
  });

  it("the carpenter sells the Brimmer fixed pieces only", () => {
    const g = newGame();
    g.money = 100_000;
    expect(furnitureProblem(g, "patchwork-settee")).toBeUndefined();
    expect(furnitureProblem(g, "oak-settle")).toBe(
      "The carpenter does not have that today.",
    );
  });
});
