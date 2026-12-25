import { describe, expect, it } from "vitest";
import { newsIcon } from "../src/core/report";
import { Inventory } from "../src/core/inventory";
import { ShippingBin } from "../src/core/shipping";

describe("news icons", () => {
  it("marks weather, the smithy, money and animals, and leaves plain news bare", () => {
    expect(newsIcon("It is raining. The rain watered your crops.")).toEqual({
      weather: "rain",
    });
    expect(
      newsIcon("Your watering can is ready at the smithy in Hearthwell."),
    ).toEqual({ item: "tool:can" });
    expect(newsIcon("Someone helped you home and kept 50g.")).toBe("coin");
    expect(newsIcon("The carpenter has finished your coop.")).toEqual({
      tab: "animals",
    });
    expect(newsIcon("You slept well.")).toBeUndefined();
  });
});

describe("the goods last put in the bin", () => {
  it("is the line they joined, even an older one", () => {
    const inv = new Inventory(4);
    inv.add("parsnip", 5);
    inv.add("wood", 5);
    const bin = new ShippingBin();
    expect(bin.lastIndex()).toBe(-1);
    bin.ship(inv, "parsnip", 1);
    bin.ship(inv, "wood", 1);
    expect(bin.lastIndex()).toBe(1);
    bin.ship(inv, "parsnip", 1);
    expect(bin.lastIndex()).toBe(0);
    bin.takeBack(inv, 0, 2);
    expect(bin.lastIndex()).toBe(0);
  });

  it("is one's own, and the newest line after a load", () => {
    const inv = new Inventory(4);
    inv.add("parsnip", 5);
    inv.add("wood", 5);
    const bin = new ShippingBin();
    bin.ship(inv, "parsnip", 1);
    bin.ship(inv, "wood", 1, 1, "p2");
    expect(bin.lastIndex()).toBe(0);
    const loaded = new ShippingBin();
    loaded.load(bin.save());
    expect(loaded.lastIndex("p2")).toBe(1);
  });
});
