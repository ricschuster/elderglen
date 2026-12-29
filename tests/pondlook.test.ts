import { describe, expect, it } from "vitest";
import body from "../art/placed/pond-body.json";
import shadows from "../art/placed/pond-fish.json";
import pondData from "../src/content/pond.json";
import { maps } from "../src/content/maps";
import { isClear } from "../src/core/actions";
import { START } from "../src/core/maps";
import {
  FISH_POND,
  POND_BUILD_DAYS,
  POND_FISH_DRAWN,
  advancePonds,
  orderPond,
  pondAt,
  pondFishAt,
  pondLook,
  pondProblem,
} from "../src/core/pond";
import { PLACEABLES, standsAs } from "../src/core/placeables";
import { POND_SPECIES, speciesById } from "../src/core/pondspecies";
import { newGame } from "../src/core/save";
import type { GameState } from "../src/core/save";

const farm = maps.get(START.map);

/** The top left of the first 5 by 5 patch of clear ground, scanning the whole map. */
function patch(g: GameState): { x: number; y: number } {
  for (let y = 0; y < farm.height - 5; y++)
    for (let x = 0; x < farm.width - 5; x++) {
      let ok = true;
      for (let dy = 0; dy < 5 && ok; dy++)
        for (let dx = 0; dx < 5 && ok; dx++)
          ok = isClear(g, farm, x + dx, y + dy);
      if (
        ok &&
        !/taken|busy|only/.test(pondProblem(g, farm, "farm", x, y) ?? "")
      )
        return { x, y };
    }
  throw new Error("no clear patch");
}

function rich(): GameState {
  const g = newGame();
  g.money = 10000;
  g.inventory.add("stone", 200);
  g.inventory.add("seaweed", 5);
  g.inventory.add("pondweed", 5);
  return g;
}

function built(): { g: GameState; at: { x: number; y: number } } {
  const g = rich();
  const at = patch(g);
  expect(orderPond(g, farm, "farm", at.x, at.y).ok).toBe(true);
  for (let i = 0; i < POND_BUILD_DAYS; i++) advancePonds(g);
  return { g, at };
}

describe("what a pond looks like (note 93, art)", () => {
  it("shows the pit while it is dug, then still water", () => {
    const g = rich();
    const at = patch(g);
    orderPond(g, farm, "farm", at.x, at.y);
    expect(pondLook(pondAt(g, at.x, at.y)!)).toMatchObject({
      building: true,
      fish: 0,
    });
    for (let i = 0; i < POND_BUILD_DAYS; i++) advancePonds(g);
    const look = pondLook(pondAt(g, at.x, at.y)!);
    expect(look).toMatchObject({ building: false, fish: 0, water: "river" });
    expect(look.species).toBeUndefined();
    expect(look.out).toBeUndefined();
  });

  it("shows the fish it holds, their number, the good that waits and the wish", () => {
    const { g, at } = built();
    const p = pondAt(g, at.x, at.y)!;
    const look = (state: Record<string, unknown>) =>
      pondLook({ ...p, state: { ...p.state, ...state } });
    expect(look({ species: "carp", count: 3 })).toMatchObject({
      species: "carp",
      count: 3,
      fish: 3,
      water: "river",
      asks: false,
    });
    expect(look({ species: "carp", count: 10 }).fish).toBe(POND_FISH_DRAWN);
    expect(
      look({
        species: "carp",
        count: 3,
        out: { item: "carp-roe", count: 1 },
        quest: { item: "leek", need: 3, given: 0 },
      }),
    ).toMatchObject({ out: "carp-roe", asks: true });
    expect(look({ species: "sardine", count: 1 }).water).toBe("sea");
    expect(look({ species: "valley-king", count: 1 }).water).toBe("olive");
  });

  it("colours the water for at most eight fish, each a water the art has", () => {
    const waters = Object.entries(pondData.waters);
    expect(waters.length).toBeLessThanOrEqual(8);
    expect(new Set(waters.map(([, w]) => w)).size).toBe(waters.length);
    for (const [id, water] of waters) {
      expect(speciesById(id), id).toBeDefined();
      expect(body.names).toContain(`fish-pond-water-${water}`);
      expect(shadows.shadows).toHaveProperty(water);
    }
    for (const f of POND_SPECIES.filter((s) => s.legend))
      expect(pondData.waters).toHaveProperty(f.id);
  });

  it("keeps every fish inside the water, moving a pixel at a time", () => {
    // The water is 10 to 70 across and 11 to 69 down; a shadow reaches 6 pixels from its middle.
    const wrong: string[] = [];
    for (let i = 0; i < POND_FISH_DRAWN; i++) {
      let last = pondFishAt(i, 1168, 416, 0);
      for (let t = 0; t < 600_000; t += 100) {
        const f = pondFishAt(i, 1168, 416, t);
        const inside = f.x >= 17 && f.x <= 63 && f.y >= 18 && f.y <= 62;
        const calm = Math.abs(f.x - last.x) <= 1 && Math.abs(f.y - last.y) <= 1;
        const heads = f.dx !== 0 || f.dy !== 0;
        if (!inside || !calm || !heads)
          wrong.push(`${i} at ${t}: ${JSON.stringify(f)}`);
        last = f;
      }
    }
    expect(wrong).toEqual([]);
  });

  it("never lets two fish of one depth cross, so no two shadows melt together", () => {
    let nearest = Infinity;
    for (let t = 0; t < 1_000_000; t += 500) {
      const all = Array.from({ length: POND_FISH_DRAWN }, (_, i) =>
        pondFishAt(i, 1168, 416, t),
      );
      all.forEach((f, i) => {
        for (const g of all.slice(0, i))
          if (g.deep === f.deep)
            nearest = Math.min(nearest, Math.hypot(f.x - g.x, f.y - g.y));
      });
    }
    expect(nearest).toBeGreaterThan(13);
  });

  it("is no light to the farm's drawing, and neither is the lightning rod", () => {
    expect(standsAs(FISH_POND)).toBeUndefined();
    expect(standsAs("lightning-rod")).toBe("rod");
    expect(standsAs("campfire")).toBe("light");
    expect(standsAs("doghouse")).toBe("decor");
    // Whatever else gets into the farm's store draws nothing there.
    for (const p of PLACEABLES)
      if (!["light", "decor", "rod"].includes(p.kind))
        expect(standsAs(p.id), p.id).toBeUndefined();
  });
});
