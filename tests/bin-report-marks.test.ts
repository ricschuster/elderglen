import { describe, expect, it } from "vitest";
import { newsCard, newsRows } from "../src/core/report";
import { Inventory } from "../src/core/inventory";
import { ShippingBin } from "../src/core/shipping";

describe("news cards", () => {
  it("gives each line a picture and a few words with its number", () => {
    expect(newsCard("It is raining. The rain watered your crops.")).toEqual({
      picture: "weather:rain",
      short: "Rain",
    });
    expect(
      newsCard("Your watering can is ready at the smithy in Hearthwell."),
    ).toEqual({ picture: "item:tool:can", short: "Watering can ready" });
    expect(
      newsCard("Someone helped you home and kept 50g for their help."),
    ).toMatchObject({ picture: "coin", short: "Help cost 50g" });
    expect(newsCard("3 crops withered when the season ended.")).toMatchObject({
      picture: "mark:withered",
      short: "3 crops withered",
    });
    expect(newsCard("2 of your animals went without hay.")).toMatchObject({
      picture: "mark:hungry",
      short: "2 animals unfed",
    });
    expect(
      newsCard('The request "Gather 4 Wild grape" ran out of time.'),
    ).toMatchObject({
      picture: "item:grape",
      short: "Wild grape request over",
    });
    expect(newsCard("Something new.").short).toBe("Something new.");
  });

  it("puts lines of one kind in one row and keeps every line", () => {
    const rows = newsRows([
      "You slept well.",
      "Achievement: Pocketful. The hatter has a new hat on sale.",
      "There is mail.",
      "Achievement: Angler. The hatter has a new hat on sale.",
    ]);
    expect(rows.map((r) => r.map((c) => c.short))).toEqual([
      ["Slept well"],
      ["Earned: Pocketful", "Earned: Angler"],
      ["New mail"],
    ]);
    expect(rows[1]![1]!.words).toMatch(/Angler/);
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
