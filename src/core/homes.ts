// Homes in a game with several players (note 110): the host's farmhouse and each guest's cabin are the one
// `house` map, held once per owner under the instance id `house@<owner>` (the host's is plain `house`).
// This file reads a home's data, finds where a player wakes (the bed pieces, note 134). Free of Phaser and the DOM.
import { maps } from "../content/maps";
import { cabinOf, cabinSpawnTile, type Cabin, type CabinBuild } from "./cabins";
import {
  HOUSE_MAP,
  houseHolds,
  houseTile5,
  houseVisibleTier,
  validRenos,
} from "./house";
import { LOCAL_PLAYER, type PlayerId } from "./players";
import { bondOf } from "./playermarriage";
import type { GameState } from "./save";
import { footprintTiles, furnitureById, TURN_FACING } from "./furniture";

/** The instance id of an owner's home: the host's is `house`, a guest's `house@<their id>`. */
export function homeMapId(owner: PlayerId): string {
  return owner === LOCAL_PLAYER ? HOUSE_MAP : `${HOUSE_MAP}@${owner}`;
}

/** Whose home an instance id is, or undefined for any other map (the old tiered ids count as the host's). */
export function homeOwnerOf(mapId: string): PlayerId | undefined {
  if (mapId === HOUSE_MAP || mapId.startsWith(`${HOUSE_MAP}-`))
    return LOCAL_PLAYER;
  if (mapId.startsWith(`${HOUSE_MAP}@`)) {
    const key = mapId.slice(HOUSE_MAP.length + 1);
    return key === "" ? undefined : key;
  }
  return undefined;
}

/** What a home holds that the house map shows and the carpenter changes. */
export interface HomeData {
  owner: PlayerId;
  tier: number;
  renos: string[];
  build: CabinBuild | undefined;
}

/** The data of the home an instance id names, or undefined if there is no such home (a guest without a cabin). */
export function homeData(g: GameState, mapId: string): HomeData | undefined {
  const owner = homeOwnerOf(mapId);
  if (owner === undefined) return undefined;
  if (owner === LOCAL_PLAYER)
    return {
      owner,
      tier: g.houseTier,
      renos: g.houseRenos,
      build: g.houseBuild,
    };
  const c = g.cabins ? cabinOf(g.cabins, owner) : undefined;
  return c && { owner, tier: c.tier, renos: c.renos, build: c.build };
}

/** The tier layers a home shows (a cabin's interior grows as the farmhouse does). */
export function homeVisibleTier(g: GameState, mapId: string): number {
  return houseVisibleTier(homeData(g, mapId)?.tier ?? g.houseTier);
}

/**
 * The conditions an instance's layers are shown under: the cellar and the renovations of its owner. A guest's
 * spouse room is not built (note 110, "As built"), so a cabin never holds `spouse`.
 */
export function homeHoldsOf(
  g: GameState,
  mapId: string,
  spouse: boolean,
): string[] {
  const d = homeData(g, mapId);
  if (!d) return [];
  return houseHolds(d.tier, d.owner === LOCAL_PLAYER && spouse, d.renos);
}

/** The owner whose home a player lives in: the proposer's for a married pair (note 53, owner 2026-11-18). */
export function homeOwnerFor(g: GameState, key: PlayerId): PlayerId {
  const bond = bondOf(g.playerMarriage, key);
  return bond?.stage === "married" ? bond.proposer : key;
}

/** The instance id of the home a player lives in, or undefined when they have no cabin. */
export function ownHomeMap(g: GameState, key: PlayerId): string | undefined {
  const owner = homeOwnerFor(g, key);
  if (owner === LOCAL_PLAYER) return HOUSE_MAP;
  return g.cabins && cabinOf(g.cabins, owner) ? homeMapId(owner) : undefined;
}

/** Where a player goes home to on the farm: an entry, and a tile for a guest's cabin door. */
export interface HomeDoor {
  map: "farm";
  entry: string;
  at?: { x: number; y: number };
}

/**
 * The farm spot outside a player's own home (note 14, owner 2026-11-29, Stardew): the farmhouse door for the
 * host and their spouse, a guest's own cabin door otherwise. A guest without a cabin goes to the farmhouse door.
 */
export function homeDoor(g: GameState, key: PlayerId): HomeDoor {
  const owner = homeOwnerFor(g, key);
  const cabin =
    owner !== LOCAL_PLAYER && g.cabins ? cabinOf(g.cabins, owner) : undefined;
  return cabin
    ? { map: "farm", entry: "door", at: cabinSpawnTile(cabin) }
    : { map: "farm", entry: "from_house" };
}

/** The cabin a home instance is, if it is a guest's. */
export function cabinOfHome(g: GameState, mapId: string): Cabin | undefined {
  const owner = homeOwnerOf(mapId);
  return owner === undefined || owner === LOCAL_PLAYER || !g.cabins
    ? undefined
    : cabinOf(g.cabins, owner);
}

/**
 * The wake tile a home has when it holds no bed piece (note 134 ruling 4): the old default bed tile of the tier.
 * A plain coordinate, not a service.
 */
export function defaultBed(tier: number): { x: number; y: number } {
  const t = houseVisibleTier(tier);
  return t >= 1 ? houseTile5(46, 24) : houseTile5(40, 31);
}

/** A bed piece standing in a home: its anchor (top left), turn and the tiles it covers. */
export interface BedPiece {
  id: string;
  x: number;
  y: number;
  rot: number;
  tiles: { x: number; y: number }[];
}

/** The bed pieces standing in a home instance (note 134): furniture whose kind is `bed`. */
export function bedsIn(g: GameState, mapId: string): BedPiece[] {
  const out: BedPiece[] = [];
  for (const f of g.furniture.each(mapId)) {
    const def = furnitureById(f.id);
    if (def?.kind !== "bed") continue;
    const rot = f.rot ?? 0;
    out.push({
      id: f.id,
      x: f.x,
      y: f.y,
      rot,
      tiles: footprintTiles(f.x, f.y, def, rot),
    });
  }
  return out;
}

/** The bed piece whose footprint covers a tile of a home, or undefined. */
export function bedAt(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): BedPiece | undefined {
  return bedsIn(g, mapId).find((b) =>
    b.tiles.some((t) => t.x === x && t.y === y),
  );
}

/**
 * True when stepping on this tile of a home asks "Go to bed?" (note 134 ruling 2): it lies inside a bed
 * footprint. Any home counts; a visitor may sleep in any bed (note 110).
 */
export function bedPromptAt(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): boolean {
  return (
    homeData(g, mapId) !== undefined && bedAt(g, mapId, x, y) !== undefined
  );
}

/**
 * The tile a player lies on in a bed: the pillow end. The head is away from the way the piece faces
 * (`TURN_FACING`): top row, left column at turn 0; right column when facing left, bottom row facing up,
 * left column facing right.
 */
export function bedHead(b: BedPiece): { x: number; y: number } {
  const xs = b.tiles.map((t) => t.x);
  const ys = b.tiles.map((t) => t.y);
  const facing = TURN_FACING[b.rot % 4] ?? "down";
  const left = Math.min(...xs);
  const right = Math.max(...xs);
  const top = Math.min(...ys);
  const bottom = Math.max(...ys);
  if (facing === "left") return { x: right, y: top };
  if (facing === "up") return { x: left, y: bottom };
  return { x: left, y: top };
}

/** The tile of a home's door the player comes in by, for "nearest the door". */
function doorTile(g: GameState, mapId: string): { x: number; y: number } {
  const d = homeData(g, mapId);
  const holds = new Set(
    houseHolds(d?.tier ?? 0, false, validRenos(d?.tier ?? 0, d?.renos ?? [])),
  );
  const map = maps.getWith(HOUSE_MAP, holds, houseVisibleTier(d?.tier ?? 0));
  const e = map.entries.find((n) => n.name === "door") ?? map.entries[0];
  return e ? { x: e.x, y: e.y } : defaultBed(d?.tier ?? 0);
}

/**
 * The wake tile in an owner's home (note 134): the head of the bed anchored at `sleptAt` when it still stands,
 * else the head of the owner's bed nearest the door, else the plain default tile of their tier.
 */
export function bedOf(
  g: GameState,
  owner: PlayerId,
  sleptAt?: { x: number; y: number },
): { x: number; y: number } {
  const mapId = homeMapId(owner);
  const beds = bedsIn(g, mapId);
  const slept = sleptAt
    ? beds.find((b) => b.x === sleptAt.x && b.y === sleptAt.y)
    : undefined;
  if (slept) return bedHead(slept);
  if (beds.length) {
    const door = doorTile(g, mapId);
    const dist = (b: BedPiece) => {
      const h = bedHead(b);
      return (h.x - door.x) ** 2 + (h.y - door.y) ** 2;
    };
    const first = beds.reduce((a, b) => (dist(b) < dist(a) ? b : a));
    return bedHead(first);
  }
  return defaultBed(homeData(g, mapId)?.tier ?? 0);
}

/** Where a player wakes after sleeping in a home: that home owner's bed tile (note 110 rule 1, note 134). */
export function wakeSpot(
  g: GameState,
  mapId: string,
  sleptAt?: { x: number; y: number },
): { map: string; x: number; y: number } | undefined {
  const d = homeData(g, mapId);
  if (!d) return undefined;
  return { map: homeMapId(d.owner), ...bedOf(g, d.owner, sleptAt) };
}

/**
 * The tile a player stands on in the morning (note 134): below the foot of the bed whose head is at `spot`
 * (bottom row plus one, the head column), or the head tile itself when that tile is blocked or `spot` is
 * not a bed head (the no-bed default tile).
 */
export function standBelowBed(
  g: GameState,
  mapId: string,
  spot: { x: number; y: number },
): { x: number; y: number } {
  const bed = bedsIn(g, mapId).find((b) => {
    const h = bedHead(b);
    return h.x === spot.x && h.y === spot.y;
  });
  const d = homeData(g, mapId);
  if (!bed || !d) return { x: spot.x, y: spot.y };
  const below = {
    x: spot.x,
    y: Math.max(...bed.tiles.map((t) => t.y)) + 1,
  };
  const holds = new Set(houseHolds(d.tier, false, validRenos(d.tier, d.renos)));
  const map = maps.getWith(HOUSE_MAP, holds, houseVisibleTier(d.tier));
  const blocked =
    map.isBlocked(below.x, below.y) ||
    !!map.serviceAt(below.x, below.y) ||
    g.furniture.blocks(mapId, below.x, below.y);
  return blocked ? { x: spot.x, y: spot.y } : below;
}

/** `wakeSpot` as the tile the player stands on in the morning: below the foot of the bed (note 134). */
export function wakeStand(
  g: GameState,
  mapId: string,
  sleptAt?: { x: number; y: number },
): { map: string; x: number; y: number } | undefined {
  const w = wakeSpot(g, mapId, sleptAt);
  return w ? { map: w.map, ...standBelowBed(g, w.map, w) } : undefined;
}

/** Where a player wakes after passing out: their own home (note 110 rule 1). Undefined without one. */
export function ownWakeSpot(
  g: GameState,
  key: PlayerId,
  sleptAt?: { x: number; y: number },
): { map: string; x: number; y: number } | undefined {
  const map = ownHomeMap(g, key);
  return map ? wakeSpot(g, map, sleptAt) : undefined;
}

/** `ownWakeSpot` as the morning standing tile, below the foot of the bed (note 134). */
export function ownWakeStand(
  g: GameState,
  key: PlayerId,
  sleptAt?: { x: number; y: number },
): { map: string; x: number; y: number } | undefined {
  const map = ownHomeMap(g, key);
  return map ? wakeStand(g, map, sleptAt) : undefined;
}

/**
 * Why a player may not pick up or move a bed piece at a tile of a home, or undefined (note 134 ruling 3, note
 * 110): only the one who lives there. Other pieces and tiles are not this rule's business.
 */
export function bedOwnerProblem(
  g: GameState,
  by: PlayerId,
  mapId: string,
  x: number,
  y: number,
): string | undefined {
  if (!bedAt(g, mapId, x, y)) return undefined;
  const d = homeData(g, mapId);
  if (!d || homeOwnerFor(g, by) === d.owner || d.owner === by) return undefined;
  return "Only the one who lives here can move their bed.";
}

/** A spot on a home map as the tile a player stands on, and the pixels the scene stands them at. */
export interface HomeSpot {
  map: string;
  /** The tile. */
  x: number;
  y: number;
  /** The scene's pixels for a player standing there (`(x + 0.5) * ts`, `(y + 1) * ts - 2`). */
  px: number;
  py: number;
}

/** A wake spot with its pixels, for the host to move a player's last known position. */
export function spotPixels(s: { map: string; x: number; y: number }): HomeSpot {
  const ts = maps.get(HOUSE_MAP).tileSize;
  return { ...s, px: (s.x + 0.5) * ts, py: (s.y + 1) * ts - 2 };
}
