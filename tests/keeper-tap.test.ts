import { describe, expect, it } from "vitest";
import { KEEPER_REACH, keeperUnder } from "../src/core/counters";

const keeper = { x: 104, top: 100 };

describe("a tap just over a keeper's head", () => {
  it("means the keeper, up to about a tile over", () => {
    for (const y of [99, 89, 100 - KEEPER_REACH])
      expect(keeperUnder([keeper], { x: 104, y })).toBe(keeper);
  });

  it("does not reach higher, lower or to the side", () => {
    for (const tap of [
      { x: 104, y: 100 - KEEPER_REACH - 1 },
      { x: 104, y: 100 },
      { x: 113, y: 90 },
    ])
      expect(keeperUnder([keeper], tap)).toBeUndefined();
  });

  it("takes the nearer of two", () => {
    const other = { x: 116, top: 100 };
    expect(keeperUnder([keeper, other], { x: 111, y: 90 })).toBe(other);
  });
});
