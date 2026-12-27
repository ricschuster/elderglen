import { describe, expect, it } from "vitest";
import { nearestReach } from "../src/core/pathing";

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
