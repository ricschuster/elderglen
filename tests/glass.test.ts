import { describe, expect, it } from "vitest";
import { known } from "../src/core/crafting";
import { dayLuck, LUCK_BAG, luckyChance } from "../src/core/dayluck";
import { dishById, DISHES } from "../src/core/dishes";
import {
  airingFor,
  GLASS_RECIPES,
  GLASS_TIPS,
  readGlassRecipe,
  tipFor,
} from "../src/core/glass";
import { luckRare } from "../src/core/marketpier";
import { newGame, deserialize, serialize } from "../src/core/save";
import { applyScreenIntent } from "../src/core/screenintents";
import { LOCAL_PLAYER } from "../src/core/players";

describe("day luck", () => {
  it("balances every season to zero", () => {
    expect(LUCK_BAG.reduce((n, [, c]) => n + c, 0)).toBe(28);
    for (let season = 0; season < 8; season++) {
      let sum = 0;
      for (let d = 1; d <= 28; d++) sum += dayLuck(season * 28 + d);
      expect(sum).toBe(0);
    }
  });

  it("feeds the rare bite and leaves sure things sure", () => {
    const g = newGame();
    g.day.clock.day = 1;
    expect(luckRare(g)).toBeCloseTo(1 + 0.1 * dayLuck(1));
    expect(luckyChance(1, "drop", 1)).toBe(1);
    expect(luckyChance(0.5, "drop", 1)).toBeCloseTo(
      0.5 * (1 + 0.08 * dayLuck(1)),
    );
  });
});

describe("weather glass", () => {
  it("has a tip on Tuesday and Friday only", () => {
    const with_ = [1, 2, 3, 4, 5, 6, 7].filter((d) => tipFor(d) !== undefined);
    expect(with_).toEqual([2, 5]);
    expect(GLASS_TIPS.length).toBeGreaterThanOrEqual(25);
  });

  it("airs a recipe on Sunday and repeats it on Wednesday, then starts over", () => {
    expect(airingFor(3)).toBeUndefined();
    expect(airingFor(7)).toMatchObject({ repeat: false });
    expect(airingFor(10)).toMatchObject({
      repeat: true,
      dish: airingFor(7)!.dish,
    });
    const n = GLASS_RECIPES.length;
    expect(airingFor(7 + 7 * n)!.dish).toBe(airingFor(7)!.dish);
  });

  it("lists only dishes that carry the glass source and no heart or quest one", () => {
    for (const r of GLASS_RECIPES) {
      const d = dishById(r.dish)!;
      expect(d.sources).toContainEqual({ kind: "glass", dish: r.dish });
      expect(
        d.sources.some((s) => ["event", "letter", "flag"].includes(s.kind)),
      ).toBe(false);
    }
    expect(
      DISHES.filter((d) => d.sources.some((s) => s.kind === "glass")),
    ).toHaveLength(GLASS_RECIPES.length);
  });

  it("teaches the dish for good, also after a save from before", () => {
    const g = newGame();
    g.day.clock.day = 7;
    const { dish } = airingFor(7)!;
    const old = deserialize(serialize(g))!;
    expect(known(old, dish)).toBe(false);
    expect(
      applyScreenIntent(g, LOCAL_PLAYER, { kind: "glass-read" }),
    ).toBeUndefined();
    expect(known(deserialize(serialize(g))!, dish)).toBe(true);
    expect(readGlassRecipe(g)).toBe("recipe already known");
  });
});
