// Buildings, cabins and ponds keep off each other and each other's doors (notes 60, 93, 110).
import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import { cabinBlockers } from "../src/core/cabinmove";
import {
  cabinDoorTile,
  newCabinBook,
  cabinMailboxTile,
} from "../src/core/cabins";
import { addCabin, setBuildingTier } from "../src/core/debug";
import { pondBlockers, pondProblem } from "../src/core/pond";
import {
  doorAt,
  placedFootprint,
  placementBlockers,
} from "../src/core/placement";
import { newGame } from "../src/core/save";

const ID = "farm";
const map = maps.get(ID);
const whys = (found: { why: string }[]) => found.map((f) => f.why).join("; ");

describe("buildings, cabins and ponds", () => {
  it("keeps a cabin off the tile in front of every building door", () => {
    const g = newGame();
    g.cabins = newCabinBook("converted");
    for (const b of ["coop", "barn", "stable"] as const) {
      expect(setBuildingTier(g, b, 1)).toBeUndefined();
      const r = placedFootprint(g, b, ID)!;
      const door = doorAt(b, r.x, r.y);
      const found = cabinBlockers(g, map, ID, -1, door.x, door.y + 1);
      expect(whys(found)).toContain(`the door of your ${b}`);
    }
  });

  it("keeps a building and a pond off a cabin, its door and its mailbox", () => {
    const g = newGame();
    expect(addCabin(g, "log")).toBeUndefined();
    const c = g.cabins!.cabins[0]!;
    const d = cabinDoorTile(c);
    const m = cabinMailboxTile(c);
    for (const b of ["coop", "barn", "stable", "greenhouse"] as const) {
      expect(whys(placementBlockers(g, map, ID, b, c.x, c.y))).toContain(
        "a cabin",
      );
      for (const t of [{ x: d.x, y: d.y + 1 }, m])
        expect(whys(placementBlockers(g, map, ID, b, t.x, t.y))).toContain(
          "a cabin's door or mailbox",
        );
    }
    expect(whys(pondBlockers(g, map, ID, c.x, c.y))).toContain("a cabin");
    expect(pondProblem(g, map, ID, c.x, c.y)).toMatch(/cabin/);
  });

  it("keeps a pond off the tile in front of the coop door", () => {
    const g = newGame();
    setBuildingTier(g, "coop", 1);
    const r = placedFootprint(g, "coop", ID)!;
    const door = doorAt("coop", r.x, r.y);
    expect(whys(pondBlockers(g, map, ID, door.x, door.y + 1))).toContain(
      "the door of your coop",
    );
  });
});
