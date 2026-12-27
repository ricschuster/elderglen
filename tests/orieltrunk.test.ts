import { describe, expect, it } from "vitest";
import { ORIEL_TRUNK } from "../src/core/furniture";
import {
  giveTrunk,
  openTrunk,
  trunkClosed,
  TRUNK_SEEDS,
} from "../src/core/orieltrunk";
import { deserialize, newGame, serialize } from "../src/core/save";
import { MIXED_SEED } from "../src/core/weeds";

const trunks = (g: ReturnType<typeof newGame>) =>
  g.furniture.save().placed.filter((p) => p.id === ORIEL_TRUNK).length +
  g.furniture.stash.filter((id) => id === ORIEL_TRUNK).length;

describe("Oriel's trunk of odd seeds (note 148)", () => {
  it("stands in a new farmhouse and gives its seeds once", () => {
    const g = newGame();
    expect(g.furniture.has(ORIEL_TRUNK)).toBe(true);
    expect(openTrunk(g)).toBe(true);
    expect(g.inventory.count(MIXED_SEED)).toBe(TRUNK_SEEDS);
    expect(openTrunk(g)).toBe(false);
    expect(g.inventory.count(MIXED_SEED)).toBe(TRUNK_SEEDS);
  });

  it("stays shut when the pack is full", () => {
    const g = newGame();
    g.inventory.room = () => 0;
    expect(openTrunk(g)).toBe(false);
    expect(trunkClosed(g)).toBe(true);
  });

  it("comes to an older farm once, and not again after a save", () => {
    const g = newGame();
    const { x, y } = g.furniture
      .save()
      .placed.find((p) => p.id === ORIEL_TRUNK)!;
    g.furniture.remove("house", x, y);
    g.flags = [];
    giveTrunk(g);
    giveTrunk(g);
    expect(trunks(g)).toBe(1);
    openTrunk(g);
    const back = deserialize(serialize(g))!;
    expect(trunks(back)).toBe(1);
    expect(trunkClosed(back)).toBe(false);
  });
});
