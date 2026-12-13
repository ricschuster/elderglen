import { describe, expect, it } from "vitest";
import {
  catalogueItemOf,
  furnitureById,
  furnitureProblem,
  FURNITURE,
  carpenterStock,
  coreSet,
  isCorePiece,
  type FurnitureStyle,
} from "../src/core/furniture";
import { decorSoldBy } from "../src/core/decor";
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
  it("has no fixed seller pieces left", () => {
    expect(FURNITURE.some((f) => "seller" in f)).toBe(false);
  });

  it.each(CORNERS)("%s core set is its style's core pieces", (_s, style) => {
    const set = coreSet(style);
    expect(set.length).toBeGreaterThan(0);
    for (const f of set) {
      expect(f.style).toBe(style);
      expect(isCorePiece(f)).toBe(true);
    }
  });

  it.each(CORNERS)(
    "%s offers its core set and its coverings, then the catalogue at tier 1",
    (stock, style) => {
      const g = newGame();
      // The people's wallpaper and flooring follow the core set (note 135 ruling 3).
      const pieces = [
        ...coreSet(style).map((f) => f.id),
        ...decorSoldBy(style).map((d) => d.id),
      ];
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

  it("sells a core piece at its price and refuses another style's", () => {
    const g = newGame();
    const id = coreSet("elf")[0]!.id;
    const price = furnitureById(id)!.price;
    g.money = price - 1;
    expect(shopBuy(g, "furn-elf", id, 1)).toBe("Not enough money.");
    g.money = price + 5000;
    expect(shopBuy(g, "furn-elf", id, 1)).toBeUndefined();
    expect(g.money).toBe(5000);
    expect(g.inventory.count(id)).toBe(1);
    expect(shopBuy(g, "furn-elf", coreSet("dwarf")[0]!.id, 1)).toBe(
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

  it("the carpenter lists the Brimmer core set once", () => {
    const g = newGame();
    g.money = 1_000_000;
    for (const day of [1, 2, 30]) {
      const ids = carpenterStock(day).map((f) => f.id);
      expect(new Set(ids).size).toBe(ids.length);
      for (const f of coreSet("brimmer")) expect(ids).toContain(f.id);
    }
    const id = coreSet("brimmer")[0]!.id;
    expect(furnitureProblem(g, id)).toBeUndefined();
    expect(furnitureProblem(g, coreSet("elf")[0]!.id)).toBe(
      "The carpenter does not have that today.",
    );
  });
});
