import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import { DECK_RISE, deckGroundY, deckLift } from "../src/core/decklift";

const town = maps.getWith("hearthwell", new Set(), 0);
const r = town.regions.find((x) => x.id === "bridge-middle")!;
const west = r.x * 16;
const east = (r.x + r.w) * 16;
const north = r.y * 16;

describe("the arch bridges' deck (note 146 G14)", () => {
  it("lifts nothing at the ends and climbs by at most a pixel a step", () => {
    for (const y of [north + 8, north + 32]) {
      expect(deckLift(town, west, y)).toBe(0);
      expect(deckLift(town, east, y)).toBe(0);
      expect(deckLift(town, (west + east) / 2, y)).toBe(DECK_RISE);
      for (let x = west - 4; x < east + 4; x++)
        expect(
          Math.abs(deckLift(town, x + 1, y) - deckLift(town, x, y)),
        ).toBeLessThanOrEqual(1);
    }
  });

  it("lifts only on the deck's two walkable rows", () => {
    const mid = (west + east) / 2;
    expect(deckLift(town, mid, north)).toBe(0);
    expect(deckLift(town, mid, north + 33)).toBe(0);
    expect(deckLift(town, west - 8, north + 16)).toBe(0);
    for (let x = r.x; x < r.x + r.w; x++) {
      expect(town.isBlocked(x, r.y + 1)).toBe(false);
      expect(town.isBlocked(x, r.y + 2)).toBe(true);
    }
  });

  it("reads a click on the raised deck as the ground tile drawn there", () => {
    const mid = (west + east) / 2;
    expect(deckGroundY(town, mid, north + 8 - DECK_RISE)).toBe(north + 8);
    expect(deckGroundY(town, mid, north + 60)).toBe(north + 60);
    expect(deckGroundY(town, west - 8, north + 8)).toBe(north + 8);
  });
});
