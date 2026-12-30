// Two things that stopped a long game on the way to the Last Seat (note 143 F1).
import { describe, expect, it } from "vitest";
import { canCook, cook } from "../src/core/cooking";
import { craft } from "../src/core/crafting";
import { BUNDLES, Hall } from "../src/core/bundles";
import { dishById } from "../src/core/dishes";
import { Inventory } from "../src/core/inventory";
import { startGame } from "../src/core/toolbar";

describe("goods of any quality", () => {
  it("cooks with silver and gold ingredients, the lowest first", () => {
    const g = startGame();
    g.houseTier = 1;
    g.inventory.add("egg@gold", 1);
    g.inventory.add("egg@silver", 1);
    expect(canCook(g, dishById("fried-egg")!)).toBe(true);
    expect(cook(g, "fried-egg")).toBeUndefined();
    expect(g.inventory.count("egg@silver")).toBe(0);
    expect(g.inventory.count("egg@gold")).toBe(1);
    expect(g.inventory.count("fried-egg")).toBe(1);
  });

  it("crafts with them too", () => {
    const g = startGame();
    g.inventory.add("wood@silver", 10);
    g.inventory.add("stone", 5);
    expect(craft(g, "campfire")).toBeUndefined();
    expect(g.inventory.countAny("wood")).toBe(0);
  });
});

describe("a bundle's prize and a full pack", () => {
  it("refuses the last hand-in until the prize fits", () => {
    const def = BUNDLES.find((b) => b.id === "woodland")!;
    const hall = new Hall([def], { woodland: { wood: 50, stone: 50 } });
    // Two prizes wait on the last fiber: the kiln and the carved owl.
    const inv = new Inventory(3, 3);
    inv.add("fiber", 40);
    inv.add("parsnip", 1);
    inv.add("leek", 1);
    for (let i = 0; i < 29; i++)
      hall.handIn(inv, { money: 0 }, "woodland", "fiber");
    expect(hall.problem(inv, "woodland", "fiber")).toMatch(/Make room/);
    inv.remove("parsnip");
    expect(hall.problem(inv, "woodland", "fiber")).toMatch(/Make room/);
    inv.remove("leek");
    expect(hall.handIn(inv, { money: 0 }, "woodland", "fiber")).toBe(
      "completed",
    );
    expect(inv.count("charcoal-kiln")).toBe(1);
  });
});
