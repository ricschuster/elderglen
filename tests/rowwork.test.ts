import { describe, expect, it } from "vitest";
import { rowBeds, type RowStep } from "../src/core/rowwork";

// The farmer stands in the aisle at 21,12 facing down; the bed ahead was just sown by the press itself.
const step: RowStep = {
  here: { x: 21, y: 12 },
  ahead: { x: 21, y: 13 },
  flat: false,
  foot: 0.49,
  stepped: false,
};
const dry = (v: { x: number; y: number }) => v.y === 13 && v.x !== 21;

describe("rowBeds", () => {
  it("reaches nothing beside a press made standing still", () => {
    expect(rowBeds(step, dry, undefined).tiles).toEqual([]);
  });

  it("reaches the nearer row beside once the farmer walks", () => {
    const row = rowBeds({ ...step, stepped: true }, dry, undefined);
    expect(row.line).toBe(20);
    expect(row.tiles).toContainEqual({ x: 20, y: 13 });
  });

  it("keeps the row once begun", () => {
    const row = rowBeds({ ...step, stepped: true }, dry, 22);
    expect(row.line).toBe(22);
    expect(row.tiles).toContainEqual({ x: 22, y: 13 });
  });
});
