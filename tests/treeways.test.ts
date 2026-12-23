import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import { plantTree } from "../src/core/actions";
import { FARM_TYPES } from "../src/core/farmtypes";
import { seeded } from "../src/core/rng";
import { newGame } from "../src/core/save";
import type { GameState } from "../src/core/save";
import { leavesWaysOpen } from "../src/core/treeways";
import { TREE_SEED, treeTiles } from "../src/core/trees";
import type { FarmMap } from "../src/core/map";

/** Exit ids reachable from the first exit with every tree standing. */
function reachable(g: GameState, map: FarmMap): string[] {
  const tree = new Set<string>();
  for (const t of g.trees.each())
    for (const p of treeTiles(t)) tree.add(`${p.x},${p.y}`);
  const seen = new Set<string>();
  const open = (x: number, y: number) =>
    x >= 0 &&
    y >= 0 &&
    x < map.width &&
    y < map.height &&
    !map.isBlocked(x, y) &&
    !tree.has(`${x},${y}`);
  const beside = (e: FarmMap["exits"][number]) => {
    const out: [number, number][] = [];
    for (let y = e.y - 1; y <= e.y + e.h; y++)
      for (let x = e.x - 1; x <= e.x + e.w; x++) {
        const corner =
          (x < e.x || x >= e.x + e.w) && (y < e.y || y >= e.y + e.h);
        if (!corner && open(x, y)) out.push([x, y]);
      }
    return out;
  };
  const queue = beside(map.exits[0]!);
  for (const [x, y] of queue) seen.add(`${x},${y}`);
  while (queue.length > 0) {
    const [x, y] = queue.pop()!;
    for (const [nx, ny] of [
      [x + 1, y],
      [x - 1, y],
      [x, y + 1],
      [x, y - 1],
    ] as [number, number][]) {
      if (seen.has(`${nx},${ny}`) || !open(nx, ny)) continue;
      seen.add(`${nx},${ny}`);
      queue.push([nx, ny]);
    }
  }
  return map.exits
    .filter((e) => beside(e).some(([x, y]) => seen.has(`${x},${y}`)))
    .map((e) => e.id);
}

describe("trees never shut a way (note 36)", () => {
  // Spread happens on the farm maps only; the areas regrow at authored spots.
  for (const type of FARM_TYPES) {
    it(`${type.map}: a year of spread leaves every exit reachable`, () => {
      const map = maps.get(type.map);
      const g = newGame();
      g.farmType = type.id;
      g.trees.load(
        maps.get(type.map).trees.map((t) => ({
          ...t,
          stump: !!t.large,
          hits: 0,
          seed: false,
        })),
      );
      const before = reachable(g, map);
      expect(before).toHaveLength(map.exits.length);
      const random = seeded(7);
      for (let night = 0; night < 112; night++)
        for (let n = 0; n < 4; n++)
          g.trees.endDay(
            "spring",
            random,
            (x, y) => map.canPlantTree(x, y) && leavesWaysOpen(g, map, x, y),
          );
      expect(g.trees.count).toBeGreaterThan(map.trees.length * 2);
      expect(reachable(g, map)).toEqual(before);
    }, 30000);
  }

  it("refuses a planting beside an exit and keeps the seed", () => {
    const map = maps.get(FARM_TYPES[0]!.map);
    const g = newGame();
    g.inventory.add(TREE_SEED, 1);
    // A tile that takes a tree by every other rule and stands beside an exit.
    const [x, y] = map.exits
      .flatMap((e) =>
        [-1, e.w].flatMap((dx) =>
          [-1, 0, e.h].map((dy) => [e.x + dx, e.y + dy] as const),
        ),
      )
      .find(([x, y]) => map.canPlantTree(x, y) && !g.farm.plotAt(x, y))!;
    expect(plantTree(g, map, x, y)).toEqual({
      ok: false,
      reason: "a tree would shut the way",
    });
    expect(g.inventory.count(TREE_SEED)).toBe(1);
  });
});
