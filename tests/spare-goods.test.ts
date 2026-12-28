import { describe, expect, it } from "vitest";
import { hallWants, spareGoods } from "../src/core/hallwants";
import { newGame } from "../src/core/save";

const pack = (...ids: [string, number][]) => {
  const g = newGame();
  g.inventory.load(ids.map(([id, count]) => ({ id, count })));
  return g;
};

describe("what a full backpack can spare", () => {
  it("is crops, wild goods and fish, and never tools, seeds or ore", () => {
    const g = pack(
      ["tool:axe", 1],
      ["parsnip", 3],
      ["salmon", 1],
      ["parsnip-seeds", 5],
      ["wood", 40],
      ["copper-ore", 9],
    );
    expect(spareGoods(g)).toEqual([
      { id: "parsnip", count: 3 },
      { id: "salmon", count: 1 },
    ]);
  });
  it("leaves out what the hall still asks for", () => {
    const g = pack(["dandelion", 2]);
    expect(spareGoods(g)).toHaveLength(1);
    g.guide.visit("hall");
    expect(hallWants(g, "dandelion")).toBe(true);
    expect(spareGoods(g)).toEqual([]);
  });
});
