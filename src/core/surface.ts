/**
 * What the player walks on, tile by tile, for the footsteps (note 150, comment 13). Pure code,
 * free of Phaser and the DOM. The ground layer says grass, path, earth or water; bridges, piers
 * and stepping stones are regions and scenery over it; indoor floors are those the rooms are
 * drawn with (`interior-rooms.json`), or the flooring the player has laid.
 */
import rooms from "../content/interior-rooms.json";
import audioRules from "../content/audio-rules.json";
import { snowCoversGround } from "./artseason";
import { areaOf } from "./audio";
import type { Season } from "./calendar";
import { isFarmMap, isWildGround } from "./farmtypes";
import { earthKindOf } from "./groundkind";
import type { FarmMap } from "./map";
import { isPierTile } from "./marketpier";
import type { SceneryMark } from "./scenerymark";

export type Surface =
  "grass" | "dirt" | "stone" | "wood" | "sand" | "water" | "snow";

export type SurfaceMap = Pick<
  FarmMap,
  "groundAt" | "isWater" | "regions" | "scenery"
>;

export interface SurfaceQuery {
  mapId: string;
  floor?: number | undefined;
  season: Season;
  x: number;
  y: number;
  map: SurfaceMap;
  /** A tilled plot is underfoot. */
  tilled?: boolean | undefined;
  /** The flooring the player has laid in the room underfoot (a `decor.json` id). */
  covering?: string | undefined;
  /** The night market's plank pier stands. */
  marketPier?: boolean | undefined;
}

// Ground tile ids of the placeholder tileset.
const GRASS = 1;
const FLOWERS = 2;
const PATH = 3;
const EARTH = 5;

/** The material of each floor piece family and flooring item. */
export const FLOOR_SURFACE: Readonly<Record<string, Surface>> = {
  plank: "wood",
  board: "wood",
  "int-brimmer-plank": "wood",
  quarry: "stone",
  flag: "stone",
  rough: "stone",
  "int-farm-cobble": "stone",
  "mat-rush-steward": "grass",
  "floor-planks": "wood",
  "floor-birch": "wood",
  "floor-checker": "stone",
  "floor-slate": "stone",
  "floor-ironplate": "stone",
  "floor-rune": "stone",
  "floor-starlit": "stone",
  "floor-earth": "dirt",
  "floor-leaf": "dirt",
  "floor-rush": "grass",
};

/** A rectangle of tiles under a scenery mark: offsets from the mark, inclusive. */
type Deck = [Surface, number, number, number, number];

/** What can be walked on among the scenery pieces (`core/scenery.ts` says how each lies). */
function deckOf(art: string): Deck | undefined {
  if (art === "footbridge") return ["wood", -1, 1, -1, 0];
  if (art.startsWith("stepping-stone-")) return ["stone", 0, 0, 0, 0];
  if (art === "jetty-shore" || art === "jetty-middle")
    return ["wood", 0, 1, 0, 0];
  if (art === "jetty-end") return ["wood", 0, 1, -1, 0];
  const pier = /^(pier|dock)-(shore|plank|middle|end)$/.exec(art);
  if (pier) {
    const half = pier[1] === "dock" ? 2 : 1;
    const top = pier[2] === "middle" || pier[2] === "end" ? -1 : 0;
    return ["wood", -half, half, top, pier[2] === "end" ? -1 : 0];
  }
  if (art === "stonebridge-left" || art === "stonebridge-right")
    return ["stone", 0, 1, -3, -1];
  if (art.startsWith("stonebridge-middle-")) return ["stone", 0, 0, -3, -1];
  if (art === "plankbridge") return ["wood", -2, 3, -3, -1];
  if (art === "tidebridge") return ["wood", -2, 3, -4, -1];
  return undefined;
}

function onScenery(
  marks: readonly SceneryMark[],
  x: number,
  y: number,
): Surface | undefined {
  for (const m of marks) {
    const d = deckOf(m.art);
    if (!d) continue;
    const [surface, x0, x1, y0, y1] = d;
    const dx = x - m.x;
    const dy = y - m.y;
    if (dx >= x0 && dx <= x1 && dy >= y0 && dy <= y1) return surface;
  }
  return undefined;
}

interface Planned {
  set: string;
  rooms: { rect: number[]; look: string; floor?: string }[];
  passages: { rect: number[]; look: string }[];
}

const PLANS = rooms.maps as unknown as Record<string, Planned | undefined>;
const SETS = rooms.sets as unknown as Record<
  string,
  { looks?: Record<string, { floor: string }> }
>;

const inRect = ([x0, y0, x1, y1]: number[], x: number, y: number): boolean =>
  x >= x0! && x <= x1! && y >= y0! && y <= y1!;

/** The floor a drawn room or passage has at a cell, if the map has a room plan that covers it. */
function roomFloor(mapId: string, x: number, y: number): Surface | undefined {
  const plan = PLANS[mapId];
  if (!plan) return undefined;
  const room = plan.rooms.find((r) => inRect(r.rect, x, y));
  const cell = room ?? plan.passages.find((p) => inRect(p.rect, x, y));
  if (!cell) return undefined;
  const floor = room?.floor ?? SETS[plan.set]?.looks?.[cell.look]?.floor;
  return floor === undefined ? undefined : FLOOR_SURFACE[floor];
}

/** The map's own surface from the audio rules, where the tile says nothing more. */
function mapSurface(mapId: string, floor: number | undefined): Surface {
  const over = (audioRules.surfaceOverrides as Record<string, string>)[mapId];
  return (over ?? areaOf(mapId, floor).surface) as Surface;
}

export function surfaceAt(q: SurfaceQuery): Surface {
  const { mapId, floor, season, x, y, map } = q;
  const cls = areaOf(mapId, floor);
  if (!cls.outdoors) {
    if (map.isWater(x, y)) return "water";
    if (q.covering && FLOOR_SURFACE[q.covering])
      return FLOOR_SURFACE[q.covering]!;
    // The greenhouse's beds are soil; its walks are the map's own.
    if (mapId === "greenhouse" && (q.tilled || map.groundAt(x, y) === EARTH))
      return "dirt";
    return roomFloor(mapId, x, y) ?? mapSurface(mapId, floor);
  }

  // Bridges and piers lie over water and ground alike.
  const bridge = map.regions.find(
    (r) =>
      /(^|-)bridge(-|$)/.test(r.id) &&
      x >= r.x &&
      x < r.x + r.w &&
      y >= r.y &&
      y < r.y + r.h,
  );
  if (bridge) return bridge.id === "broken-bridge" ? "stone" : "wood";
  if (q.marketPier && mapId === "hearthwell" && isPierTile(x, y)) return "wood";
  const deck = onScenery(map.scenery, x, y);
  if (deck) return deck;
  if (map.isWater(x, y)) return "water";

  const id = map.groundAt(x, y);
  const winter = snowCoversGround(season);
  if (q.tilled) return "dirt";
  if (id === GRASS || id === FLOWERS) return winter ? "snow" : "grass";
  // Hearthwell's roads and square stay clear of snow (note 127 G7).
  const snowed = winter && mapId !== "hearthwell";
  if (id === PATH) return snowed ? "snow" : "dirt";
  if (id === EARTH) {
    const kind = earthKindOf(mapId);
    if (kind === "sand") return "sand";
    if (kind === "stone") return "stone";
    // The wild maps' bare ground stays open; a farm's field earth lies under the snow.
    return snowed && (isFarmMap(mapId) || !isWildGround(mapId))
      ? "snow"
      : "dirt";
  }
  return mapSurface(mapId, floor);
}
