import { describe, expect, it } from "vitest";
import { FRUIT_TREES, MAX_FRUIT } from "../src/core/fruittrees";
import {
  FRUIT_SPOTS,
  fruitOnKey,
  fruitSpots,
  fruitSway,
  FRUIT_SWAY_ROW,
  fruitTreeYoungKey,
  fruitTreeGrownKey,
  teaBushKey,
} from "../src/core/fruittreeart";

describe("fruit tree art keys", () => {
  it("has spots for every species, at least MAX_FRUIT each", () => {
    for (const t of FRUIT_TREES)
      expect(FRUIT_SPOTS[t.id]?.length ?? 0).toBeGreaterThanOrEqual(MAX_FRUIT);
  });

  it("gives the first n spots, capped at MAX_FRUIT", () => {
    expect(fruitSpots("apple", 0)).toEqual([]);
    expect(fruitSpots("apple", 2)).toEqual([
      [31, 18],
      [7, 20],
    ]);
    expect(fruitSpots("apple", 9)).toHaveLength(MAX_FRUIT);
    expect(fruitSpots("nope", 2)).toEqual([]);
  });

  it("names the grown picture by species and season", () => {
    expect(fruitTreeGrownKey("cherry", "spring", 0)).toBe(
      "tree-fruit-cherry-grown-spring",
    );
    expect(fruitOnKey("peach", "fall")).toBe("fruit-on-peach-fall");
  });

  it("draws the orange in summer without blossom only when it bears", () => {
    expect(fruitTreeGrownKey("orange", "summer", 1)).toBe(
      "tree-fruit-orange-plain-summer",
    );
    expect(fruitTreeGrownKey("orange", "summer", 0)).toBe(
      "tree-fruit-orange-grown-summer",
    );
    expect(fruitTreeGrownKey("orange", "fall", 2)).toBe(
      "tree-fruit-orange-grown-fall",
    );
  });

  it("names the young pictures by species, stage and season, clamped to 0 to 3", () => {
    expect(fruitTreeYoungKey("apple", 0, "spring")).toBe(
      "tree-fruit-apple-young-0-spring",
    );
    expect(fruitTreeYoungKey("pomegranate", 3, "winter")).toBe(
      "tree-fruit-pomegranate-young-3-winter",
    );
    expect(fruitTreeYoungKey("peach", 5, "fall")).toBe(
      "tree-fruit-peach-young-3-fall",
    );
    expect(fruitTreeYoungKey("peach", -1, "fall")).toBe(
      "tree-fruit-peach-young-0-fall",
    );
  });

  it("draws the bearing tea bush only when grown with leaves", () => {
    expect(teaBushKey(0, 0, "spring")).toBe("tea-bush-0-spring");
    expect(teaBushKey(1, 0, "summer")).toBe("tea-bush-1-summer");
    expect(teaBushKey(2, 0, "fall")).toBe("tea-bush-2-fall");
    expect(teaBushKey(2, 3, "fall")).toBe("tea-bush-bearing-fall");
    expect(teaBushKey(1, 3, "fall")).toBe("tea-bush-1-fall");
  });
});

describe("the fruit trees' sway", () => {
  it("has a cut row for every species, below all its fruit spots", () => {
    for (const [id, spots] of Object.entries(FRUIT_SPOTS)) {
      const row = FRUIT_SWAY_ROW[id]!;
      expect(row).toBeLessThan(79);
      for (const [, y] of spots) expect(y).toBeLessThan(row);
    }
  });

  it("sways young stages as a bush and the grown tree as a tree", () => {
    for (let stage = 0; stage < 4; stage++)
      expect(fruitSway("apple", stage)).toEqual({ kind: "bush" });
    expect(fruitSway("apple", 4)).toEqual({ kind: "tree", row: 46 });
  });

  it("leaves a grown species without a cut row still", () => {
    expect(fruitSway("quince", 4)).toBeUndefined();
  });
});
