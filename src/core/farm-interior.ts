/**
 * The inside of the barn and the coop (note 142 N2f): which piece of the farm set each cell and
 * fixture draws, as `art-source/interiors/keyframe_farm.py` composes them. The placements are data
 * (`src/content/farm-interiors.json`); the wall tops, rim and void are the human set's, picked by
 * `interior-shell.ts`. Drawing only. Free of Phaser and the DOM.
 */
import data from "../content/farm-interiors.json";
import { SPECIES, type Animal, type Building } from "./animals";
import { composeShell, TS, type CellArt, type Shell } from "./interior-shell";
import {
  GROUND_LAYER,
  layerBase,
  type TiledLayer,
  type TiledMapJson,
} from "./map";

export const FARM_PREFIX = "int-farm-";
export const HUMAN_PREFIX = "int-human-";
/** The map's floor tile id: the barn's stall cells are given it, to stand the partition on. */
const FLOOR_TILE = 3;
const BLOCK = 3;
/** The coop's incubator; with an egg in, the picture is `<piece>-egg`. */
export const INCUBATOR_PIECE = "incubator";

export interface FarmFixture {
  piece: string;
  x: number;
  /** The first building tier that has it. */
  tier: number;
  /** Only once a silo stands (note 23). */
  silo?: boolean;
  flip?: boolean;
}

export interface FarmLantern {
  x: number;
  tier: number;
  /** The row its light pool is centred on, over the room rather than the wall. */
  y: number;
  radius: number;
}

export interface FarmPlan {
  building: Building;
  /** The service kind of the feeding bench's places. */
  bench: string;
  /** The coop's troughs are the low ones. */
  low: boolean;
  /** Face strips by map column; the other columns are plain, in turn. */
  strips: Record<string, string>;
  /** Window columns and the first tier that has each. */
  windows: Record<string, number>;
  /** The one night lantern on the back wall by the first tier it hangs there, and its light on the floor (note 142 N7a). */
  lanterns: FarmLantern[];
  /** Partition cells: x, y and the partition piece. */
  stall: [number, number, string][];
  fixtures: FarmFixture[];
  /** Flat straw on the floor: piece, x, y, first tier that has room for it. */
  straw: [string, number, number, number][];
}

const PLANS = data.maps as unknown as Record<string, FarmPlan>;

export function farmPlan(mapId: string): FarmPlan | undefined {
  return PLANS[mapId];
}

/** The building tier drawn: the highest `ground-tN` layer among the visible ones. */
export function drawnTier(layers: readonly TiledLayer[]): number {
  let tier = 0;
  for (const l of layers) {
    const m = /^ground-t(\d+)$/.exec(l.name);
    if (m) tier = Math.max(tier, Number(m[1]));
  }
  return tier;
}

/** The columns with a window at a tier. */
export function farmWindows(plan: FarmPlan, tier: number): number[] {
  return Object.entries(plan.windows)
    .filter(([, first]) => tier >= first)
    .map(([x]) => Number(x));
}

/** The lantern of a tier: the last one hung, so a longer room has it nearer its middle. */
export function farmLantern(plan: FarmPlan, tier: number): FarmLantern {
  return plan.lanterns.filter((l) => tier >= l.tier).at(-1)!;
}

/** The face strip of a map column. */
export function farmStrip(plan: FarmPlan, tier: number, x: number): string {
  if (farmWindows(plan, tier).includes(x)) return "window";
  return plan.strips[x] ?? `plain-${x % 2}`;
}

/** The floor's piece: 3 by 3 blocks, five in a knight's pattern so no neighbours match. */
export function cobblePiece(x: number, y: number): string {
  const bx = Math.floor(x / BLOCK);
  const by = Math.floor(y / BLOCK);
  const block = data.cobbles[(bx + 2 * by) % data.cobbles.length]!;
  return `cobble-${block}-${(y % BLOCK) * BLOCK + (x % BLOCK)}`;
}

/** The texture key of a shell piece: faces, floor and doorway are the farm's, the rest human. */
function keyed(art: CellArt, x: number, y: number): CellArt {
  let base: string;
  if (art.base.startsWith("flag-") || art.base === "passage")
    base = FARM_PREFIX + cobblePiece(x, y);
  else if (art.base.startsWith("face-") || art.base === "doorway")
    base = FARM_PREFIX + art.base;
  else base = HUMAN_PREFIX + art.base;
  return { ...art, base, overlays: art.overlays.map((o) => HUMAN_PREFIX + o) };
}

/**
 * The shell of a barn or coop from its visible tile layers. `pick` gives full texture keys. The
 * stall cells are floor here (the map keeps them walls; nothing but the picture changes).
 */
export function farmShell(
  json: TiledMapJson,
  layers: readonly TiledLayer[],
  plan: FarmPlan,
): Shell {
  const tier = drawnTier(layers);
  const stall = new Set(plan.stall.map(([x, y]) => y * json.width + x));
  const opened = layers.map((l) =>
    layerBase(l.name) === GROUND_LAYER && l.data
      ? {
          ...l,
          data: l.data.map((id, i) => (id && stall.has(i) ? FLOOR_TILE : id)),
        }
      : l,
  );
  const shell = composeShell(json, opened, (x) => farmStrip(plan, tier, x));
  return {
    ...shell,
    pick(x, y) {
      const art = shell.pick(x, y);
      return art && keyed(art, x, y);
    },
  };
}

/**
 * How many trough places show hay: one for each animal of the building that is in and has eaten
 * today (`Animal.fed`, the only record of feeding), up to the places there are.
 */
export function filledPlaces(
  animals: readonly Animal[],
  building: Building,
  places: number,
): number {
  const fed = animals.filter(
    (a) => SPECIES[a.species].building === building && a.fed && !a.outside,
  ).length;
  return Math.min(fed, places);
}

/** A standing picture: its bottom left corner in map pixels and whether it is mirrored. */
export interface FarmPiece {
  key: string;
  x: number;
  foot: number;
  flip: boolean;
}

/**
 * The trough run, one piece a bench place from the left, the first `filled` with hay (the two hay
 * middles used in turn).
 */
export function troughRun(
  places: readonly { x: number; y: number }[],
  filled: number,
  low: boolean,
): FarmPiece[] {
  const sorted = [...places].sort((a, b) => a.x - b.x);
  return sorted.map((p, n) => {
    const part =
      n === 0 ? "left" : n === sorted.length - 1 ? "right" : ("mid" as const);
    let hay = n < filled ? "-hay" : "";
    if (hay && part === "mid" && n % 2 === 0) hay = "-hay-b";
    return {
      key: `${FARM_PREFIX}trough-${low ? "low-" : ""}${part}${hay}`,
      x: p.x * TS,
      foot: (p.y + 1) * TS,
      flip: false,
    };
  });
}

/**
 * The fixtures against the back wall at a tier, their foot on `wallRow` (the bench's row), and the
 * partition. `egg`: one lies in the incubator, which then has its glowing picture (note 142 N2g).
 */
export function farmFixtures(
  plan: FarmPlan,
  tier: number,
  silo: boolean,
  wallRow: number,
  egg = false,
): FarmPiece[] {
  const against = plan.fixtures
    .filter((f) => tier >= f.tier && (silo || !f.silo))
    .map((f) => ({
      key:
        FARM_PREFIX +
        (egg && f.piece === INCUBATOR_PIECE ? `${f.piece}-egg` : f.piece),
      x: f.x * TS,
      foot: (wallRow + 1) * TS,
      flip: f.flip === true,
    }));
  const partition = plan.stall.map(([x, y, part]) => ({
    key: `${FARM_PREFIX}partition-${part}`,
    x: x * TS,
    foot: (y + 1) * TS,
    flip: false,
  }));
  return [...against, ...partition];
}

/** The heater on its floor tile (note 167). */
export const heaterPiece = (at: { x: number; y: number }): FarmPiece => ({
  key: `${FARM_PREFIX}heater`,
  x: at.x * TS,
  foot: (at.y + 1) * TS,
  flip: false,
});

/** The flat straw of a tier: texture key and top left cell. */
export function farmStraw(
  plan: FarmPlan,
  tier: number,
): { key: string; x: number; y: number }[] {
  return plan.straw
    .filter(([, , , first]) => tier >= first)
    .map(([piece, x, y]) => ({ key: FARM_PREFIX + piece, x, y }));
}
