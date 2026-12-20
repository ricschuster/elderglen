import { describe, expect, it } from "vitest";
import {
  ANIMALS_HOME_MINUTE,
  GATE_TILES,
  buildingOpen,
  buyAnimal,
  coatCount,
  coatName,
  endDay,
  gateAt,
  loadAnimals,
  passAnimalTime,
  rollCoat,
  saveAnimals,
  siteOf,
  type Animal,
} from "../src/core/animals";
import { DAY_END } from "../src/core/clock";
import { resolveAction } from "../src/core/interact";
import { LOCAL_PLAYER } from "../src/core/players";
import { newGame } from "../src/core/save";
import { sleep } from "../src/core/sleep";
import { maps } from "../src/content/maps";

const NOON = 12 * 60;

function game(n = 4, species: "chicken" | "cow" = "chicken") {
  const g = newGame();
  g.money = 1000000;
  g.animals.coopBuilt = true;
  g.animals.barnBuilt = true;
  g.animals.barnTier = 3;
  g.animals.tier = 3;
  g.weather = "sunny";
  for (let i = 0; i < n; i++) buyAnimal(g, species, `A${i}`, i % 2);
  return g;
}
const outCount = (g: ReturnType<typeof game>) =>
  g.animals.animals.filter((a) => a.outside).length;

describe("the animal gate (note 140)", () => {
  it("starts shut and shows the picture open only while the gate is open", () => {
    const g = game();
    expect(g.animals.gates).toEqual({ coop: false, barn: false });
    expect(buildingOpen(g, "coop")).toBe(false);
    g.animals.animals[0]!.outside = true;
    expect(buildingOpen(g, "coop")).toBe(false);
    g.animals.gates.coop = true;
    expect(buildingOpen(g, "coop")).toBe(true);
    g.animals.coopBuilt = false;
    expect(buildingOpen(g, "coop")).toBe(false);
  });

  it("a shut gate lets nobody out", () => {
    const g = game();
    passAnimalTime(g, 360, NOON);
    expect(outCount(g)).toBe(0);
  });

  it("walks 4 animals out over about an hour, one a step, in list order", () => {
    const g = game(4);
    g.animals.gates.coop = true;
    passAnimalTime(g, 360, 370);
    expect(outCount(g)).toBe(1);
    passAnimalTime(g, 370, 400);
    expect(outCount(g)).toBe(4);
    expect(g.animals.animals.every((a) => a.grazed && a.fed)).toBe(true);
  });

  it("walks 12 animals out two a step, all out by 7 am", () => {
    const g = game(12);
    g.animals.gates.coop = true;
    passAnimalTime(g, 360, 370);
    expect(outCount(g)).toBe(2);
    passAnimalTime(g, 370, 420);
    expect(outCount(g)).toBe(12);
  });

  it("a gate opened at noon empties the building over the next hour", () => {
    const g = game(12);
    g.animals.gates.coop = true;
    passAnimalTime(g, 360, NOON - 10);
    // Walk through the morning with the gate shut instead:
    const h = game(12);
    passAnimalTime(h, 360, NOON);
    expect(outCount(h)).toBe(0);
    h.animals.gates.coop = true;
    passAnimalTime(h, NOON, NOON + 60);
    expect(outCount(h)).toBe(12);
  });

  it("nobody walks out from 6 pm, and all are home by about 7 pm", () => {
    const g = game(12);
    g.animals.gates.coop = true;
    passAnimalTime(g, 360, 420);
    expect(outCount(g)).toBe(12);
    passAnimalTime(g, 420, ANIMALS_HOME_MINUTE - 10);
    expect(outCount(g)).toBe(12);
    passAnimalTime(g, ANIMALS_HOME_MINUTE - 10, ANIMALS_HOME_MINUTE + 60);
    expect(outCount(g)).toBe(0);
    // Still marked as grazed today.
    expect(g.animals.animals.every((a) => a.grazed)).toBe(true);
    // A gate opened after 6 pm sends no one out.
    const h = game(4);
    h.animals.gates.coop = true;
    passAnimalTime(h, 19 * 60, 22 * 60);
    expect(outCount(h)).toBe(0);
  });

  it("an animal goes out once a day, not again after it came home", () => {
    const g = game(1);
    g.animals.gates.coop = true;
    passAnimalTime(g, 360, 370);
    g.animals.animals[0]!.outside = false;
    passAnimalTime(g, 370, 600);
    expect(outCount(g)).toBe(0);
  });

  it("a shut gate with animals out leaves them out, and they sleep outside at the note 23 cost", () => {
    const g = game(2);
    g.animals.gates.coop = true;
    passAnimalTime(g, 360, 400);
    expect(outCount(g)).toBe(2);
    g.animals.gates.coop = false;
    passAnimalTime(g, 400, ANIMALS_HOME_MINUTE + 120);
    expect(outCount(g)).toBe(2);
    const a = g.animals.animals[0]!;
    a.petted = true;
    a.age = 10;
    a.lay = 5;
    const mood = a.mood;
    const news = endDay(g, () => 0);
    expect(news.outside).toBe(2);
    expect(a.product).toBeUndefined();
    expect(a.mood).toBeLessThan(mood);
  });

  it("an open gate and an early bedtime sleep in", () => {
    const g = game(4);
    g.animals.gates.coop = true;
    g.day.clock.minutes = 14 * 60;
    passAnimalTime(g, 360, 14 * 60);
    expect(outCount(g)).toBe(4);
    const r = sleep(g, [], () => 0.5);
    expect(r.animals.outside).toBe(0);
    expect(g.animals.animals.every((a) => !a.outside)).toBe(true);
    // Passing out late with a shut gate leaves them out.
    const h = game(2);
    h.animals.gates.coop = true;
    passAnimalTime(h, 360, 400);
    h.animals.gates.coop = false;
    expect(sleep(h, [], () => 0.5).animals.outside).toBe(2);
    expect(h.day.clock.minutes).toBeLessThan(DAY_END);
  });

  it("rain and winter keep them in, and rain sends them home", () => {
    const g = game(4);
    g.animals.gates.coop = true;
    g.weather = "rainy";
    passAnimalTime(g, 360, 600);
    expect(outCount(g)).toBe(0);
    g.weather = "sunny";
    g.day.clock.day = 85;
    passAnimalTime(g, 360, 600);
    expect(outCount(g)).toBe(0);
    const h = game(4);
    h.animals.gates.coop = true;
    passAnimalTime(h, 360, 420);
    expect(outCount(h)).toBe(4);
    h.weather = "rainy";
    passAnimalTime(h, 420, 440);
    expect(outCount(h)).toBeLessThan(4);
    passAnimalTime(h, 440, 520);
    expect(outCount(h)).toBe(0);
  });

  it("a pig digs a truffle through the gate", () => {
    const g = game(0);
    const pig = buyAnimal(g, "pig", "Snout")!;
    pig.age = 10;
    pig.fresh = false;
    pig.petted = true;
    pig.fed = true;
    g.animals.gates.barn = true;
    passAnimalTime(g, 360, ANIMALS_HOME_MINUTE + 60);
    expect(pig.grazed).toBe(true);
    endDay(g, () => 0);
    expect(pig.product).toBeDefined();
  });
});

describe("saving the gate", () => {
  it("saves and loads the gates, only for a built building", () => {
    const g = game(2);
    g.animals.gates.coop = true;
    const back = loadAnimals(
      JSON.parse(JSON.stringify(saveAnimals(g.animals))),
    );
    expect(back.gates).toEqual({ coop: true, barn: false });
    const raw = JSON.parse(JSON.stringify(saveAnimals(g.animals)));
    raw.barnBuilt = false;
    raw.gates = { coop: true, barn: true };
    expect(loadAnimals(raw).gates.barn).toBe(false);
  });

  it("an old save opens the gate of a building that had an animal out", () => {
    const g = game(2, "chicken");
    buyAnimal(g, "cow", "Moo");
    g.animals.animals[0]!.outside = true;
    const raw = JSON.parse(JSON.stringify(saveAnimals(g.animals)));
    delete raw.gates;
    const back = loadAnimals(raw);
    expect(back.gates).toEqual({ coop: true, barn: false });
    expect(back.animals[0]!.outside).toBe(true);
  });
});

describe("coats", () => {
  it("names only the coats of a species that has more than one", () => {
    expect(coatCount("chicken")).toBe(2);
    expect(coatCount("cow")).toBe(2);
    expect(coatCount("pig")).toBe(1);
    expect(coatName("chicken", 1)).toBe("brown");
    expect(coatName("cow", 0)).toBe("white");
    expect(coatName("pig", 0)).toBe("");
  });

  it("rolls from the random number, and takes none for one coat", () => {
    expect(rollCoat("chicken", () => 0.1)).toBe(0);
    expect(rollCoat("chicken", () => 0.9)).toBe(1);
    expect(rollCoat("chicken", () => 0.999999)).toBe(1);
    let used = 0;
    expect(
      rollCoat("goat", () => {
        used++;
        return 0.9;
      }),
    ).toBe(0);
    expect(used).toBe(0);
  });

  it("an old herd gets a stable mixed coat from the id, and a bad coat is replaced", () => {
    const g = game(4);
    const raw = JSON.parse(JSON.stringify(saveAnimals(g.animals)));
    raw.animals.forEach((a: Record<string, unknown>, i: number) => {
      if (i === 0) a.coat = 7;
      else delete a.coat;
    });
    const a = loadAnimals(raw);
    const b = loadAnimals(raw);
    expect(a.animals.map((x) => x.coat)).toEqual(b.animals.map((x) => x.coat));
    expect(a.animals.map((x) => x.coat)).toEqual(
      a.animals.map((x) => x.id % 2),
    );
    expect(new Set(a.animals.map((x) => x.coat)).size).toBe(2);
  });

  it("is kept through a save, given on buying, refused when bad, and rolled on hatching", () => {
    const g = game(0);
    const x = buyAnimal(g, "chicken", "Brownie", 1)!;
    expect(x.coat).toBe(1);
    expect(buyAnimal(g, "chicken", "Bad", 2)).toBeUndefined();
    expect(buyAnimal(g, "pig", "Bad", 1)).toBeUndefined();
    const back = loadAnimals(
      JSON.parse(JSON.stringify(saveAnimals(g.animals))),
    );
    expect(back.animals[0]!.coat).toBe(1);
    g.animals.incubator = { egg: "egg", daysLeft: 1 };
    endDay(g, () => 0.9);
    const hatched = g.animals.animals.at(-1) as Animal;
    expect(hatched.name).not.toBe("Brownie");
    expect(hatched.coat).toBe(1);
  });
});

describe("Action on the gate tiles", () => {
  const FARM = "farm";
  function act(g: ReturnType<typeof game>, x: number, y: number) {
    return resolveAction(
      g,
      LOCAL_PLAYER,
      {
        map: maps.get(FARM),
        mapId: FARM,
        ladderAt: () => false,
      } as unknown as Parameters<typeof resolveAction>[2],
      { kind: "empty" },
      { x, y },
    );
  }

  it("toggles the coop gate on its tile and says so, with who is still outside", () => {
    const g = game(2);
    const s = siteOf(g, "coop", FARM)!;
    const y = s.y + 2;
    const x = s.x + GATE_TILES.coop[0];
    expect(gateAt(g, FARM, x, y)).toBe("coop");
    expect(act(g, x, y)).toMatchObject({
      kind: "message",
      text: "The coop gate is open.",
    });
    expect(g.animals.gates.coop).toBe(true);
    passAnimalTime(g, 360, 380);
    const shut = act(g, x, y);
    expect(shut).toMatchObject({ kind: "message" });
    expect((shut as { text: string }).text).toBe(
      "The coop gate is shut. 2 are still outside.",
    );
    expect(g.animals.gates.coop).toBe(false);
  });

  it("works on each of the barn's three gate tiles, not on the people door or the roof", () => {
    const g = game(0);
    const s = siteOf(g, "barn", FARM)!;
    const y = s.y + 3;
    for (const dx of GATE_TILES.barn) {
      const before = g.animals.gates.barn;
      act(g, s.x + dx, y);
      expect(g.animals.gates.barn).toBe(!before);
    }
    const state = g.animals.gates.barn;
    expect(gateAt(g, FARM, s.x + 1, y)).toBeUndefined();
    expect(gateAt(g, FARM, s.x + 3, y - 1)).toBeUndefined();
    act(g, s.x + 1, y);
    expect(g.animals.gates.barn).toBe(state);
  });

  it("does nothing on an unbuilt site", () => {
    const g = game(0);
    g.animals.coopBuilt = false;
    const s = siteOf(g, "coop", FARM)!;
    expect(gateAt(g, FARM, s.x + 3, s.y + 2)).toBeUndefined();
    act(g, s.x + 3, s.y + 2);
    expect(g.animals.gates.coop).toBe(false);
  });
});
