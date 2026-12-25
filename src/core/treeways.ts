/**
 * A tree never shuts a way (`docs/design/36_gathering_trees_sap_fiber.md`): no
 * sprout and no planted tree may take a tile in front of an exit, or one that
 * would cut two exits of a map off from each other.
 */
import { barnBlocks, coopBlocks, siloBlocks, stableBlocks } from "./animals";
import { farmTypeById } from "./farmtypes";
import type { FarmMap } from "./map";
import { pondRects } from "./pondsite";
import type { GameState } from "./save";
import { treeTiles } from "./trees";

const SIDES = [
  [1, 0],
  [-1, 0],
  [0, 1],
  [0, -1],
] as const;

/** Tiles no one walks through: walls and water, buildings, and every tree as if grown. */
function solidTiles(g: GameState, map: FarmMap, mapId: string): Uint8Array {
  const solid = new Uint8Array(map.width * map.height);
  const ponds = pondRects(g, mapId);
  const built = [coopBlocks, barnBlocks, siloBlocks, stableBlocks];
  const shut = (x: number, y: number) =>
    map.isBlocked(x, y) ||
    built.some((blocks) => blocks(g, mapId, x, y)) ||
    ponds.some((r) => x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h);
  for (let y = 0; y < map.height; y++)
    for (let x = 0; x < map.width; x++)
      if (shut(x, y)) solid[y * map.width + x] = 1;
  const block = (x: number, y: number) => {
    solid[y * map.width + x] = 1;
  };
  for (const t of g.trees.each()) for (const p of treeTiles(t)) block(p.x, p.y);
  for (const t of g.fruitTrees.save()) block(t.x, t.y);
  for (const t of g.teaBushes.save()) block(t.x, t.y);
  return solid;
}

/** For each exit, the walkable areas it can be left from (on it or beside it). */
function exitAreas(
  map: FarmMap,
  solid: Uint8Array,
  goals: readonly {
    x: number;
    y: number;
    w?: number;
    h?: number;
  }[] = map.exits,
): Set<number>[] {
  const { width, height } = map;
  const area = new Int32Array(width * height);
  let count = 0;
  for (let start = 0; start < area.length; start++) {
    if (solid[start] || area[start]) continue;
    area[start] = ++count;
    const queue = [start];
    while (queue.length > 0) {
      const at = queue.pop()!;
      for (const [dx, dy] of SIDES) {
        const x = (at % width) + dx;
        const y = Math.floor(at / width) + dy;
        const next = y * width + x;
        if (x < 0 || y < 0 || x >= width || y >= height) continue;
        if (solid[next] || area[next]) continue;
        area[next] = count;
        queue.push(next);
      }
    }
  }
  return goals.map((e) => {
    const out = new Set<number>();
    for (let y = e.y; y < e.y + (e.h ?? 1); y++)
      for (let x = e.x; x < e.x + (e.w ?? 1); x++)
        for (const [dx, dy] of [[0, 0], ...SIDES] as const) {
          const [ax, ay] = [x + dx, y + dy];
          if (ax < 0 || ay < 0 || ax >= width || ay >= height) continue;
          const id = area[ay * width + ax]!;
          if (id) out.add(id);
        }
    return out;
  });
}

/** True when a tree on this tile would leave every way of the map as open as it is now. */
export function leavesWaysOpen(
  g: GameState,
  map: FarmMap,
  x: number,
  y: number,
): boolean {
  if (map.indoors) return true;
  const inFront = map.exits.some(
    (e) => x >= e.x - 1 && x <= e.x + e.w && y >= e.y - 1 && y <= e.y + e.h,
  );
  if (inFront) return false;
  const mapId = g.away?.mapId ?? farmTypeById(g.farmType).map;
  const solid = solidTiles(g, map, mapId);
  return keepsJoined(map, solid, x, y, map.exits);
}

/** True when shutting a tile leaves every pair of goals that was joined still joined. */
function keepsJoined(
  map: FarmMap,
  solid: Uint8Array,
  x: number,
  y: number,
  goals: readonly { x: number; y: number; w?: number; h?: number }[],
): boolean {
  const before = exitAreas(map, solid, goals);
  solid[y * map.width + x] = 1;
  const after = exitAreas(map, solid, goals);
  const joined = (a: Set<number>, b: Set<number>) =>
    [...a].some((id) => b.has(id));
  return before.every((a, i) =>
    before.every(
      (b, j) => !joined(a, b) || joined(after[i]!, after[j]!) || i >= j,
    ),
  );
}

/** The ground a morning's litter lands on: the farm's, or an area's. */
export interface LitterGround {
  trees: GameState["trees"];
  rocks: GameState["rocks"];
  twigs: GameState["twigs"];
}

/**
 * True when a stone, twig or stump here closes no way (note 146 G20): the exits, the
 * doors, the bin, the mailbox, the cave, the shrine and every other thing used by
 * hand stay joined. Stones and wood already lying count as solid.
 */
export function litterKeepsWays(
  g: GameState,
  ground: LitterGround,
  map: FarmMap,
  mapId: string,
  x: number,
  y: number,
): boolean {
  const goals = [...map.exits, ...map.services, ...map.entries];
  if (goals.some((e) => e.x === x && e.y === y)) return false;
  const solid = solidTiles({ ...g, trees: ground.trees }, map, mapId);
  for (const t of [...ground.rocks.save(), ...ground.twigs.save()])
    solid[t.y * map.width + t.x] = 1;
  return keepsJoined(map, solid, x, y, goals);
}
