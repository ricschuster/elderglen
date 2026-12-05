import { describe, expect, it } from "vitest";
import {
  adoptPet,
  endDayPet,
  fillBowl,
  petArrivesNow,
  petPet,
  pickGift,
  PET_MAX_FRIENDSHIP,
} from "../src/core/pet";
import { newGame } from "../src/core/save";
import { FORAGE } from "../src/core/forage";

function game(day = 3) {
  const g = newGame();
  g.day.clock.day = day;
  g.weather = "sunny";
  return g;
}
const adopted = () => {
  const g = game();
  adoptPet(g, "Pip");
  return g;
};

describe("pet arrival", () => {
  it("waits for day 3 and a dry morning, then only once", () => {
    const g = game(2);
    expect(petArrivesNow(g)).toBe(false);
    g.day.clock.day = 3;
    g.weather = "rainy";
    expect(petArrivesNow(g)).toBe(false);
    g.weather = "sunny";
    expect(petArrivesNow(g)).toBe(true);
    adoptPet(g, "  Pip  ");
    expect(g.pet.name).toBe("Pip");
    expect(petArrivesNow(g)).toBe(false);
  });
  it("trims names and defaults an empty one", () => {
    const g = game();
    adoptPet(g, "abcdefghijklmnopqr");
    expect(g.pet.name).toBe("abcdefghijkl");
    const h = game();
    adoptPet(h, "  ");
    expect(h.pet.name.length).toBeGreaterThan(0);
  });
});

describe("petting", () => {
  it("gives +12 once a day and caps at 1000", () => {
    const g = adopted();
    expect(petPet(g, () => 0)).toMatchObject({ first: true, gained: 12 });
    expect(petPet(g, () => 0)).toMatchObject({ first: false, gained: 0 });
    expect(g.pet.friendship).toBe(12);
    g.pet.pettedToday = false;
    g.pet.friendship = 995;
    expect(petPet(g, () => 0.9)?.gained).toBe(5);
    expect(g.pet.friendship).toBe(PET_MAX_FRIENDSHIP);
  });
  it("gifts only at 1000 on a passing roll, first petting only", () => {
    const g = adopted();
    g.pet.friendship = 999;
    expect(petPet(g, () => 0)?.gift).toBeUndefined();
    g.pet.pettedToday = false;
    expect(petPet(g, () => 0.5)?.gift).toBeUndefined();
    g.pet.pettedToday = false;
    expect(petPet(g, () => 0.1)?.gift).toBeDefined();
    expect(petPet(g, () => 0.1)?.gift).toBeUndefined();
  });
  it("picks from the kind's list, the fox from the season's forage", () => {
    expect(["clay", "wood", "hardwood"]).toContain(
      pickGift("beaver", "spring", Math.random),
    );
    const spring = FORAGE.filter((f) =>
      f.seasons.includes("spring" as never),
    ).map((f) => f.id);
    for (let i = 0; i < 40; i++)
      expect(spring).toContain(pickGift("fox", "spring", Math.random));
  });
});

describe("the night", () => {
  it("adds 6 for a filled bowl on a dry morning, then empties it", () => {
    const g = adopted();
    expect(fillBowl(g)).toBe(true);
    expect(fillBowl(g)).toBe(false);
    petPet(g, () => 0.9);
    endDayPet(g);
    expect(g.pet.friendship).toBe(18);
    expect(g.pet.bowlFull).toBe(false);
    expect(g.pet.pettedToday).toBe(false);
  });
  it("adds nothing before a rainy morning, and rain fills the bowl", () => {
    const g = adopted();
    fillBowl(g);
    g.weather = "rainy";
    endDayPet(g);
    expect(g.pet.friendship).toBe(0);
    expect(g.pet.bowlFull).toBe(true);
  });
  it("never loses friendship for neglect", () => {
    const g = adopted();
    g.pet.friendship = 300;
    for (let i = 0; i < 5; i++) endDayPet(g);
    expect(g.pet.friendship).toBe(300);
  });
});
