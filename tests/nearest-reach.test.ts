import { describe, expect, it } from "vitest";
import { nearestBank, nearestReach } from "../src/core/pathing";

/** A 12 by 9 field with a river three tiles wide at x = 5 to 7, bridged on the bottom row or not at all. */
const field = (bridge: boolean) => ({
  width: 12,
  height: 9,
  blocked: (x: number, y: number) => x >= 5 && x <= 7 && !(bridge && y === 8),
});

describe("the nearest tile to one that cannot be reached", () => {
  it("is the bank on this side of the river", () => {
    const from = { x: 1, y: 3 };
    expect(nearestReach(field(false), from, { x: 6, y: 3 })).toEqual({
      x: 4,
      y: 3,
    });
    expect(nearestReach(field(false), from, { x: 10, y: 3 })).toEqual({
      x: 4,
      y: 3,
    });
  });
  it("does not go the long way round for a tile's gain", () => {
    expect(nearestReach(field(true), { x: 3, y: 0 }, { x: 7, y: 0 })).toEqual({
      x: 4,
      y: 0,
    });
  });
  it("is nothing when the walker stands there already", () => {
    expect(
      nearestReach(field(false), { x: 4, y: 3 }, { x: 6, y: 3 }),
    ).toBeUndefined();
  });
});

describe("the bank to fish from when water far out is tapped", () => {
  // A shore aslant: water from x = 8 on the top row, one tile further on each row down, behind a blocked rim on row 3.
  const isWater = (x: number, y: number) => x >= 8 + y;
  const g = {
    width: 20,
    height: 8,
    blocked: (x: number, y: number) => isWater(x, y) || (y === 3 && x === 10),
  };
  it("is found where the nearest tile itself touches no water", () => {
    const from = { x: 9, y: 3 };
    const bank = nearestBank(g, from, { x: 15, y: 3 }, isWater)!;
    expect(g.blocked(bank.at.x, bank.at.y)).toBe(false);
    expect(isWater(bank.water.x, bank.water.y)).toBe(true);
    expect(
      Math.abs(bank.at.x - bank.water.x) + Math.abs(bank.at.y - bank.water.y),
    ).toBe(1);
  });
  it("is the walker's own tile when that is the nearest", () => {
    const from = { x: 8, y: 1 };
    expect(nearestBank(g, from, { x: 9, y: 1 }, isWater)).toEqual({
      at: from,
      water: { x: 9, y: 1 },
    });
  });
  it("is nothing where no water can be walked to", () => {
    expect(
      nearestBank(g, { x: 1, y: 1 }, { x: 15, y: 3 }, () => false),
    ).toBeUndefined();
  });
});
