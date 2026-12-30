import { describe, expect, it } from "vitest";
import { eat, forage, harvest } from "../src/core/actions";
import { asPlayer } from "../src/core/asplayer";
import { dayLuck, luckFactor } from "../src/core/dayluck";
import { DISHES, dishById } from "../src/core/dishes";
import { effectWords, timeLeftText } from "../src/core/hudpanel";
import { itemById } from "../src/core/items";
import { itemTip } from "../src/core/itemtip";
import {
  MEAL_EFFECTS,
  MEAL_MINUTES,
  mealBonus,
  mealFactor,
  minutesLeft,
  syncMealHealth,
  toolEnergy,
} from "../src/core/meals";
import { mealOre } from "../src/core/mining";
import { loadPlayerInto, Players, savePlayer } from "../src/core/players";
import { deserialize, newGame, serialize } from "../src/core/save";
import { applyScreenIntent } from "../src/core/screenintents";
import { sleep } from "../src/core/sleep";

function eating(...items: string[]) {
  const g = newGame();
  g.day.energy.current = 10;
  for (const id of items) {
    g.inventory.add(id);
    expect(eat(g, id).ok).toBe(true);
  }
  return g;
}

/** Each effect's dishes, as the owner decided them (2026-12-30). */
const DECIDED: Record<string, string> = {
  tools: "hearty-omelette farmhouse-stew inn-custard hattie dilly rufus tilda",
  walk: "runners-porridge market-pie linnet toby pim fitch",
  crops: "pumpkin-soup mayo-slaw alder hester walter",
  forage: "mushroom-stew camp-scramble podge wren rundahl",
  fish: "fisher-stew rushie thalwen",
  ore: "harvest-hotpot bramwell korvi marl",
  hit: "innkeepers-roast cuthbert aldreth",
  defense: "cheese-melt maren",
  health: "healing-broth",
  luck: "honey-cake jam-tart remembrance-stew barnaby dorrie",
  "drink-walk": "herb-tea",
  "drink-tools": "honeyed-milk",
  "drink-luck": "tower-tonic",
};

describe("dish data", () => {
  it("gives each dish the decided effect, and four only energy", () => {
    const want = new Map<string, string>();
    for (const [effect, names] of Object.entries(DECIDED))
      for (const n of names.split(" "))
        want.set(dishById(n) ? n : `${n}-supper`, effect);
    for (const d of DISHES)
      expect([d.id, d.effect]).toEqual([d.id, want.get(d.id)]);
    expect(DISHES.filter((d) => !d.effect).map((d) => d.id)).toEqual([
      "fried-egg",
      "baked-potato",
      "garden-salad",
      "bread",
    ]);
    for (const d of DISHES)
      if (d.effect) expect(MEAL_EFFECTS.map((e) => e.id)).toContain(d.effect);
  });

  it("sells for at least the ingredients and a quarter, rounded to 10", () => {
    for (const d of DISHES) {
      const worth = d.ingredients.reduce(
        (s, i) => s + itemById(i.item)!.sellPrice * i.count,
        0,
      );
      expect(d.sellPrice, d.id).toBeGreaterThanOrEqual(
        Math.round((worth * 1.25) / 10) * 10,
      );
    }
    expect(dishById("fried-egg")!.sellPrice).toBe(60);
    expect(dishById("hearty-omelette")!.sellPrice).toBe(280);
    expect(dishById("cheese-melt")!.sellPrice).toBe(480);
  });

  it("has the six new supper recipes", () => {
    const recipe = (id: string) =>
      dishById(`${id}-supper`)!.ingredients.map((i) => `${i.count} ${i.item}`);
    expect(recipe("bramwell")).toEqual(["1 potato", "1 wheat"]);
    expect(recipe("korvi")).toEqual(["1 field-mushroom", "1 milk"]);
    expect(recipe("marl")).toEqual(["1 potato", "1 wild-garlic"]);
    expect(recipe("hester")).toEqual(["1 cheese", "1 wheat"]);
    expect(recipe("tilda")).toEqual(["1 field-mushroom", "1 kale"]);
    expect(recipe("toby")).toEqual(["1 apple", "1 wheat"]);
  });

  it("says the effect in the item's tip", () => {
    expect(itemTip("herb-tea").text).toContain("You walk 10% faster.");
    expect(itemTip("maren-supper").text).toContain(
      "Defense +3. Lasts 6 hours.",
    );
    expect(itemTip("bread").text).not.toContain("Lasts");
  });
});

describe("food and drink effects", () => {
  it("holds one food and one drink, and food without one changes neither", () => {
    const g = eating("honey-cake", "herb-tea", "bread");
    expect(g.meals.food?.dish).toBe("honey-cake");
    expect(g.meals.drink?.dish).toBe("herb-tea");
    g.inventory.add("cheese-melt");
    g.day.energy.current = 10;
    eat(g, "cheese-melt");
    expect(g.meals.food?.dish).toBe("cheese-melt");
    expect(g.meals.drink?.dish).toBe("herb-tea");
    expect(mealBonus(g.meals, "luck", g.day.clock)).toBe(0);
    expect(mealBonus(g.meals, "defense", g.day.clock)).toBe(3);
  });

  it("lasts six game hours", () => {
    const g = eating("fisher-stew");
    g.day.clock.advance(MEAL_MINUTES - 10);
    expect(minutesLeft(g.meals, "food", g.day.clock)).toBe(10);
    expect(mealBonus(g.meals, "fish", g.day.clock)).toBe(0.25);
    g.day.clock.advance(10);
    expect(mealBonus(g.meals, "fish", g.day.clock)).toBe(0);
  });

  it("ends with the day", () => {
    const g = eating("healing-broth");
    sleep(g, [], () => 0.5);
    expect(mealBonus(g.meals, "health", g.day.clock)).toBe(0);
    expect(g.combat.health.max).toBe(100);
    expect(g.combat.health.current).toBe(100);
  });

  it("lets a full player eat for the effect, once", () => {
    const g = newGame();
    g.inventory.add("honey-cake", 2);
    expect(eat(g, "honey-cake").ok).toBe(true);
    expect(eat(g, "honey-cake")).toEqual({ ok: false, reason: "not hungry" });
    g.day.clock.advance(10);
    expect(eat(g, "honey-cake").ok).toBe(true);
  });

  it("stacks food and drink", () => {
    const g = eating("hearty-omelette", "honeyed-milk");
    expect(toolEnergy(g.meals, 100, g.day.clock)).toBeCloseTo(63.75);
    const w = eating("market-pie", "herb-tea");
    expect(mealFactor(w.meals, "walk", w.day.clock)).toBeCloseTo(1.265);
    const l = eating("jam-tart", "tower-tonic");
    expect(mealBonus(l.meals, "luck", l.day.clock)).toBe(2);
    expect(luckFactor("drop", 1, 2)).toBeCloseTo(1 + 0.08 * (dayLuck(1) + 2));
  });

  it("adds 30 health, fills it, and takes it away when it ends", () => {
    const g = newGame();
    g.inventory.add("healing-broth");
    eat(g, "healing-broth");
    expect(g.combat.health.max).toBe(130);
    expect(g.combat.health.current).toBe(130);
    g.day.clock.advance(MEAL_MINUTES);
    syncMealHealth(g, g.day.clock);
    expect(g.combat.health.max).toBe(100);
    expect(g.combat.health.current).toBe(100);
  });

  it("lifts a harvest a grade, and gives a second forage", () => {
    const rolls = () => 0.19;
    const plain = newGame();
    const fed = eating("pumpkin-soup");
    for (const g of [plain, fed]) {
      g.farm.till(5, 5);
      g.farm.plant(5, 5, "potato", "spring");
      for (let i = 0; i < 20; i++) {
        g.farm.water(5, 5);
        g.farm.endDay("spring", 1, () => 0.99);
      }
      expect(harvest(g, 5, 5, rolls).ok).toBe(true);
    }
    expect(plain.inventory.count("potato@silver")).toBe(0);
    expect(plain.inventory.count("potato")).toBeGreaterThan(0);
    expect(fed.inventory.count("potato@silver")).toBeGreaterThan(0);

    const f = eating("mushroom-stew");
    f.forage.load([{ x: 3, y: 3, id: "dandelion" }]);
    expect(forage(f, 3, 3, () => 0.19).ok).toBe(true);
    expect(
      f.inventory
        .save()
        .reduce((n, s) => n + (s?.id.startsWith("dandelion") ? s.count : 0), 0),
    ).toBe(2);
  });

  it("gives a node one more ore, only when fed", () => {
    const plain = newGame();
    const fed = eating("harvest-hotpot");
    expect(mealOre(plain, 2, () => 0)).toBe(2);
    expect(mealOre(fed, 2, () => 0.19)).toBe(3);
    expect(mealOre(fed, 2, () => 0.2)).toBe(2);
  });
});

describe("saving effects", () => {
  it("survives a save and load, health included", () => {
    const g = eating("healing-broth", "tower-tonic");
    g.combat.health.current = 125;
    const back = deserialize(serialize(g))!;
    expect(back.meals).toEqual(g.meals);
    expect(back.combat.health.current).toBe(125);
    expect(mealBonus(back.meals, "luck", back.day.clock)).toBe(1);
  });

  it("loads a save without effects", () => {
    const raw = JSON.parse(serialize(newGame()));
    expect(raw.meals).toBeUndefined();
    expect(deserialize(JSON.stringify(raw))!.meals).toEqual({});
  });

  it("keeps a guest's own", () => {
    const g = newGame();
    const guest = g.players.add("p2", 0);
    guest.inventory.add("herb-tea");
    guest.energy.current = 10;
    expect(
      applyScreenIntent(g, "p2", { kind: "eat", item: "herb-tea" }),
    ).toBeUndefined();
    expect(guest.meals.drink?.dish).toBe("herb-tea");
    expect(g.meals).toEqual({});
    asPlayer(g, "p2", () =>
      expect(mealFactor(g.meals, "walk", g.day.clock)).toBeCloseTo(1.1),
    );
    const copy = new Players(0);
    loadPlayerInto(copy, savePlayer(guest));
    expect(copy.get("p2").meals).toEqual(guest.meals);
  });
});

describe("the badge's words", () => {
  it("tells the time left", () => {
    expect(timeLeftText(340)).toBe("5:40");
    expect(effectWords("Herb tea", "You walk 10% faster.", 60)).toBe(
      "Herb tea: You walk 10% faster.\n1 h left.",
    );
  });
});
