import renoData from "../content/house-renos.json";
import { hostMarriage } from "./playerid";
import { mapFiles, maps } from "../content/maps";
import { festivalDayToday } from "./festivals";
import { HARDWOOD } from "./items";
import { visibleTier } from "./map";
import { pondDigging } from "./pondsite";
import type { GameState } from "./save";
import { footprintTiles, furnitureById } from "./furniture";
import { tileKey } from "./tilekey";

/**
 * The house grows in tiers: 0 is the start room, 1 adds a kitchen and a
 * bedroom, 2 the upper band (spare room and nursery), 3 the cellar stairs.
 */
export const MAX_HOUSE_TIER = 3;

/** The id of the start map, and the target of the farm's house door. */
export const HOUSE_MAP = "house";

/**
 * The tier of the house the player sees: the rooms built so far, kept to the
 * tiers the house map has. The house is one map that grows
 * (`docs/design/68_growing_interiors.md`), so this picks layers, not a map.
 * Tier 2 adds the upper band. Tier 3 has no layers of its own yet: it shows
 * tier 2 and only flags the cellar stairs (`houseHasCellar`, #282).
 */
export function houseVisibleTier(tier: number): number {
  return visibleTier(tier, maps.maxTier(HOUSE_MAP));
}

/**
 * The version of the house map's tile frame, written to every save as
 * `houseLayout`. 1 (no field) is the old frame, where the start room sat at the
 * corner of its own map. 2 is the merged map of 12 rows (tier 1, #421). 3 is
 * the map with the tier 2 band above, 22 rows, so everything moved down by
 * `TIER_2_BAND` (#286). 4 widens the map from 31 to 35 columns, so everything
 * moved right by `TIER_2_WIDEN` (the larger tier 2 kitchen and bedroom, note 68).
 * 5 is the frame of 74 by 44, so everything moved by `HOUSE_SHIFT` (note 85).
 * 6 is the final frame, 74 by 52: two rows inserted above each floor band so every top wall is
 * three rows (note 133 ruling 5), so everything moved down by `houseRowsAbove`.
 * See `legacyHouseTile`.
 */
export const HOUSE_LAYOUT = 6;

/** The layout 5 rows before which `HOUSE_INSERT_ROWS` empty rows were inserted for layout 6 (the attic, upper floor, ground floor and the south band). */
export const HOUSE_INSERT_AT = [0, 11, 21, 32] as const;

/** Rows inserted at each of `HOUSE_INSERT_AT` in layout 6 (`scripts/interiors/insert-house-rows.mjs`). */
export const HOUSE_INSERT_ROWS = 2;

/** Rows a layout 5 row `y` moves down by in layout 6: the inserted rows above it. */
export function houseRowsAbove(y: number): number {
  return HOUSE_INSERT_AT.filter((r) => r <= y).length * HOUSE_INSERT_ROWS;
}

/** A house tile of the layout 5 frame in the current frame. */
export function houseTile5(x: number, y: number): { x: number; y: number } {
  return { x, y: y + houseRowsAbove(y) };
}

/** A house tile in the local frame of layout 4 (before `HOUSE_SHIFT`) in the current frame. */
export function houseFrame(x: number, y: number): readonly [number, number] {
  const t = houseTile5(x + HOUSE_SHIFT.x, y + HOUSE_SHIFT.y);
  return [t.x, t.y];
}

/** Tiles every house piece moved by in layout 5: right by x and down by y (note 85, "Frame and saves"). */
export const HOUSE_SHIFT = { x: 20, y: 11 } as const;

/** Columns every house tile moved right by in layout 4, to make room for the wider kitchen. */
export const TIER_2_WIDEN = 2;

/** Rows the tier 2 band added above the tier 1 rooms in layout 3. */
export const TIER_2_BAND = 10;

/**
 * Bring a tile saved under an older frame into the current one. `layout` is the
 * save's `houseLayout` (1 when absent). From layout 1, a piece on the old start
 * map moves by the start room's offset, and a piece on the old tier 1 map
 * (`house-1`) moves down by the band and goes to the one house map. From
 * layout 2 the house pieces move down by the band. Every older layout then
 * moves right by the widening (layout 4), and every layout below 5 then moves by `HOUSE_SHIFT` (layout 5) and the inserted rows (layout 6, current).
 */
export function legacyHouseTile(
  map: string,
  x: number,
  y: number,
  layout = 1,
): { map: string; x: number; y: number } {
  if (layout >= HOUSE_LAYOUT) return { map, x, y };
  if (layout === 5) return { map, ...houseTile5(x, y) };
  let at = { map, x, y };
  if (layout === 1) {
    at =
      map === HOUSE_MAP
        ? { map, x: x + 9, y: y + 2 + TIER_2_BAND }
        : { map: HOUSE_MAP, x, y: y + TIER_2_BAND };
  } else if (layout === 2) at = { map: HOUSE_MAP, x, y: y + TIER_2_BAND };
  if (layout < 4) at = { ...at, x: at.x + TIER_2_WIDEN };
  return {
    ...at,
    ...houseTile5(at.x + HOUSE_SHIFT.x, at.y + HOUSE_SHIFT.y),
  };
}

/** True once the house has its cellar stairs: tier 3. */
export function houseHasCellar(tier: number): boolean {
  return tier >= 3;
}

/** The id of the cellar map, its own small map and not a tier of the house. */
export const CELLAR_MAP = "cellar";

/** The gate on the house's stairs exit: it opens when the house reaches tier 3. */
export const CELLAR_OPEN = "cellar-open";

/** The condition under which the spouse room and its hall exist (note 85, from marriage). */
export const SPOUSE_HOLD = "spouse";

export { DIVORCE_CHEST_HOLD, DIVORCE_CHEST_TILE } from "./divorcechest";

/**
 * True while the player is married (the marriage state, note 12). The world
 * flag `spouse` still counts, so a debug flag works as before. `holdsOf`
 * (`worldflags.ts`) raises `spouse` for a marriage, so the map build sees it.
 */
export function houseSpouse(g: {
  flags?: string[];
  marriage?: { married: boolean };
  players?: { get(id: string): { marriage: { married: boolean } } };
}): boolean {
  // The farm house is the host's, so its spouse room follows the host's marriage on every screen.
  return (
    hostMarriage(g)?.married === true || g.flags?.includes(SPOUSE_HOLD) === true
  );
}

/** The house tier from which the renovations can be bought and show (note 85, "Renovations"). */
export const RENO_MIN_TIER = 2;

/**
 * The condition of the corner room's stair to the spouse room: the corner room
 * and a spouse together. A layer reads one name, so the combination is its own
 * hold (note 85, `corner-stairs`).
 */
export const CORNER_STAIRS_HOLD = "corner-stairs";

/** One renovation (note 85, "Renovations"). Content is `src/content/house-renos.json`. */
export interface Renovation {
  id: string;
  name: string;
  /** The carpenter's price in coin, a placeholder at Stardew's prices (`07_tuning_numbers.md`). */
  price: number;
  /** Another renovation this one is built on. */
  needs?: string;
}

export const RENOVATIONS = renoData as Renovation[];

export const renovationById = (
  id: string | undefined,
): Renovation | undefined => RENOVATIONS.find((r) => r.id === id);

/** The condition a renovation's layers are shown under. */
export const renoHold = (id: string): string => `reno-${id}`;

/**
 * The renovations a save may keep: known ids once, only from tier 2, and each
 * only if the one it needs is there. In the order of `RENOVATIONS`.
 */
export function validRenos(tier: number, ids: readonly unknown[]): string[] {
  if (tier < RENO_MIN_TIER) return [];
  const have = new Set(ids);
  return RENOVATIONS.filter(
    (r) => have.has(r.id) && (r.needs === undefined || have.has(r.needs)),
  ).map((r) => r.id);
}

/**
 * The conditions the house gives for gated exits and conditional layers at a
 * house tier: the cellar, the spouse room and one `reno-<id>` per renovation
 * built (`houseRenos`, from tier 2).
 */
export function houseHolds(
  tier: number,
  spouse = false,
  renos: readonly string[] = [],
): string[] {
  const built = validRenos(tier, renos);
  return [
    ...(houseHasCellar(tier) ? [CELLAR_OPEN] : []),
    ...(spouse ? [SPOUSE_HOLD] : []),
    ...built.map(renoHold),
    ...(spouse && built.includes("corner") ? [CORNER_STAIRS_HOLD] : []),
  ];
}

/**
 * The tiles a renovation adds, read from its layers on the house map (the
 * ground layer of `reno-<id>`, and for the corner room its stair to the spouse
 * room): `x,y` keys, so the layers stay the one source.
 */
export function renoArea(id: string): Set<string> {
  return layerArea(
    id === "corner"
      ? ["ground-reno-corner-t2", "ground-corner-stairs-t2"]
      : [`ground-reno-${id}-t2`],
  );
}

/** The `x,y` keys of every painted tile on the named house layers. */
function layerArea(names: readonly string[]): Set<string> {
  const json = mapFiles[HOUSE_MAP]!;
  const out = new Set<string>();
  for (const l of json.layers)
    if (names.includes(l.name) && l.data)
      l.data.forEach((v, i) => {
        if (v !== 0) out.add(`${i % json.width},${Math.floor(i / json.width)}`);
      });
  return out;
}

/** The tiles of the spouse room and its hall (the `spouse` ground layers, note 85). */
export const spouseRoomArea = (): Set<string> =>
  layerArea(["ground-spouse-t1", "ground-spouse-t2"]);

type RenoState = Pick<
  GameState,
  "houseTier" | "houseRenos" | "houseBuild" | "money" | "furniture" | "chests"
>;

/** Why a renovation cannot be ordered now, in words, or undefined if it can. */
export function renoOrderProblem(g: RenoState, id: string): string | undefined {
  const r = renovationById(id);
  if (!r) return "There is no such renovation.";
  if (g.houseRenos.includes(id))
    return `The ${r.name.toLowerCase()} is already built.`;
  if (g.houseTier < RENO_MIN_TIER)
    return "The carpenter will renovate once the upper floor is built.";
  if (g.houseBuild) return "The carpenter is already at work on the house.";
  if (r.needs !== undefined && !g.houseRenos.includes(r.needs))
    return `It needs the ${renovationById(r.needs)!.name.toLowerCase()} first.`;
  if (g.money < r.price) return `You need ${r.price - g.money}g more.`;
  return undefined;
}

/** Pay for a renovation. It is done at once, with no building days. False if it cannot. */
export function orderRenovation(g: RenoState, id: string): boolean {
  if (renoOrderProblem(g, id) !== undefined) return false;
  g.money -= renovationById(id)!.price;
  g.houseRenos = [...g.houseRenos, id];
  return true;
}

/** Why a renovation cannot be taken back, in words, or undefined if it can. */
export function renoRefundProblem(
  g: RenoState,
  id: string,
  map: string = HOUSE_MAP,
): string | undefined {
  if (!renovationById(id) || !g.houseRenos.includes(id))
    return "That is not built.";
  const on = RENOVATIONS.find(
    (o) => o.needs === id && g.houseRenos.includes(o.id),
  );
  if (on)
    return `Take back the ${on.name.toLowerCase()} first, it is built on this.`;
  const area = renoArea(id);
  const full =
    [...g.furniture.each(map)].some((f) =>
      footprintTiles(f.x, f.y, furnitureById(f.id), f.rot ?? 0).some((t) =>
        area.has(tileKey(t.x, t.y)),
      ),
    ) || [...g.chests.each(map)].some((c) => area.has(tileKey(c.x, c.y)));
  return full
    ? "Clear your furniture and chests out of the new area first."
    : undefined;
}

/** Take a renovation back and pay its price in full. The walls go back up. False if it cannot. */
export function refundRenovation(
  g: RenoState,
  id: string,
  map: string = HOUSE_MAP,
): boolean {
  if (renoRefundProblem(g, id, map) !== undefined) return false;
  g.money += renovationById(id)!.price;
  g.houseRenos = g.houseRenos.filter((x) => x !== id);
  return true;
}

/**
 * Where a loaded game puts the player. A resume record carries the tile where
 * the player stood (`at`); Continue puts them back there. A save from before
 * `at` that was made in the cellar still loads there, at the stairs. Anywhere
 * else a new morning starts at the farm's start (undefined). The cellar is
 * skipped if the stairs are no longer open.
 */
export function resumeAt(g: {
  resumeMap?: string;
  at?: { map: string; x: number; y: number };
  houseTier: number;
}): { map: string; entry: string; x?: number; y?: number } | undefined {
  const at = g.at;
  if (at && (at.map !== CELLAR_MAP || houseHasCellar(g.houseTier)))
    // The entry only serves if the tile turns out blocked (the map changed).
    return {
      map: at.map,
      entry: at.map === CELLAR_MAP ? "from_above" : "door",
      x: at.x,
      y: at.y,
    };
  return g.resumeMap === CELLAR_MAP && houseHasCellar(g.houseTier)
    ? { map: CELLAR_MAP, entry: "from_above" }
    : undefined;
}

/** True for any of the house interior maps. */
export function isHouseMap(id: string): boolean {
  return (
    id === HOUSE_MAP ||
    id.startsWith(`${HOUSE_MAP}-`) ||
    id.startsWith(`${HOUSE_MAP}@`)
  );
}

/** What an upgrade costs, to reach the tier at the same index plus one. */
export interface HouseUpgrade {
  coin: number;
  wood: number;
  /** Hardwood, from large stumps (`items.ts`). */
  hardwood: number;
}

/**
 * Tiers 1, 2 and 3 in order. Stardew's prices, placeholders for
 * `07_tuning_numbers.md`. Tier 2 asks for 100 hardwood, as Stardew does.
 */
export const HOUSE_UPGRADES: HouseUpgrade[] = [
  { coin: 10000, wood: 450, hardwood: 0 },
  { coin: 65000, wood: 0, hardwood: 100 },
  { coin: 100000, wood: 0, hardwood: 0 },
];

/** What each upgrade adds, for the carpenter's list. Index is the tier reached minus one. */
export const HOUSE_UPGRADE_NAMES = [
  "Kitchen and bedroom",
  "Upper floor",
  "Cellar stairs",
] as const;

/**
 * The line that says the empty room is for later (note 41), shown when tier 2
 * is ordered and again when it lands. The spare room only: the nursery has its
 * crib and child beds from tier 2 (note 85, #837).
 */
export const WAITING_ROOMS_LINE =
  "The carpenter says the spare room will be bare and tidy, for later.";

/** The item id of wood. Chopping trees and stumps gives it (`docs/design/43_wood_source.md`). */
export const WOOD = "wood";

/** Days the carpenter works on an upgrade. */
export const BUILD_DAYS = 3;

/** An upgrade being built: the tier it will reach and working days left. */
export interface HouseBuild {
  tier: number;
  daysLeft: number;
}

/** The next upgrade's price, or undefined if there is none to buy. */
export function nextUpgrade(tier: number): HouseUpgrade | undefined {
  return HOUSE_UPGRADES[tier];
}

/** Why the upgrade cannot be ordered now, in words, or undefined if it can. */
export function houseOrderProblem(g: GameState): string | undefined {
  if (g.houseBuild) return "The carpenter is already at work on the house.";
  if (g.animals.build)
    return `The carpenter is busy building your ${g.animals.build.building}.`;
  if (g.animals.siloDays > 0)
    return "The carpenter is busy building your silo.";
  if (pondDigging(g)) return "The carpenter is busy digging your pond.";
  const cost = nextUpgrade(g.houseTier);
  if (!cost) return "There is no further upgrade yet.";
  const missing: string[] = [];
  if (g.money < cost.coin) missing.push(`${cost.coin - g.money}g more`);
  const have = g.inventory.count(WOOD);
  if (cost.wood > 0 && have < cost.wood)
    missing.push(`${cost.wood - have} more wood`);
  const hard = g.inventory.count(HARDWOOD);
  if (cost.hardwood > 0 && hard < cost.hardwood)
    missing.push(`${cost.hardwood - hard} more hardwood`);
  return missing.length > 0 ? `You need ${missing.join(" and ")}.` : undefined;
}

/** Pay for the next upgrade and start the build. Returns false if it cannot. */
export function houseOrderUpgrade(g: GameState): boolean {
  if (houseOrderProblem(g) !== undefined) return false;
  const cost = nextUpgrade(g.houseTier)!;
  g.money -= cost.coin;
  if (cost.wood > 0) g.inventory.remove(WOOD, cost.wood);
  if (cost.hardwood > 0) g.inventory.remove(HARDWOOD, cost.hardwood);
  g.houseBuild = { tier: g.houseTier + 1, daysLeft: BUILD_DAYS };
  return true;
}

/**
 * Run one morning of the build, after the clock has moved to the new day. The
 * carpenter does not work on a festival day, so that morning does not count.
 * Returns true on the morning the new rooms open.
 */
export function advanceBuild(g: GameState): boolean {
  const build = g.houseBuild;
  if (!build || festivalDayToday(g.day.clock.day)) return false;
  build.daysLeft -= 1;
  if (build.daysLeft > 0) return false;
  g.houseTier = build.tier;
  g.houseBuild = undefined;
  return true;
}
