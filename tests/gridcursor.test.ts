import { describe, expect, it } from "vitest";
import { gridStep } from "../src/core/gridcursor";

describe("gridStep", () => {
  it("runs left and right across rows and stops at the ends", () => {
    expect(gridStep(7, 1, 0, 8, 39)).toBe(8);
    expect(gridStep(0, -1, 0, 8, 39)).toBe(0);
    expect(gridStep(38, 1, 0, 8, 39)).toBe(38);
  });
  it("keeps the column up and down", () => {
    expect(gridStep(3, 0, 1, 8, 39)).toBe(11);
    expect(gridStep(3, 0, -1, 8, 39)).toBe(3);
    expect(gridStep(35, 0, 1, 8, 39)).toBe(35);
  });
  it("lands on the last cell of a short row", () => {
    expect(gridStep(31, 0, 1, 8, 39)).toBe(38);
  });
  it("copes with an empty grid", () => {
    expect(gridStep(0, 0, 1, 8, 0)).toBe(0);
  });
});
