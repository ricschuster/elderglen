import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import {
  benchSize,
  heaterBlocks,
  roomBuilding,
  roomFoot,
  roomKindAt,
  roomPress,
  roomTip,
} from "../src/core/animal-room";
import {
  type Animal,
  endDay,
  loadAnimals,
  mealOf,
  saveAnimals,
  type Species,
} from "../src/core/animals";
import { withQuality } from "../src/core/quality";
import { newGame, type GameState } from "../src/core/save";

const GOLD_EGG = withQuality("egg", "gold");
const inside = (id: string, tier = 0) => maps.getWith(id, new Set(), tier);

function game(tier = 1): GameState {
  const g = newGame();
  Object.assign(g.animals, { coopBuilt: true, barnBuilt: true, tier });
  return g;
}

let id = 1;
function add(g: GameState, over: Partial<Animal> = {}, species = "chicken") {
  g.animals.animals.push({
    id: id++,
    species: species as Species,
    name: "Pip",
    age: 9,
    friendship: 0,
    mood: 128,
    fed: false,
    petted: false,
    outside: false,
    coat: 0,
    fresh: false,
    lay: 0,
    grazed: false,
    ...over,
  });
}

describe("the things in the coop and barn (note 167)", () => {
  it("finds each thing on its tile, and by its picture up the wall", () => {
    const g = game(2);
    g.animals.silo = true;
    const map = inside("coop", 1);
    const kind = (x: number, y: number) => roomKindAt(g, map, "coop", x, y);
    expect([kind(3, 2), kind(6, 2), kind(7, 2), kind(12, 2)]).toEqual([
      "bench",
      "bench",
      "hopper",
      "incubator",
    ]);
    expect(kind(4, 4)).toBeUndefined();
    expect(roomFoot(g, map, "coop", 12, 1)).toEqual({ x: 12, y: 2 });
    expect(roomFoot(g, map, "coop", 7, 0)).toEqual({ x: 7, y: 2 });
    g.animals.silo = false;
    g.animals.tier = 1;
    expect([kind(7, 2), kind(12, 2)]).toEqual([undefined, undefined]);
    expect(roomKindAt(g, inside("barn"), "barn", 3, 2)).toBe("bench");
    expect(roomBuilding("farm")).toBeUndefined();
  });

  it("changes nothing until it is run", () => {
    const g = game();
    add(g);
    add(g);
    g.inventory.add("hay", 1);
    const at = (held?: string) =>
      roomPress(g, inside("coop"), "coop", 3, 2, held)!;
    expect(at().words).toBe("Put out hay");
    expect(at().line).toBe("1 of 4 hay on the bench. 1 still hungry.");
    expect(g.inventory.count("hay")).toBe(1);
    at().run!();
    expect(g.animals.bench.coop).toBe(1);
    expect(g.animals.animals.map((a) => mealOf(g, a))).toEqual([
      "waiting",
      "hungry",
    ]);
    expect(at().run).toBeUndefined();
    expect(at().line).toMatch(/Out of hay/);
  });

  it("takes the goods from the bench, or feeds first with hay in hand", () => {
    const g = game();
    add(g, { product: "normal" });
    g.inventory.add("hay", 1);
    const at = (x: number, held?: string) =>
      roomPress(g, inside("coop"), "coop", x, 2, held)!;
    expect(at(3).words).toBe("Take the egg");
    expect(at(4).words).toBe("Put out hay");
    expect(at(3, "hay").words).toBe("Put out hay");
    at(3, "hay").run!();
    expect(g.inventory.count("hay")).toBe(0);
    // No hay is left: any place gives what waits.
    at(6).run!();
    expect(g.inventory.count("egg")).toBe(1);
  });

  it("lays one hay a press until the bench is full, more than the animals need", () => {
    const g = game();
    add(g);
    g.inventory.add("hay", 9);
    const press = () => roomPress(g, inside("coop"), "coop", 4, 2, "hay")!;
    for (let n = 1; n <= 4; n++) {
      press().run!();
      expect([g.animals.bench.coop, g.inventory.count("hay")]).toEqual([
        n,
        9 - n,
      ]);
    }
    expect(press().run).toBeUndefined();
    expect(press().line).toBe("The bench is full of hay.");
    // One is eaten in the night, and the rest stays, in the save too.
    endDay(g, () => 0);
    expect(g.animals.bench.coop).toBe(3);
    expect(loadAnimals(saveAnimals(g.animals)).bench.coop).toBe(3);
  });

  it("holds one for each place of the barn, and for each animal of a big coop", () => {
    const g = game(2);
    g.animals.barnBuilt = true;
    expect(benchSize(g, inside("barn"), "barn")).toBe(6);
    expect(benchSize(g, inside("coop", 1), "coop")).toBe(8);
  });

  it("feeds an animal that was out by day and is in at night, not one left outside", () => {
    const g = game();
    add(g, { outside: true });
    add(g);
    g.inventory.add("hay", 2);
    const press = () => roomPress(g, inside("coop"), "coop", 4, 2, "hay")!;
    press().run!();
    press().run!();
    expect(endDay(g, () => 0).unfed).toBe(1);
    expect(g.animals.bench.coop).toBe(1);
  });

  it("takes the very egg that is held", () => {
    const g = game(2);
    g.inventory.add("egg", 1);
    g.inventory.add(GOLD_EGG, 1);
    const at = (held?: string) =>
      roomPress(g, inside("coop", 1), "coop", 12, 2, held)!;
    expect(at().run).toBeUndefined();
    at(GOLD_EGG).run!();
    expect(g.inventory.count("egg")).toBe(1);
    expect(g.inventory.count(GOLD_EGG)).toBe(0);
    expect(roomTip(g, inside("coop", 1), "coop", 12, 1)?.text).toMatch(
      /6 nights left/,
    );
  });

  it("puts the heater on free floor only, and keeps its place", () => {
    const g = game();
    g.inventory.add("coop-heater", 1);
    const map = inside("coop");
    const at = (x: number, y: number, held?: string) =>
      roomPress(g, map, "coop", x, y, held);
    expect(at(5, 5)).toBeUndefined();
    // The doorway.
    expect(at(1, 6, "coop-heater")?.run).toBeUndefined();
    at(5, 5, "coop-heater")!.run!();
    expect(heaterBlocks(g, "coop", 5, 5)).toBe(true);
    expect(loadAnimals(saveAnimals(g.animals)).heaterSpots.coop).toEqual({
      x: 5,
      y: 5,
    });
    expect(at(5, 5)?.words).toBe("Pick up the heater");
    at(5, 5)!.run!();
    expect(g.inventory.count("coop-heater")).toBe(1);
    // The gap into the barn's stall is not closed off.
    const stall = roomPress(g, inside("barn"), "barn", 4, 10, "coop-heater");
    expect(stall?.line).toMatch(/block the way/);
  });

  it("stands an older save's heater in the corner", () => {
    const g = game();
    const raw = { ...saveAnimals(g.animals), heaters: { coop: true } };
    delete (raw as Record<string, unknown>).heaterSpots;
    g.animals = loadAnimals(raw);
    expect(heaterBlocks(g, "coop", 9, 6)).toBe(true);
  });
});
