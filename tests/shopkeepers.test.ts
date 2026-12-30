import { describe, expect, it } from "vitest";
import data from "../src/content/shop-keepers.json";
import { servedBy } from "../src/core/goals";
import { itemById } from "../src/core/items";
import { newGame } from "../src/core/save";
import {
  COUNTER_KEEPERS,
  keeperShown,
  shortWords,
  type CounterId,
} from "../src/core/shopkeepers";
import { SHOP_STOCKS } from "../src/core/shopoffers";
import { SHOPS, villagerById } from "../src/core/villagers";
import { setFlag } from "../src/core/worldflags";

const IDS = Object.keys(data.counters) as CounterId[];

/** Lines a greeting takes in the box, about 22 letters wide. */
function lines(text: string): number {
  let n = 1;
  let at = 0;
  for (const word of text.split(" ")) {
    if (at > 0 && at + 1 + word.length > 22) {
      n++;
      at = word.length;
    } else at += (at > 0 ? 1 : 0) + word.length;
  }
  return n;
}

describe("shop keepers (note 153)", () => {
  it("has a keeper or a stall picture for every counter of the shop screen", () => {
    for (const id of ["store", ...SHOP_STOCKS]) expect(IDS).toContain(id);
    for (const id of IDS) {
      const k = COUNTER_KEEPERS[id]!;
      if (k.villager) expect(villagerById(k.villager), id).toBeDefined();
      expect(itemById(k.item), `${id} ${k.item}`).toBeDefined();
    }
  });

  it("names the keepers the shop hours name", () => {
    const at = { store: "store", fisher: "delta-fisher", pin: "beach-stall" };
    for (const [id, shop] of Object.entries({
      ...at,
      smithy: "smithy",
      forge: "forge",
      "farm-supplies": "farmstead",
    }))
      expect(COUNTER_KEEPERS[id]!.villager).toBe(
        SHOPS.find((s) => s.id === shop)?.keeper,
      );
  });

  it("greets in lines that fit the box, with no em dash", () => {
    for (const id of IDS) {
      const { greetings } = COUNTER_KEEPERS[id]!;
      expect(greetings.length, id).toBeGreaterThanOrEqual(2);
      for (const g of greetings) {
        expect(lines(g), g).toBeLessThanOrEqual(4);
        expect(g).not.toMatch(/\u2014/);
      }
    }
  });

  it("shows an unmet keeper's portrait, with the trade for a name", () => {
    expect(keeperShown(newGame(), "herb")).toMatchObject({
      name: "Herb seller",
      portrait: "rundahl",
      named: false,
    });
  });

  it("names a keeper the player has met or been served by", () => {
    const g = newGame();
    g.friendship.meet("rundahl");
    // The valley's name for him, not his own.
    expect(keeperShown(g, "herb")).toMatchObject({
      name: "Old Greencoat",
      portrait: "rundahl",
      named: true,
    });
    setFlag(g, servedBy("bramwell"));
    expect(keeperShown(g, "smithy")).toMatchObject({
      portrait: "bramwell",
      named: true,
    });
  });

  it("gives a nameless stall its own picture, not a portrait", () => {
    const shown = keeperShown(newGame(), "trader");
    expect(shown).toMatchObject({ name: "Road trader", named: false });
    expect(shown.portrait).toBeUndefined();
  });

  it("shows the person at every counter that has one, else a stall picture", () => {
    const g = newGame();
    for (const id of IDS) {
      const k = COUNTER_KEEPERS[id]!;
      expect(keeperShown(g, id).portrait, id).toBe(k.villager);
      if (!k.villager) {
        expect(k.picture, id).toBeDefined();
        expect(k.crop, id).toHaveLength(3);
      }
    }
  });

  it("turns the greeting by the day", () => {
    const g = newGame();
    const first = keeperShown(g, "store").greeting;
    g.day.clock.day += 1;
    expect(keeperShown(g, "store").greeting).not.toBe(first);
  });
});

describe("what a price lacks", () => {
  it("counts the coin and the goods", () => {
    const g = newGame();
    g.money = 100;
    expect(shortWords(g, 100)).toBeUndefined();
    expect(shortWords(g, 130)).toBe("30g short");
    const bars = [{ id: "copper-bar", n: 5 }];
    expect(shortWords(g, 2000, bars)).toBe("5 copper bars, 1900g short");
    g.inventory.add("copper-bar", 4);
    expect(shortWords(g, 0, bars)).toBe("1 copper bar short");
    expect(shortWords(g, 0, [{ id: "wood", n: 50 }])).toMatch(
      /^50 wood short$/,
    );
  });
});
