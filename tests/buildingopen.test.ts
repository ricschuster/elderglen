import { describe, expect, it } from "vitest";
import { buildingOpen, buyAnimal, FOOTPRINTS } from "../src/core/animals";
import { newGame } from "../src/core/save";

describe("gates and hatches open by day (note 137 ruling 5)", () => {
  it("shows a building open only while its gate is open, whoever is out", () => {
    const g = newGame();
    g.animals.coopBuilt = true;
    g.animals.barnBuilt = true;
    g.money = 100000;
    const hen = buyAnimal(g, "chicken", "Hen")!;
    buyAnimal(g, "cow", "Cow");
    expect(buildingOpen(g, "coop")).toBe(false);
    hen.outside = true;
    expect(buildingOpen(g, "coop")).toBe(false);
    g.animals.gates.coop = true;
    expect(buildingOpen(g, "coop")).toBe(true);
    expect(buildingOpen(g, "barn")).toBe(false);
    g.animals.gates.barn = true;
    expect(buildingOpen(g, "barn")).toBe(true);
  });

  it("puts the barn's people door on its second tile", () => {
    expect(FOOTPRINTS.barn.doorX).toBe(1);
  });
});
