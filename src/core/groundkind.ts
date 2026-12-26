import type { FarmMap, WaterKind } from "./map";
import { isFarmMap, isWildGround } from "./farmtypes";
import { isHedgeMap } from "./hedgemaze";
import type { TreeArt } from "./treeart";

/**
 * What the ground of an outdoor map is (note 147 E1). The map files hold one `earth` tile
 * and one `water` tile; which picture each gets depends on the place: field earth in the
 * valley, sand on the shore, stone in the Quarry, a bank round a lake and surf at the
 * sea. Pure: no Phaser here.
 */
export type EarthKind = "earth" | "sand" | "stone";

const EARTH_KIND: Readonly<Record<string, EarthKind>> = {
  delta: "sand",
  cove: "sand",
  quarry: "stone",
  mountain: "stone",
};

/** What a map's `earth` cells are. */
export function earthKindOf(mapId: string): EarthKind {
  return EARTH_KIND[mapId] ?? "earth";
}

/** The spring key prefixes of the sheets each kind of bare ground is drawn from. */
export const EARTH_SHEETS: Readonly<
  Record<EarthKind, { earth: string; earthLip: string }>
> = {
  earth: {
    earth: "ground-earth-spring-",
    earthLip: "ground-earth-lip-spring-",
  },
  sand: { earth: "ground-sand-spring-", earthLip: "ground-sand-lip-spring-" },
  stone: {
    earth: "ground-stonefloor-spring-",
    earthLip: "ground-stonefloor-lip-spring-",
  },
};

/**
 * The sheets to draw a map's bare ground from: its kind's own when `has` finds both the
 * floor and the lip in the season, else the field earth's.
 */
export function earthSheetsOf(
  mapId: string,
  has: (springPrefix: string) => boolean,
): { kind: EarthKind; earth: string; earthLip: string } {
  const want = earthKindOf(mapId);
  const own = EARTH_SHEETS[want];
  return has(own.earth) && has(own.earthLip)
    ? { kind: want, ...own }
    : { kind: want, ...EARTH_SHEETS.earth };
}

/** How a water cell is drawn: the sea, still fresh water (a lake, a pond) or a river. */
export type WaterLook = "sea" | "still" | "river";

export function waterLookOf(kind: WaterKind | undefined): WaterLook {
  if (kind === "sea") return "sea";
  return kind === undefined || kind === "river" ? "river" : "still";
}

/** The look of the water at a cell, by the map's water zones; undefined off the water. */
export function waterLookAt(
  map: Pick<FarmMap, "waterKindAt">,
  x: number,
  y: number,
): WaterLook | undefined {
  const kind = map.waterKindAt(x, y);
  return kind === undefined ? undefined : waterLookOf(kind);
}

/**
 * Whether a map's `tree` cells are drawn as woods (the farms' edge woods and the wild maps').
 * The mazes' are clipped hedges, drawn by their own pass (`core/hedgemaze.ts`).
 */
export function hasWoodsArt(mapId: string): boolean {
  return isFarmMap(mapId) || (hasWildWoods(mapId) && !isHedgeMap(mapId));
}

/**
 * Whether a map's woods are read from its `objects` layer and run on past its edges, as the wild
 * maps' do. The village's too (note 147 W2): its ground and roads stay its own.
 */
export const hasWildWoods = (mapId: string): boolean =>
  isWildGround(mapId) || mapId === "hearthwell";

/** Whether meadows of tall grass and flowers grow on a map: not under the crowns of the Secret Woods. */
export const hasMeadows = (mapId: string): boolean => mapId !== "secret-woods";

/** Weights of the tree kinds on the mountain: conifers, a few birches. */
const MOUNTAIN_WOODS: readonly (readonly [TreeArt, number])[] = [
  ["pine", 6],
  ["yew", 3],
  ["birch", 1],
];

/** The Secret Woods: old oaks and dark yews, hardly a birch (note 147, ruling 7). */
const ELDER_WOODS: readonly (readonly [TreeArt, number])[] = [
  ["oak", 6],
  ["yew", 3],
  ["pine", 1],
  ["birch", 1],
];

/** A map's own mix of tree kinds, or undefined for the usual one (`WOOD_KIND_WEIGHTS`). */
export function woodWeightsOf(
  mapId: string,
): readonly (readonly [TreeArt, number])[] | undefined {
  if (mapId === "secret-woods") return ELDER_WOODS;
  return mapId === "mountain" || mapId === "quarry"
    ? MOUNTAIN_WOODS
    : undefined;
}

/** A group of up to this many tree cells in open ground is bushes, not a wood. */
export const LONE_TREES = 3;

/**
 * Which tree cells are part of a wood: `1` for a cell of a group (touching on any of the
 * eight sides) of more than `LONE_TREES` cells or one that reaches the map's edge, `0`
 * for every other cell, a lone tree or bush included.
 */
export function woodMasses(
  width: number,
  height: number,
  isTree: (x: number, y: number) => boolean,
): Uint8Array {
  const out = new Uint8Array(width * height);
  const seen = new Uint8Array(width * height);
  for (let start = 0; start < seen.length; start++) {
    if (seen[start] || !isTree(start % width, Math.floor(start / width)))
      continue;
    seen[start] = 1;
    const group = [start];
    let edge = false;
    // The list grows while it is walked: a flood fill.
    for (const i of group) {
      const x = i % width;
      const y = (i - x) / width;
      if (x === 0 || y === 0 || x === width - 1 || y === height - 1)
        edge = true;
      for (let ny = Math.max(0, y - 1); ny <= Math.min(height - 1, y + 1); ny++)
        for (
          let nx = Math.max(0, x - 1);
          nx <= Math.min(width - 1, x + 1);
          nx++
        ) {
          const j = ny * width + nx;
          if (seen[j] || !isTree(nx, ny)) continue;
          seen[j] = 1;
          group.push(j);
        }
    }
    if (edge || group.length > LONE_TREES) for (const i of group) out[i] = 1;
  }
  return out;
}
