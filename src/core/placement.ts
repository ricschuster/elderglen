import {
  BARN_SITES,
  BUILDINGS,
  COOP_SITES,
  FOOTPRINTS,
  HAY,
  IRON_BAR,
  SILO_COST,
  isBuilt,
  orderBuilding,
  siteOf,
  tierOf,
  animalsIn,
  buildingProblem,
  orderSilo,
  siloProblem,
  type Building,
} from "./animals";
import { cabinDoorTile, cabinMailboxTile, cabinRect } from "./cabins";
import {
  GREENHOUSE_FOOTPRINT,
  greenhouseRepaired,
  GREENHOUSE_SITE,
  greenhouseRuinSite,
  greenhouseSite,
} from "./greenhouse";
import { newHorse } from "./horse";
import { HARDWOOD } from "./items";
import type { FarmMap } from "./map";
import { FARM_STORE } from "./mapstore";
import { pondRects } from "./pondsite";
import { ringKeeps } from "./ringspot";
import type { GameState } from "./save";
import { tileKey } from "./tilekey";

/**
 * Placing, moving and removing farm buildings
 * (`docs/design/60_building_placement.md`). Rules only, free of Phaser and the
 * DOM. The carpenter's placement screen asks these and shows the answers. The
 * coop, barn, stable and silo can be placed today; the well follows.
 */

/**
 * Everything the carpenter can stand somewhere: the three animal buildings, the
 * silo and the greenhouse. The greenhouse is not built or removed, only moved,
 * and it is the one that is not in the animals state.
 */
export type Placeable = Building | "silo" | "greenhouse";

const PLACEABLES: readonly Placeable[] = [
  ...(Object.keys(BUILDINGS) as Building[]),
  "silo",
  "greenhouse",
];

/** The footprint of a placeable, and its door tile's offset from the top left. */
function footprintOf(b: Placeable): {
  w: number;
  h: number;
  doorX: number;
  door: boolean;
} {
  return b === "greenhouse"
    ? { ...GREENHOUSE_FOOTPRINT, door: true }
    : FOOTPRINTS[b];
}

/** True if the tile in front of the door must stay free: every placeable but the silo. */
export const keepsFront = (b: Placeable): boolean => b !== "silo";

/** One tile that stops a building standing where the player pointed, and why. */
export interface Blocker {
  x: number;
  y: number;
  why: string;
}

interface Rect {
  x: number;
  y: number;
  w: number;
  h: number;
}

const inRect = (r: Rect, x: number, y: number) =>
  x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h;

/** Refund share of the gold and materials a building cost (note 60, placeholder for note 07). */
export const REFUND_SHARE = 0.5;

/** The names of the buildings, for the words on the screen. */
const NAME: Record<Placeable, string> = {
  coop: "coop",
  barn: "barn",
  stable: "stable",
  silo: "silo",
  greenhouse: "greenhouse",
};

/** The footprint a building covers with its top left on a tile. */
export function footprintAt(b: Placeable, x: number, y: number): Rect {
  const f = footprintOf(b);
  return { x, y, w: f.w, h: f.h };
}

/** The door tile of a building with its top left on a tile. It can be walked on. */
export function doorAt(b: Placeable, x: number, y: number) {
  const f = footprintOf(b);
  return { x: x + f.doorX, y: y + f.h - 1 };
}

/** True once a building stands. */
const stands = (g: GameState, b: Building | "silo"): boolean =>
  b === "silo" ? g.animals.silo : isBuilt(g.animals, b);

/** True once a building stands or is being built: it holds its spot. */
function holdsSpot(g: GameState, b: Building | "silo"): boolean {
  if (b === "silo") return g.animals.silo || g.animals.siloDays > 0;
  return isBuilt(g.animals, b) || g.animals.build?.building === b;
}

/** The footprint of a building that holds a spot on this map, if it does. */
export function placedFootprint(
  g: GameState,
  b: Placeable,
  mapId: string,
): Rect | undefined {
  if (b === "greenhouse") {
    if (!hasSites(mapId)) return undefined;
    const at = greenhouseSite(g);
    return footprintAt(b, at.x, at.y);
  }
  const s = siteOf(g, b, mapId);
  return s && holdsSpot(g, b) ? footprintAt(b, s.x, s.y) : undefined;
}

/** Every door of the map's buildings, so the corridor and clutter rules skip them. */
const BUILDING_EXITS: Record<string, Placeable> = {
  coop: "coop",
  barn: "barn",
  greenhouse: "greenhouse",
};

/**
 * The tiles a building may not cover: the exits of the map and one tile around
 * each (the front of a door), and the entries, counters and bins themselves,
 * so a building can never wall off a way out (note 60). The doors of the coop and barn are not counted: they
 * move with their building.
 */
export function reservedTiles(map: FarmMap): Map<string, string> {
  const out = new Map<string, string>();
  const ring = (r: Rect, why: string, margin = 1) => {
    for (let y = r.y - margin; y < r.y + r.h + margin; y++)
      for (let x = r.x - margin; x < r.x + r.w + margin; x++)
        out.set(tileKey(x, y), why);
  };
  for (const e of map.exits)
    if (!(e.id in BUILDING_EXITS)) ring(e, "the way out of the farm");
  for (const e of map.entries)
    if (
      !e.name.startsWith("from_coop") &&
      !e.name.startsWith("from_barn") &&
      !e.name.startsWith("from_greenhouse")
    )
      ring({ x: e.x, y: e.y, w: 1, h: 1 }, "where you arrive", 0);
  for (const s of map.services)
    ring({ x: s.x, y: s.y, w: 1, h: 1 }, "a counter", 0);
  return out;
}

/** The clutter on a tile that the player must clear first, or undefined if it is bare. */
export function clutterAt(
  g: GameState,
  x: number,
  y: number,
): string | undefined {
  if (ringKeeps(g, x, y)) return "the fairy ring";
  if (g.rocks.at(x, y)) return "a rock";
  const t = g.trees.at(x, y);
  if (t) return t.stump ? "a stump" : "a tree";
  if (g.fruitTrees.at(x, y)) return "a fruit tree";
  if (g.teaBushes.at(x, y)) return "a tea bush";
  if (g.weeds.at(x, y)) return "weeds";
  if (g.twigs.at(x, y)) return "a twig";
  // Empty tilled soil does not block: it is cleared under the building.
  if (g.farm.plotAt(x, y)?.crop) return "a growing crop";
  if (g.sprinklers.at(x, y)) return "a sprinkler";
  if (g.machines.at(x, y)) return "a machine";
  if (g.ground.at(x, y).length > 0) return "something on the ground";
  for (const f of g.forage.each()) if (f.x === x && f.y === y) return "forage";
  return undefined;
}

/** The footprints of the placed buildings on a map. */
export function buildingRects(g: GameState, mapId: string): Rect[] {
  const out: Rect[] = [];
  for (const b of PLACEABLES) {
    const r = placedFootprint(g, b, mapId);
    if (r) out.push(r);
  }
  return out;
}

/** The building whose door (or the stable's waiting spot) opens onto a tile, in words, or undefined. */
export function buildingFrontAt(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
  except?: Placeable,
): string | undefined {
  for (const b of PLACEABLES) {
    if (b === except || !keepsFront(b)) continue;
    const r = placedFootprint(g, b, mapId);
    if (!r) continue;
    const d = doorAt(b, r.x, r.y);
    if (x === d.x && y === d.y + 1) return `the door of your ${NAME[b]}`;
  }
  return undefined;
}

/** The cabin on a farm tile, or the cabin whose door or mailbox needs it, in words, or undefined (note 110). */
export function cabinAt(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): string | undefined {
  if (!hasSites(mapId)) return undefined;
  for (const c of g.cabins?.cabins ?? []) {
    if (inRect(cabinRect(c), x, y)) return "a cabin";
    const d = cabinDoorTile(c);
    const m = cabinMailboxTile(c);
    if ((x === d.x && y === d.y + 1) || (x === m.x && y === m.y))
      return "a cabin's door or mailbox";
  }
  return undefined;
}

/**
 * Every tile that stops `b` with its top left on (x, y), each with a reason.
 * Empty means the spot is free. The tile in front of the door counts too, so a
 * door never opens onto a wall. Moving a building ignores its own old spot.
 */
export function placementBlockers(
  g: GameState,
  map: FarmMap,
  mapId: string,
  b: Placeable,
  x: number,
  y: number,
): Blocker[] {
  const out: Blocker[] = [];
  const foot = footprintAt(b, x, y);
  const door = doorAt(b, x, y);
  const front = { x: door.x, y: door.y + 1 };
  const reserved = reservedTiles(map);
  const others = PLACEABLES.filter((o) => o !== b).map((o) => ({
    o,
    r: placedFootprint(g, o, mapId),
  }));
  const ponds = pondRects(g, mapId);
  /** What stands on a tile, or undefined if a building may cover it. */
  const reason = (tx: number, ty: number): string | undefined => {
    if (map.isBlocked(tx, ty)) return "water, a cliff or a wall";
    const near = reserved.get(tileKey(tx, ty));
    if (near) return `too close to ${near}`;
    for (const { o, r } of others) {
      if (r && inRect(r, tx, ty)) return `your ${NAME[o]}`;
    }
    const kept =
      buildingFrontAt(g, mapId, tx, ty, b) ?? cabinAt(g, mapId, tx, ty);
    if (kept) return kept;
    if (ponds.some((r) => inRect(r, tx, ty))) return "a fish pond";
    if (g.chests.at(mapId, tx, ty)) return "a chest";
    return clutterAt(g, tx, ty);
  };
  const check = (tx: number, ty: number) => {
    const why = reason(tx, ty);
    if (why) out.push({ x: tx, y: ty, why });
  };
  for (let ty = foot.y; ty < foot.y + foot.h; ty++)
    for (let tx = foot.x; tx < foot.x + foot.w; tx++) check(tx, ty);
  if (keepsFront(b)) check(front.x, front.y);
  if (out.length === 0) {
    const walled = wallsOffAnExit(g, map, mapId, b, foot);
    if (walled) out.push({ x: foot.x, y: foot.y, why: walled });
  }
  return out;
}

/** The tiles walkers cross: open ground with no building on it. */
function walkable(
  g: GameState,
  map: FarmMap,
  mapId: string,
  except: Placeable,
  extra: Rect | undefined,
) {
  const placed = PLACEABLES.filter((o) => o !== except).flatMap((o) => {
    const r = placedFootprint(g, o, mapId);
    return r
      ? [{ r, d: footprintOf(o).door ? doorAt(o, r.x, r.y) : undefined }]
      : [];
  });
  const ponds = pondRects(g, mapId);
  return (x: number, y: number): boolean => {
    if (map.isBlocked(x, y)) return false;
    if (ponds.some((r) => inRect(r, x, y))) return false;
    for (const { r, d } of placed)
      if (inRect(r, x, y) && !(d && x === d.x && y === d.y)) return false;
    return !(extra && inRect(extra, x, y));
  };
}

/** Tiles reached by walking from the map's entries, four ways. */
function reach(
  map: FarmMap,
  open: (x: number, y: number) => boolean,
): Set<string> {
  const seen = new Set<string>();
  const queue: { x: number; y: number }[] = [];
  for (const e of map.entries)
    if (open(e.x, e.y) && !seen.has(tileKey(e.x, e.y))) {
      seen.add(tileKey(e.x, e.y));
      queue.push({ x: e.x, y: e.y });
    }
  for (let i = 0; i < queue.length; i++) {
    const { x, y } = queue[i]!;
    for (const [dx, dy] of [
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
    ] as const) {
      const nx = x + dx;
      const ny = y + dy;
      const k = tileKey(nx, ny);
      if (seen.has(k) || !open(nx, ny)) continue;
      seen.add(k);
      queue.push({ x: nx, y: ny });
    }
  }
  return seen;
}

/**
 * The reason a building at this spot would cut the player off from an exit or
 * a counter that can be reached now, or undefined if it cuts nothing off.
 */
function wallsOffAnExit(
  g: GameState,
  map: FarmMap,
  mapId: string,
  b: Placeable,
  foot: Rect,
): string | undefined {
  const door = doorAt(b, foot.x, foot.y);
  const before = reach(map, walkable(g, map, mapId, b, undefined));
  const solid = walkable(g, map, mapId, b, foot);
  const after = reach(map, (x, y) =>
    footprintOf(b).door && x === door.x && y === door.y
      ? !map.isBlocked(x, y)
      : solid(x, y),
  );
  const near = (set: Set<string>, x: number, y: number) =>
    [
      [0, 0],
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
    ].some(([dx, dy]) => set.has(`${x + dx!},${y + dy!}`));
  for (const e of map.exits) {
    if (e.id in BUILDING_EXITS) continue;
    if (near(before, e.x, e.y) && !near(after, e.x, e.y))
      return "it would wall off a way out of the farm";
  }
  for (const s of map.services)
    if (near(before, s.x, s.y) && !near(after, s.x, s.y))
      return "it would wall off a counter";
  return undefined;
}

/** The first reason a spot is blocked, in words, or undefined if it is free. */
export function placementProblem(
  g: GameState,
  map: FarmMap,
  mapId: string,
  b: Placeable,
  x: number,
  y: number,
): string | undefined {
  if (!hasSites(mapId)) return "Buildings go on the farm.";
  if (x < 0 || y < 0) return "That is off the farm.";
  const found = placementBlockers(g, map, mapId, b, x, y);
  const first = found[0];
  if (!first) return undefined;
  return first.why.startsWith("it would")
    ? `That spot is no good: ${first.why}.`
    : `Something is in the way: ${first.why}.`;
}

/** Clear the empty tilled soil under a footprint. Only called once the spot is free, so no crop is there. */
export function clearSoilUnder(g: GameState, r: Rect): void {
  for (let y = r.y; y < r.y + r.h; y++)
    for (let x = r.x; x < r.x + r.w; x++) g.farm.clearEmpty(x, y);
}

/** Why a building or the silo cannot be ordered now (no spot yet), or undefined. */
export const orderProblem = (
  g: GameState,
  b: Building | "silo",
): string | undefined =>
  b === "silo" ? siloProblem(g) : buildingProblem(g, b);

/** Order a base building, standing on a chosen spot. False, with nothing paid, if it cannot be done. */
export function orderBuildingAt(
  g: GameState,
  map: FarmMap,
  mapId: string,
  b: Building | "silo",
  x: number,
  y: number,
): boolean {
  if (orderProblem(g, b) !== undefined) return false;
  if (placementProblem(g, map, mapId, b, x, y) !== undefined) return false;
  if (!(b === "silo" ? orderSilo(g) : orderBuilding(g, b))) return false;
  g.animals.sites[b] = { x, y };
  clearSoilUnder(g, footprintAt(b, x, y));
  return true;
}

/** Why a built building cannot be moved, or undefined if it can. */
export function moveProblem(g: GameState, b: Placeable): string | undefined {
  if (b === "greenhouse")
    return greenhouseRepaired(g)
      ? undefined
      : "The greenhouse is still a ruin. Finish the Larder bundles at the village hall first.";
  if (!stands(g, b))
    return holdsSpot(g, b)
      ? `The carpenter is still building your ${NAME[b]}.`
      : `You have no ${NAME[b]} to move.`;
  return undefined;
}

/**
 * Move a built building, free and at once. Its animals and contents stay in
 * it. The greenhouse keeps its soil, crops, sprinklers and trees: they are
 * stored by its own map, not by the farm's tiles.
 */
export function moveBuilding(
  g: GameState,
  map: FarmMap,
  mapId: string,
  b: Placeable,
  x: number,
  y: number,
): boolean {
  if (moveProblem(g, b) !== undefined) return false;
  if (placementProblem(g, map, mapId, b, x, y) !== undefined) return false;
  if (b === "greenhouse") g.greenhouseSite = { x, y };
  else g.animals.sites[b] = { x, y };
  clearSoilUnder(g, footprintAt(b, x, y));
  return true;
}

/** What the carpenter pays back for a building: half of what it and its upgrades cost, rounded down. */
export function refundOf(
  g: GameState,
  b: Building | "silo",
): {
  coin: number;
  wood: number;
  stone: number;
  hardwood: number;
  iron: number;
  /** The silo's own materials. */
  clay?: number;
  copper?: number;
} {
  if (b === "silo") {
    const half = (n: number) => Math.floor(n * REFUND_SHARE);
    return {
      coin: half(SILO_COST.coin),
      wood: 0,
      stone: half(SILO_COST.stone),
      hardwood: 0,
      iron: 0,
      clay: half(SILO_COST.clay),
      copper: half(SILO_COST["copper-bar"]),
    };
  }
  const info = BUILDINGS[b];
  const total = { iron: 0, hardwood: 0, ...info.cost };
  for (let t = 2; t <= tierOf(g.animals, b); t++) {
    const up = info.upgrades[t];
    if (!up) continue;
    total.coin += up.coin;
    total.wood += up.wood;
    total.stone += up.stone;
  }
  return {
    coin: Math.floor(total.coin * REFUND_SHARE),
    wood: Math.floor(total.wood * REFUND_SHARE),
    stone: Math.floor(total.stone * REFUND_SHARE),
    hardwood: Math.floor(total.hardwood * REFUND_SHARE),
    iron: Math.floor(total.iron * REFUND_SHARE),
  };
}

/** Why a building cannot be removed now, or undefined if it can. */
export function removeProblem(
  g: GameState,
  b: Building | "silo",
): string | undefined {
  if (b === "silo") return siloRemoveProblem(g);
  const info = BUILDINGS[b];
  if (!isBuilt(g.animals, b)) return `You have no ${info.noun} to remove.`;
  if (g.animals.build?.building === b)
    return `The carpenter is working on your ${info.noun}.`;
  const n = animalsIn(g, b).length;
  if (n > 0)
    return `Your ${info.noun} has ${n} ${n === 1 ? "animal" : "animals"} in it. Sell or move them first.`;
  if (b === "coop" && g.animals.incubator)
    return "There is an egg in the incubator. Wait for it to hatch.";
  const r = refundOf(g, b);
  if (
    g.inventory.room("wood") < r.wood ||
    g.inventory.room(HARDWOOD) < r.hardwood ||
    g.inventory.room("stone") < r.stone ||
    g.inventory.room(IRON_BAR) < r.iron
  )
    return b === "stable"
      ? "Make room in your pack for the hardwood and iron bars."
      : "Make room in your pack for the wood and stone.";
  if (
    (b === "coop" || b === "barn") &&
    g.inventory.room(HAY) < g.animals.bench[b]
  )
    return "Make room in your pack for the hay on the bench.";
  return undefined;
}

/**
 * Hay leaves a silo only for the animals: fed from it, or taken from the hopper
 * for the bench (note 167). So a silo with hay stays, and nothing is lost (note 23).
 */
function siloRemoveProblem(g: GameState): string | undefined {
  if (!g.animals.silo)
    return g.animals.siloDays > 0
      ? "The carpenter is still building your silo."
      : "You have no silo to remove.";
  if (g.animals.hay > 0)
    return `Your silo holds ${g.animals.hay} hay. Only feeding animals empties it.`;
  const r = refundOf(g, "silo");
  if (
    g.inventory.room("stone") < r.stone ||
    g.inventory.room("clay") < r.clay! ||
    g.inventory.room("copper-bar") < r.copper!
  )
    return "Make room in your pack for the stone, clay and copper bars.";
  return undefined;
}

/** Take a building down and pay the refund. False, with nothing changed, if it cannot be removed. */
export function removeBuilding(g: GameState, b: Building | "silo"): boolean {
  if (removeProblem(g, b) !== undefined) return false;
  const r = refundOf(g, b);
  g.money += r.coin;
  g.inventory.add("wood", r.wood);
  g.inventory.add(HARDWOOD, r.hardwood);
  g.inventory.add("stone", r.stone);
  g.inventory.add(IRON_BAR, r.iron);
  if (r.clay) g.inventory.add("clay", r.clay);
  if (r.copper) g.inventory.add("copper-bar", r.copper);
  if (b === "silo") {
    g.animals.silo = false;
  } else if (b === "coop") {
    g.animals.coopBuilt = false;
    g.animals.tier = 1;
  } else if (b === "stable") {
    // The horse goes with the stable (note 59).
    g.animals.stableBuilt = false;
    g.animals.horse = newHorse();
    g.animals.mounted = false;
  } else {
    g.animals.barnBuilt = false;
    g.animals.barnTier = 1;
  }
  delete g.animals.sites[b];
  // The hay on its bench comes back (nothing is lost, note 23).
  if (b === "coop" || b === "barn") {
    if (g.animals.bench[b] > 0) g.inventory.add(HAY, g.animals.bench[b]);
    g.animals.bench[b] = 0;
  }
  return true;
}

/**
 * The farm map with the coop and barn doors moved to where the buildings
 * stand, and the greenhouse walled off where it stands. Every other map comes
 * back as it is.
 */
export function mapWithDoors(
  g: GameState,
  map: FarmMap,
  mapId: string,
): FarmMap {
  let out = map;
  for (const b of ["coop", "barn"] as const) {
    const s = siteOf(g, b, mapId);
    if (!s) continue;
    out = out.withDoor(b, `from_${b}`, doorAt(b, s.x, s.y));
  }
  // The greenhouse always stands, ruin or repaired: it walls off its footprint.
  if (hasSites(mapId)) {
    const at = greenhouseSite(g);
    const door = doorAt("greenhouse", at.x, at.y);
    // The ruin site is tillable once the greenhouse has moved off it. The
    // current footprint is walled and made untillable just after.
    const ruin = greenhouseRuinSite(g.farmType);
    if (at.x !== ruin.x || at.y !== ruin.y)
      out = out.withSoil({
        ...ruin,
        w: GREENHOUSE_SITE.w,
        h: GREENHOUSE_SITE.h,
      });
    out = out
      .withDoor("greenhouse", "from_greenhouse", door)
      .withBuilding(footprintAt("greenhouse", at.x, at.y), door);
  }
  return out;
}

/** Whether a map id has a fixed coop or barn site, so the screen can place there. */
export function hasSites(mapId: string): boolean {
  return mapId in COOP_SITES && mapId in BARN_SITES;
}

/**
 * What already stands on a farm tile, in words, or undefined when it is bare: everything a building
 * minds, and also chests, lights, casks, ponds, buildings, cabins and dug soil.
 */
export function standingAt(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): string | undefined {
  const clutter = clutterAt(g, x, y);
  if (clutter) return clutter;
  if (g.chests.onFarm(x, y)) return "a chest";
  if (g.placed.covering(FARM_STORE, x, y)) return "something you placed";
  if (g.casks.at(x, y, mapId)) return "a cask";
  if (g.farm.plotAt(x, y)) return "tilled soil";
  if (pondRects(g, mapId).some((r) => inRect(r, x, y))) return "a fish pond";
  for (const o of PLACEABLES) {
    const r = placedFootprint(g, o, mapId);
    if (r && inRect(r, x, y)) return `your ${NAME[o]}`;
  }
  return cabinAt(g, mapId, x, y);
}
