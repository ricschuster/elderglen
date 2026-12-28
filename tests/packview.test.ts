import { describe, expect, it } from "vitest";
import { packStep, sellCount } from "../src/core/packview";

describe("selling from the backpack grid", () => {
  it("sells one, or the whole stack", () => {
    expect(sellCount(9, false, false, false)).toBe(1);
    expect(sellCount(9, true, false, false)).toBe(9);
  });

  it("gives one first when the hall wants the good, then the rest", () => {
    expect(sellCount(9, true, true, false)).toBe(1);
    expect(sellCount(8, true, true, true)).toBe(8);
    expect(sellCount(1, true, true, false)).toBe(1);
  });
});

describe("the backpack cursor", () => {
  it("leaves the grid upward and to the left of the first slot", () => {
    expect(packStep(3, 0, -1, 12, 24)).toBe("out");
    expect(packStep(0, -1, 0, 12, 24)).toBe("out");
  });

  it("moves inside the grid", () => {
    expect(packStep(3, 0, 1, 12, 24)).toBe(15);
    expect(packStep(12, 0, -1, 12, 24)).toBe(0);
    expect(packStep(11, 1, 0, 12, 24)).toBe(12);
    expect(packStep(3, 0, 1, 12, 12)).toBe(3);
  });
});
