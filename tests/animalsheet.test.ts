import { describe, expect, it } from "vitest";
import {
  GROW_DAYS,
  animalSheet,
  buyAnimal,
  collect,
  endDay,
  feedAll,
  pet,
} from "../src/core/animals";
import { deserialize, newGame, serialize } from "../src/core/save";

function sheepGame() {
  const g = newGame();
  g.animals.barnBuilt = true;
  g.animals.barnTier = 3;
  g.money = 100000;
  const a = buyAnimal(g, "sheep", "Fleece")!;
  a.age = GROW_DAYS;
  a.mood = 200;
  a.fresh = false;
  return { g, a };
}

describe("animalSheet (note 140 A4a)", () => {
  it("shows the young below GROW_DAYS", () => {
    expect(animalSheet({ species: "cow", age: GROW_DAYS - 1 })).toBe(
      "cow-young",
    );
    expect(animalSheet({ species: "cow", age: GROW_DAYS })).toBe("cow");
    expect(animalSheet({ species: "sheep", age: 0, shorn: true })).toBe(
      "sheep-young",
    );
  });

  it("shows a shorn sheep only for a grown sheep", () => {
    expect(animalSheet({ species: "sheep", age: GROW_DAYS })).toBe("sheep");
    expect(animalSheet({ species: "sheep", age: GROW_DAYS, shorn: true })).toBe(
      "sheep-shorn",
    );
    expect(animalSheet({ species: "pig", age: GROW_DAYS, shorn: true })).toBe(
      "pig",
    );
  });

  it("a grown sheep that never grew wool is not shorn, taking wool shears it, new wool restores it", () => {
    const { g, a } = sheepGame();
    expect(animalSheet(a)).toBe("sheep");
    a.product = "normal";
    expect(animalSheet(a)).toBe("sheep");
    expect("item" in collect(g, a.id)).toBe(true);
    expect(a.shorn).toBe(true);
    expect(animalSheet(a)).toBe("sheep-shorn");
    const back = deserialize(serialize(g))!;
    expect(animalSheet(back.animals.animals[0]!)).toBe("sheep-shorn");
    a.lay = 99;
    for (let i = 0; i < 6 && a.product === undefined; i++) {
      g.inventory.add("hay", 5);
      feedAll(g);
      pet(g, a.id);
      endDay(g, () => 0);
    }
    expect(a.product).toBeDefined();
    expect(animalSheet(a)).toBe("sheep");
  });
});
