/**
 * The dresser (note 169, rulings 4, 8 and 10): a piece of furniture that holds hats, clothes, rings and boots, as
 * many as you like. Every home starts with one, and the pieces an old save kept in a list of their own move into it.
 * Free of Phaser and the DOM.
 */
import { asPlayer } from "./asplayer";
import { isWearable, ringById, bootsById, RING_SLOTS } from "./equipment";
import {
  canStand,
  footprintTiles,
  furnitureById,
  isDresser,
  type PlacedFurniture,
  type Tile,
} from "./furniture";
import { wearParts, isWearKind, WEAR_KINDS, type WearKind } from "./hats";
import { homeMapOf } from "./homeplace";
import { bedsIn, homeData, homeMapId, ownHomeMap } from "./homes";
import { houseTile5 } from "./house";
import { houseWindowAt } from "./house-windows";
import { lightAt } from "./lights";
import { addLost } from "./lostfound";
import type { FarmMap } from "./map";
import { LOCAL_PLAYER, type PlayerId } from "./players";
import type { Intent } from "./protocol";
import type { GameState } from "./save";
import { hasFlag, setFlag } from "./worldflags";

/** The dresser every home starts with. */
export const DRESSER = "pine-wardrobe";

/** Its place in the start room: against the back wall, beside the hearth. */
export const DRESSER_SPOT = { x: 38, y: houseTile5(38, 24).y };

/** A tile a dresser covers, as an intent names it. */
export interface DresserRef {
  map: string;
  x: number;
  y: number;
}

/** The dresser covering a tile, if the piece there is one. */
export function dresserAt(
  g: GameState,
  ref: DresserRef,
): PlacedFurniture | undefined {
  const p = g.furniture.pieceAt(ref.map, ref.x, ref.y);
  return p && isDresser(p.id) ? p : undefined;
}

/** What a dresser holds, as item ids in the order they were put in. */
export const dresserItems = (p: PlacedFurniture): string[] => [
  ...(p.holds ?? []),
];

const NO_DRESSER = "There is no dresser here.";
const NOT_THERE = "That is not in the dresser.";

function store(p: PlacedFurniture, item: string): void {
  (p.holds ??= []).push(item);
}

function drop(p: PlacedFurniture, item: string): boolean {
  const at = p.holds?.indexOf(item) ?? -1;
  if (at < 0) return false;
  p.holds!.splice(at, 1);
  if (p.holds!.length === 0) delete p.holds;
  return true;
}

/** The order the screen shows kinds in. */
const kindRank = (item: string): number => {
  const kind = wearParts(item)?.kind;
  if (kind) return kind === "hat" ? 0 : kind === "shirt" ? 1 : 2;
  return bootsById(item) ? 3 : 4;
};

/** A dresser's pieces as its screen shows them: by kind, each one its own cell, two alike as two. */
export const dresserCells = (p: PlacedFurniture): string[] =>
  dresserItems(p).sort((a, b) => kindRank(a) - kindRank(b));

/** One thing the acting player can put away: worn (with its slot) or in the pack. */
export interface OwnPiece {
  item: string;
  slot?: WornSlot;
}

/** What the acting player can put away: first what is worn, then the pack's hats, clothes, rings and boots. */
export function ownPieces(g: GameState): OwnPiece[] {
  const out: OwnPiece[] = [];
  const add = (item: string | undefined, slot: WornSlot) => {
    if (item) out.push({ item, slot });
  };
  for (const kind of WEAR_KINDS) add(g.wardrobe.wornItem(kind), kind);
  add(g.equipment.wornBoots(), "boots");
  g.equipment.worn().forEach(add);
  const packed: string[] = [];
  for (let i = 0; i < g.inventory.size; i++) {
    const id = g.inventory.slot(i)?.id;
    if (id && isWearable(id)) packed.push(id);
  }
  packed.sort((a, b) => kindRank(a) - kindRank(b));
  return [...out, ...packed.map((item) => ({ item }))];
}

/** A slot beside the farmer: a ring slot, the boots, or a hat, shirt or trousers. */
export type WornSlot = number | "boots" | WearKind;

const isWornSlot = (v: unknown): v is WornSlot =>
  v === "boots" ||
  isWearKind(v) ||
  (typeof v === "number" && Number.isInteger(v) && v >= 0 && v < RING_SLOTS);

/** Set a slot of any kind, returning what was in it. */
const swapWorn = (g: GameState, slot: WornSlot, item: string | undefined) =>
  isWearKind(slot)
    ? g.wardrobe.setWorn(slot, item)
    : g.equipment.setWorn(slot, item);

/** Put one thing from the pack away. Returns why not. */
export function putInDresser(
  g: GameState,
  ref: DresserRef,
  item: string,
): string | undefined {
  const p = dresserAt(g, ref);
  if (!p) return NO_DRESSER;
  if (!isWearable(item))
    return "A dresser holds only hats, clothes, rings and boots.";
  if (!g.inventory.remove(item, 1)) return "You do not have that.";
  g.wardrobe.note(item);
  store(p, item);
  return undefined;
}

/** Take what is worn in a slot off and put it away. */
export function putWornInDresser(
  g: GameState,
  ref: DresserRef,
  slot: WornSlot,
): string | undefined {
  const p = dresserAt(g, ref);
  if (!p) return NO_DRESSER;
  const was = swapWorn(g, slot, undefined);
  if (!was) return "You are not wearing one.";
  store(p, was);
  return undefined;
}

/** Take one thing out into the pack. Returns why not. */
export function takeFromDresser(
  g: GameState,
  ref: DresserRef,
  item: string,
): string | undefined {
  const p = dresserAt(g, ref);
  if (!p) return NO_DRESSER;
  if (!p.holds?.includes(item)) return NOT_THERE;
  if (!g.inventory.add(item, 1)) return "The pack is full.";
  drop(p, item);
  g.wardrobe.note(item);
  return undefined;
}

/**
 * Wear something straight from the dresser; what was worn goes in its place. A ring takes `slot`, or the first
 * free one, or the first.
 */
export function wearFromDresser(
  g: GameState,
  ref: DresserRef,
  item: string,
  slot?: WornSlot,
): string | undefined {
  const p = dresserAt(g, ref);
  if (!p) return NO_DRESSER;
  if (!p.holds?.includes(item)) return NOT_THERE;
  const own = ownSlot(g, item, slot);
  if (own === undefined) return "That cannot be worn.";
  drop(p, item);
  const was = swapWorn(g, own, item);
  if (was) store(p, was);
  return undefined;
}

/** The slot an item goes in, undefined when it does not fit the one asked for. */
function ownSlot(
  g: GameState,
  item: string,
  asked: WornSlot | undefined,
): WornSlot | undefined {
  if (ringById(item)) {
    if (typeof asked === "number") return asked;
    return asked === undefined
      ? Math.max(
          0,
          g.equipment.worn().findIndex((r) => r === undefined),
        )
      : undefined;
  }
  const own = bootsById(item) ? "boots" : wearParts(item)?.kind;
  return asked === undefined || asked === own ? own : undefined;
}

/** The intents of the dresser's screen, each with `dresser: {map, x, y}`. */
export const DRESSER_KINDS: readonly string[] = [
  "dresser-put",
  "dresser-take",
  "dresser-wear",
];

/** The dresser tile an intent names, from its `dresser` field. */
export function dresserRef(intent: Intent): DresserRef | undefined {
  const r = intent.dresser as Partial<DresserRef> | null | undefined;
  return typeof r?.map === "string" &&
    Number.isInteger(r.x) &&
    Number.isInteger(r.y)
    ? { map: r.map, x: r.x!, y: r.y! }
    : undefined;
}

/**
 * Apply `dresser-put {item}` or `{slot}` (the worn piece), `dresser-take {item}` or `dresser-wear {item, slot?}`
 * as the sender. `null` when the kind is not one of these.
 */
export function applyDresser(
  g: GameState,
  by: PlayerId,
  intent: Intent,
): string | undefined | null {
  if (!DRESSER_KINDS.includes(intent.kind)) return null;
  const ref = dresserRef(intent);
  const { item, slot } = intent;
  const named = typeof item === "string" && item.length < 80;
  if (!ref || (slot !== undefined && !isWornSlot(slot)))
    return `bad ${intent.kind}`;
  return asPlayer(g, by, () => {
    if (intent.kind === "dresser-put" && !named && slot !== undefined)
      return putWornInDresser(g, ref, slot as WornSlot);
    if (!named) return `bad ${intent.kind}`;
    if (intent.kind === "dresser-put") return putInDresser(g, ref, item);
    if (intent.kind === "dresser-take") return takeFromDresser(g, ref, item);
    return wearFromDresser(g, ref, item, slot as WornSlot | undefined);
  });
}

// ---- one in every home

const near4 = (t: Tile): Tile[] => [
  { x: t.x, y: t.y - 1 },
  { x: t.x, y: t.y + 1 },
  { x: t.x - 1, y: t.y },
  { x: t.x + 1, y: t.y },
];
const keyOf = (t: Tile): string => `${t.x},${t.y}`;

/** The floor a player can walk to from the door, with `shut` tiles taken as blocked. */
function walkable(
  g: GameState,
  map: FarmMap,
  mapId: string,
  shut: ReadonlySet<string>,
): Map<string, Tile> {
  const free = (t: Tile): boolean => {
    if (map.isBlocked(t.x, t.y)) return false;
    const piece = g.furniture.pieceAt(mapId, t.x, t.y);
    return (
      t.x >= 0 &&
      t.y >= 0 &&
      t.x < map.width &&
      t.y < map.height &&
      !shut.has(keyOf(t)) &&
      (!piece || furnitureById(piece.id)?.kind === "bed") &&
      !g.chests.get(mapId, t.x, t.y) &&
      !lightAt(g, mapId, t.x, t.y) &&
      !g.indoorMachines.get(t.x, t.y, mapId) &&
      !g.casks.at(t.x, t.y, mapId)
    );
  };
  const seen = new Map<string, Tile>();
  const queue: Tile[] = map.entries.filter(free);
  for (const t of queue) seen.set(keyOf(t), t);
  for (let t = queue.pop(); t; t = queue.pop())
    for (const n of near4(t))
      if (!seen.has(keyOf(n)) && free(n)) {
        seen.set(keyOf(n), n);
        queue.push(n);
      }
  return seen;
}

/**
 * The free place for a home's dresser nearest its own spot. First choice: against a back wall with no window or
 * wall piece above. Then beside any wall. It always has floor in front to stand on, keeps off doors and beds, and
 * shuts nothing off: every other tile, and everything that could be reached before, still can be.
 */
function dresserSpot(
  g: GameState,
  map: FarmMap,
  mapId: string,
): Tile | undefined {
  const def = furnitureById(DRESSER);
  const before = walkable(g, map, mapId, new Set());
  const doors = [...map.entries, ...map.exits];
  const beds = bedsIn(g, mapId).flatMap((b) => b.tiles);
  const close = (t: Tile, others: readonly Tile[]): boolean =>
    others.some((o) => Math.abs(o.x - t.x) <= 1 && Math.abs(o.y - t.y) <= 1);
  /** Tiles that cannot be walked on but can be stood beside: what is used from there. */
  const beside = (walk: ReadonlyMap<string, Tile>, t: Tile): boolean =>
    near4(t).some((n) => walk.has(keyOf(n)));
  const edge = new Map(
    [...before.values()].flatMap(near4).map((t) => [keyOf(t), t]),
  );
  const used = [...edge.values()].filter(
    (t) => !before.has(keyOf(t)) && usable(g, map, mapId, t),
  );
  const fits = (at: Tile): boolean => {
    const tiles = footprintTiles(at.x, at.y, def, 0);
    if (!canStand(g, map, mapId, at.x, at.y, DRESSER)) return false;
    if (tiles.some((t) => !before.has(keyOf(t)))) return false;
    if (tiles.some((t) => close(t, doors) || close(t, beds))) return false;
    const shut = new Set(tiles.map(keyOf));
    const after = walkable(g, map, mapId, shut);
    return (
      after.size === before.size - tiles.length &&
      tiles.every((t) => after.has(keyOf({ x: t.x, y: t.y + 1 }))) &&
      used.every((t) => beside(after, t))
    );
  };
  const tier = homeData(g, mapId)!.tier;
  const wallFree = (t: Tile): boolean =>
    map.isBackWall(t.x, t.y - 1) &&
    !g.furniture.wallAt(mapId, t.x, t.y - 1) &&
    !houseWindowAt(mapId, tier, t.x, t.y - 1);
  const wallBeside = (at: Tile): boolean =>
    footprintTiles(at.x, at.y, def, 0).some((t) =>
      near4(t).some(
        (n) => map.isBlocked(n.x, n.y) && !g.furniture.wallAt(mapId, n.x, n.y),
      ),
    );
  const far = (t: Tile): number =>
    (t.x - DRESSER_SPOT.x) ** 2 + (t.y - DRESSER_SPOT.y) ** 2;
  const spots = [...before.values()].sort(
    (a, b) => far(a) - far(b) || a.y - b.y || a.x - b.x,
  );
  return (
    spots.find(
      (s) => footprintTiles(s.x, s.y, def, 0).every(wallFree) && fits(s),
    ) ?? spots.find((s) => wallBeside(s) && fits(s))
  );
}

/** Something a player uses from the tile beside it: a service, or anything that was stood there. */
const usable = (g: GameState, map: FarmMap, mapId: string, t: Tile): boolean =>
  !!map.serviceAt(t.x, t.y) ||
  g.furniture.at(mapId, t.x, t.y) !== undefined ||
  !!g.chests.get(mapId, t.x, t.y) ||
  !!lightAt(g, mapId, t.x, t.y) ||
  !!g.indoorMachines.get(t.x, t.y, mapId) ||
  !!g.casks.at(t.x, t.y, mapId);

const dresserFlag = (owner: PlayerId): string => `dresser-${owner}`;

/** With no free spot the dresser comes by letter, which keeps it until the pack has room, as the mirror does. */
function postDresser(g: GameState, owner: PlayerId): void {
  const mail = g.players.get(owner).mail;
  const day = g.day.clock.day;
  mail.queue("first-dresser", day, {
    id: "first-dresser",
    sender: "The carpenter",
    title: "A dresser",
    body: "Every house should have a dresser for hats and clothes, so here is yours. I could not find a clear spot by a wall, so put it where you like. If you had hats or clothes put away and your house has no dresser yet, they are safe in the lost and found box at the village hall.",
    trigger: { kind: "event", event: "first-dresser" },
    attachment: { items: [{ id: DRESSER, count: 1 }] },
  });
  mail.deliver(day);
}

/**
 * Give every home its dresser, once: the farmhouse and each cabin with an owner. Nothing of the player's is moved.
 * Safe to call at any time.
 */
export function giveDressers(g: GameState): void {
  const owners = [
    LOCAL_PLAYER,
    ...(g.cabins?.cabins ?? []).flatMap((c) => c.ownerKey ?? []),
  ];
  for (const owner of owners) {
    const mapId = homeMapId(owner);
    const flag = dresserFlag(owner);
    if (hasFlag(g, flag) || !homeData(g, mapId) || !g.players.has(owner))
      continue;
    setFlag(g, flag);
    const spot = dresserSpot(g, homeMapOf(g, mapId)!, mapId);
    if (spot) g.furniture.add(mapId, spot.x, spot.y, DRESSER);
    else postDresser(g, owner);
  }
}

/** A dresser in the home a player lives in, if there is one. */
export function homeDresser(
  g: GameState,
  by: PlayerId,
): PlacedFurniture | undefined {
  const own = homeMapId(by);
  const mapId = homeData(g, own) ? own : ownHomeMap(g, by);
  if (mapId === undefined) return undefined;
  for (const p of g.furniture.each(mapId)) if (isDresser(p.id)) return p;
  return undefined;
}

/**
 * Move what each player of an old save had put away into a dresser of their own home (ruling 8). In a home with no
 * dresser and no room for one, or for a guest without a home, the pieces go to the player's lost and found box at
 * the village hall, which has no limit. Each list is handed over once, so a second call changes nothing.
 */
export function moveOldWardrobes(g: GameState): void {
  for (const player of g.players.each()) {
    const pieces = player.wardrobe.takeOld();
    if (pieces.length === 0) continue;
    const dresser = homeDresser(g, player.id);
    for (const item of pieces)
      if (dresser) store(dresser, item);
      else addLost(g, player.id, item, 1);
  }
}
