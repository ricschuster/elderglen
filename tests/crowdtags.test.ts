import { describe, expect, it } from "vitest";
import { CROWD, CROWD_NEAR, CROWD_TAGS, taggedIds } from "../src/core/labels";

describe("crowd name tags", () => {
  const row = Array.from({ length: 25 }, (_, i) => ({
    id: `p${String(i).padStart(2, "0")}`,
    x: 60 + i,
    y: 55,
  }));

  it("names everyone in a small group", () => {
    const few = row.slice(0, CROWD);
    expect(taggedIds(few, { x: 0, y: 0 }).size).toBe(CROWD);
  });

  it("names only the nearest few in a crowd, plus the always set", () => {
    const ids = taggedIds(row, { x: 70, y: 55 }, new Set(["p00"]));
    expect(ids.size).toBe(CROWD_TAGS + 1);
    expect(ids.has("p00")).toBe(true);
    expect(ids.has("p10")).toBe(true);
    expect(ids.has("p24")).toBe(false);
  });

  it("names nobody in a crowd from farther off", () => {
    const far = { x: 70, y: 55 + CROWD_NEAR + 1 };
    expect(taggedIds(row, far).size).toBe(0);
    expect([...taggedIds(row, far, new Set(["p03"]))]).toEqual(["p03"]);
  });

  it("is deterministic on ties", () => {
    const a = [...taggedIds(row, { x: 72.5, y: 55 })].sort();
    const b = [...taggedIds([...row].reverse(), { x: 72.5, y: 55 })].sort();
    expect(a).toEqual(b);
  });
});
