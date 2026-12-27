import { describe, expect, it } from "vitest";
import { newGame } from "../src/core/save";
import { quietVillage } from "../src/core/townfolk";

describe("the village in the early morning (note 148)", () => {
  it("says when people come out while nobody is about", () => {
    expect(quietVillage(newGame(), 29, 7.5 * 60)).toMatch(/from about 9:00 am/);
  });

  it("says nothing once they are out, nor in the afternoon", () => {
    expect(quietVillage(newGame(), 29, 9.5 * 60)).toBeUndefined();
    expect(quietVillage(newGame(), 29, 20 * 60)).toBeUndefined();
  });
});
