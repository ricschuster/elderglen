import { describe, expect, it } from "vitest";
import { shakeBush } from "../src/core/actions";
import { LEVEL_XP } from "../src/core/skills";
import {
  BERRY_FILL_CHANCE,
  bearers,
  berryBushAt,
  BERRY_XP,
  berryCount,
  berryMaps,
  berryOn,
} from "../src/core/berrybushes";
import { applyStatePatch } from "../src/core/statepatch";
import { allItems } from "../src/core/items";
import { FORAGE, ForageField } from "../src/core/forage";
import { requestFor } from "../src/core/quests";
import {
  deserialize,
  newGame,
  serialize,
  type GameState,
} from "../src/core/save";
import { dateOf, type Season } from "../src/core/calendar";

const dayOf = (season: Season, dayOfSeason: number): number => {
  for (let d = 1; d <= 112; d++) {
    const at = dateOf(d);
    if (at.season === season && at.dayOfSeason === dayOfSeason) return d;
  }
  throw new Error("no such day");
};

/** A game on a berry day with every bush full. */
function full(season: "spring" | "fall" = "spring"): GameState {
  const g = newGame();
  const { problems } = applyStatePatch(g, {
    season,
    dayOfSeason: season === "spring" ? 16 : 9,
    berries: true,
  });
  expect(problems).toEqual([]);
  return g;
}

describe("berry bushes (note 152)", () => {
  it("bears salmonberries spring 15 to 18 and bramble berries fall 8 to 11", () => {
    expect(berryOn(dayOf("spring", 14))).toBeUndefined();
    expect(berryOn(dayOf("spring", 15))).toBe("salmonberry");
    expect(berryOn(dayOf("spring", 18))).toBe("salmonberry");
    expect(berryOn(dayOf("spring", 19))).toBeUndefined();
    expect(berryOn(dayOf("fall", 7))).toBeUndefined();
    expect(berryOn(dayOf("fall", 8))).toBe("bramble-berry");
    expect(berryOn(dayOf("fall", 11))).toBe("bramble-berry");
    expect(berryOn(dayOf("fall", 12))).toBeUndefined();
  });

  it("has bushes to shake in the village and the wild maps, not on the farm", () => {
    expect(berryMaps()).toContain("hearthwell");
    expect(berryMaps()).toContain("forest");
    for (const id of ["hearthwell", "forest", "mountain", "delta", "cove"])
      expect(bearers(id).length, id).toBeGreaterThan(0);
    expect(bearers("farm-woodland")).toEqual([]);
  });

  it("fills about one empty bush in five a night, keeps full ones, and clears after the last day", () => {
    const g = newGame();
    const n = berryMaps().flatMap(bearers).length;
    let seed = 1;
    const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    g.berries.endDay(dayOf("spring", 15), random);
    const first = g.berries.save();
    expect(first.length / n).toBeGreaterThan(BERRY_FILL_CHANCE - 0.1);
    expect(first.length / n).toBeLessThan(BERRY_FILL_CHANCE + 0.1);
    g.berries.endDay(dayOf("spring", 16), random);
    expect(g.berries.save()).toEqual(expect.arrayContaining(first));
    expect(g.berries.save().length).toBeGreaterThan(first.length);
    g.berries.endDay(dayOf("spring", 19), random);
    expect(g.berries.save()).toEqual([]);
  });

  it("rolls nothing outside the berry days", () => {
    newGame().berries.endDay(dayOf("summer", 15), () => {
      throw new Error("rolled");
    });
  });

  it("gives berries into the pack for experience, once a bush", () => {
    const g = full();
    const b = bearers("hearthwell")[0]!;
    expect(berryBushAt(g, "hearthwell", b.x, b.y)?.berry).toBe("salmonberry");
    const energy = g.day.energy.current;
    expect(shakeBush(g, "hearthwell", b.x, b.y)).toMatchObject({
      ok: true,
      item: "salmonberry",
    });
    expect(g.inventory.count("salmonberry")).toBe(1);
    expect(g.day.energy.current).toBe(energy);
    expect(shakeBush(g, "hearthwell", b.x, b.y).ok).toBe(false);
    expect(g.inventory.count("salmonberry")).toBe(1);
  });

  it("is reached from either tile of a wide bush", () => {
    const g = full("fall");
    const b = bearers("forest").find((m) => m.art === "bush-a")!;
    expect(berryBushAt(g, "forest", b.x + 1, b.y)).toMatchObject({
      x: b.x,
      berry: "bramble-berry",
    });
  });

  it("brings down more with a higher foraging level", () => {
    expect([0, 3, 4, 7, 8, 10].map(berryCount)).toEqual([1, 1, 2, 2, 3, 3]);
  });

  it.each([
    [0, 1],
    [4, 2],
    [8, 3],
    [10, 3],
  ])("a shake at foraging level %i gives %i", (level, count) => {
    const g = full();
    if (level) g.skills.gain("foraging", LEVEL_XP[level - 1]!);
    expect(g.skills.level("foraging")).toBe(level);
    const xp = g.skills.xpOf("foraging");
    const b = bearers("hearthwell")[0]!;
    expect(shakeBush(g, "hearthwell", b.x, b.y)).toMatchObject({
      ok: true,
      shaken: { x: b.x, y: b.y, count },
    });
    expect(g.inventory.count("salmonberry")).toBe(count);
    expect(g.skills.xpOf("foraging")).toBe(xp + count * BERRY_XP);
  });

  it("keeps the berries on the bush when the pack is full", () => {
    const g = full();
    const b = bearers("hearthwell")[0]!;
    // One stack of a different good in every slot.
    for (const { id } of allItems())
      if (id !== "salmonberry" && g.inventory.room("salmonberry") > 0)
        g.inventory.add(id);
    expect(g.inventory.room("salmonberry")).toBe(0);
    expect(shakeBush(g, "hearthwell", b.x, b.y)).toEqual({
      ok: false,
      reason: "backpack full",
    });
    expect(g.berries.has("hearthwell", b.x, b.y)).toBe(true);
  });

  it("saves the full bushes, and skips rows that are no bush", () => {
    const g = full();
    const saved = JSON.parse(serialize(g));
    expect(deserialize(JSON.stringify(saved))!.berries.save()).toEqual(
      g.berries.save(),
    );
    saved.berries = [{ map: "forest", x: -1, y: 2 }, null, 7];
    expect(deserialize(JSON.stringify(saved))!.berries.save()).toEqual([]);
  });

  it("keeps salmonberries off the ground and out of the board's requests", () => {
    const f = new ForageField();
    const spots = Array.from({ length: 400 }, (_, x) => ({ x, y: 0 }));
    for (let i = 0; i < 50; i++) {
      f.respawn("spring", spots, Math.random);
      expect([...f.each()].some((s) => s.id === "salmonberry")).toBe(false);
    }
    const bush = new Set(FORAGE.filter((x) => x.bush).map((x) => x.id));
    for (let d = 1; d < 600; d++)
      expect(bush.has(requestFor(d)?.want.item ?? "")).toBe(false);
  });
});
