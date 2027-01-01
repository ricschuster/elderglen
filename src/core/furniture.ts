import { isFarmMap } from "./farmtypes";
import { isKeepsake } from "./keepsakes";
import { ringKeeps } from "./ringspot";
import furnitureData from "../content/furniture.json";
import type { Outcome } from "./actions";
import { HOUSE_LAYOUT, houseTile5, isHouseMap, legacyHouseTile } from "./house";
import { houseWindowAt } from "./house-windows";
import type { FarmMap } from "./map";
import { isWearable } from "./equipment";
import { itemById } from "./items";
import { peopleOf, type People } from "./look";
import type { Facing } from "./movement";
import { splitQuality } from "./quality";
import { isToolId } from "./toolitems";
import type { GameState } from "./save";

/**
 * Furniture (`docs/design/10_customisation.md`): one tile pieces placed in the
 * house. A piece is a backpack item (its id is the item id) that is stood on
 * the faced tile with the Use button and taken up with Action or the hand.
 * Furniture is bought from the carpenter, cannot be sold, and snaps to the
 * tile grid with no stacking. Rugs lie flat and can be walked on. Content is
 * `src/content/furniture.json`. Pure rules.
 */
export interface FurnitureDef {
  id: string;
  name: string;
  /** A line for the item tip (the heart gifts). Absent: the tip says that it is not for sale. */
  description?: string;
  /** The carpenter's price, a placeholder. */
  price: number;
  /** Placeholder colour as `#rrggbb`. */
  color: string;
  /** A wall piece hangs on the back wall row of a room, never turns and never blocks (note 130 F3). */
  wall?: boolean;
  /** A rug is walked on and does not block. */
  rug?: boolean;
  /** Sold only at a festival counter, never by the carpenter. */
  festival?: boolean;
  /** Sold only from the Furniture Catalogue (note 41), never in the daily pick. */
  catalogue?: boolean;
  /** A crafting station: Action on it opens crafting with the chests beside it (note 34). Always sold, never in the daily pick. */
  station?: "workbench";
  /** The Furniture Catalogue itself: placed in the house, Action on it gives copies at 0g. Bought once, never listed. */
  catalogueBook?: boolean;
  /** Which people's catalogue a catalogue book is (note 130, ruling 7); the Brimmer one is the original `furniture-catalogue`. */
  catalogueStyle?: FurnitureStyle;
  /** A keepsake that only mail brings (note 39): never sold, never in the catalogue. */
  keepsake?: boolean;
  /** What the piece is: chair, seat, table, bed, rug, lamp, window, painting, plant, shelf, dresser, hearth, deco, station, book, keepsake (note 130). */
  kind?: string;
  /** Width and depth in tiles at turn 0 (default 1 by 1). */
  size?: [number, number];
  /** How many ways it turns: 0 one way (default), 2 or 4 (note 130). */
  turns?: 0 | 2 | 4;
  /** Glow radius in tiles through the light map: a lamp burns at night, a hearth only while lit by hand (note 130, ruling 8). */
  light?: number;
  /**
   * The people whose look the piece has (note 130, ruling 5): human country, Brimmer, elf, dwarf or wizard.
   * Unset on festival pieces, the workbench, keepsakes and the catalogue book.
   */
  style?: FurnitureStyle;
}

/** The five furniture styles, one per people (note 130, ruling 5). */
export type FurnitureStyle = "human" | "brimmer" | "elf" | "dwarf" | "wizard";

/** The ten kinds every style's core set covers (note 130, ruling 6). */
export const CORE_KINDS = [
  "chair",
  "table",
  "bed",
  "rug",
  "lamp",
  "window",
  "painting",
  "shelf",
  "plant",
  "hearth",
] as const;

export const FURNITURE = furnitureData as FurnitureDef[];

export function furnitureById(
  id: string | undefined,
): FurnitureDef | undefined {
  return FURNITURE.find((f) => f.id === id);
}

export interface PlacedFurniture {
  map: string;
  x: number;
  y: number;
  id: string;
  /** Quarter turns, 1 to 3; omitted at 0 so older saves read the same. */
  rot?: number;
  /** The backpack item shown on a table, if any (note 130, ruling 8). */
  item?: string;
  /** A hearth lit by hand; omitted when out. */
  lit?: boolean;
  /** What a dresser holds, as item ids with no limit (note 169); omitted when empty. */
  holds?: string[];
}

/** True for a piece that holds hats, clothes, rings and boots (note 169). */
export const isDresser = (id: string | undefined): boolean =>
  furnitureById(id)?.kind === "dresser";

/** A piece and all that is on or in it, as item ids: what is owed when it is taken away. */
export const itemsOfPiece = (p: PlacedFurniture): string[] => [
  p.id,
  ...(p.item ? [p.item] : []),
  ...(p.holds ?? []),
];

/** Whose home a house map is: every old tiered map is the farmhouse, a cabin is its own. */
const homeKey = (map: string): string => (map.includes("@") ? map : "");

export interface Tile {
  x: number;
  y: number;
}

/** Width and depth of a piece at a turn: an odd turn swaps them. */
export function footprintSize(
  def: FurnitureDef | undefined,
  rot: number,
): [number, number] {
  const [w, d] = def?.size ?? [1, 1];
  return rot % 2 === 1 ? [d, w] : [w, d];
}

/** Every tile a piece covers; (x, y) is the top left tile. */
export function footprintTiles(
  x: number,
  y: number,
  def: FurnitureDef | undefined,
  rot: number,
): Tile[] {
  const [w, d] = footprintSize(def, rot);
  const out: Tile[] = [];
  for (let dy = 0; dy < d; dy++)
    for (let dx = 0; dx < w; dx++) out.push({ x: x + dx, y: y + dy });
  return out;
}

/**
 * The anchor (top left tile) of a footprint of `w` by `d` (already turned) that
 * runs away from the player: facing up the faced tile is its bottom left, facing
 * down or right its top left, facing left its top right.
 */
export function anchorFromFaced(
  faced: Tile,
  facing: Facing,
  w: number,
  d: number,
): Tile {
  if (facing === "up") return { x: faced.x, y: faced.y - (d - 1) };
  if (facing === "left") return { x: faced.x - (w - 1), y: faced.y };
  return { x: faced.x, y: faced.y };
}

/** True when the piece can take this turn. */
export function canTurnTo(def: FurnitureDef | undefined, rot: number): boolean {
  return (
    Number.isInteger(rot) &&
    rot >= 0 &&
    rot < (def?.wall ? 1 : Math.max(def?.turns ?? 0, 1))
  );
}

/**
 * The way a piece faces at each turn, clockwise from the front: turn 0 faces down (south, towards
 * the viewer), 1 left (west), 2 up (north), 3 right (east). A piece that turns 2 ways uses the first two.
 */
export const TURN_FACING: readonly Facing[] = ["down", "left", "up", "right"];

/** The turn after `rot` that the piece can take (0 for one that does not turn). */
export function nextTurn(def: FurnitureDef | undefined, rot: number): number {
  const n = Math.max(def?.turns ?? 0, 1);
  return (rot + 1) % n;
}

/** True for an item id a table may show: a known item that is not furniture or a tool. */
function validShown(id: string): boolean {
  return (
    !!itemById(splitQuality(id).base) &&
    !furnitureById(id) &&
    !isKeepsake(id) &&
    !isToolId(id)
  );
}

/** True for a hearth, a piece lit and put out by hand. */
export const isHearth = (id: string | undefined): boolean =>
  furnitureById(id)?.kind === "hearth" && !!furnitureById(id)?.light;

/** Light the hearth covering a tile, or put it out. */
export function toggleHearth(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): Outcome {
  const rec = g.furniture.pieceAt(mapId, x, y);
  if (!rec || !isHearth(rec.id)) return fail("nothing to light");
  if (rec.lit) delete rec.lit;
  else rec.lit = true;
  return { ok: true, item: rec.id };
}

/** The tile a piece glows from: the middle of its turned footprint. */
export function glowTile(p: PlacedFurniture): Tile {
  const [w, d] = footprintSize(furnitureById(p.id), p.rot ?? 0);
  return { x: p.x + Math.floor(w / 2), y: p.y + Math.floor(d / 2) };
}

const key = (map: string, x: number, y: number) => `${map}:${x},${y}`;

/** The Brimmer Furniture Catalogue item (note 10): bought once at the carpenter's after house tier 1, then placed in the house. Its id is kept so saves work. */
export const CATALOGUE_ITEM = "furniture-catalogue";
export const CATALOGUE_PRICE = 200_000;
export const CATALOGUE_MIN_TIER = 1;

/** The catalogue item of each people's style (note 130, ruling 7). */
export const catalogueItemOf = (style: FurnitureStyle): string =>
  style === "brimmer" ? CATALOGUE_ITEM : `${style}-catalogue`;

/** The style a catalogue book item holds, if the id is one. */
export const catalogueStyleOf = (
  id: string | undefined,
): FurnitureStyle | undefined => furnitureById(id)?.catalogueStyle;

/** A people's name for display. */
export const STYLE_NAMES: Record<FurnitureStyle, string> = {
  brimmer: "Brimmer",
  human: "Human country",
  elf: "Elf",
  dwarf: "Dwarf",
  wizard: "Wizard",
};

/** What a catalogue costs (placeholders, note 07). */
export const cataloguePrice = (style: FurnitureStyle): number =>
  furnitureById(catalogueItemOf(style))?.price ?? CATALOGUE_PRICE;

/** What the carpenter shows each day. */
export const DAILY_STOCK = 4;

/** Furniture placed in the house maps, and pieces that had nowhere to go. */
export class Furniture {
  private list: PlacedFurniture[] = [];
  /** Every covered tile to its piece, one index for pieces and one for rugs (a piece may stand on a rug). */
  private pieceIdx = new Map<string, PlacedFurniture>();
  private rugIdx = new Map<string, PlacedFurniture>();
  /** Wall pieces on their own layer, so a hung piece never clashes with the floor. */
  private wallIdx = new Map<string, PlacedFurniture>();
  /** Pieces waiting for room in the backpack after a house upgrade. */
  stash: string[] = [];

  private covered(p: PlacedFurniture): string[] {
    return footprintTiles(p.x, p.y, furnitureById(p.id), p.rot ?? 0).map((t) =>
      key(p.map, t.x, t.y),
    );
  }

  private layer(id: string): Map<string, PlacedFurniture> {
    const def = furnitureById(id);
    return def?.wall ? this.wallIdx : def?.rug ? this.rugIdx : this.pieceIdx;
  }

  private reindex(): void {
    this.pieceIdx.clear();
    this.rugIdx.clear();
    this.wallIdx.clear();
    for (const p of this.list)
      for (const k of this.covered(p)) this.layer(p.id).set(k, p);
  }

  save(): FurnitureSave {
    return {
      placed: this.list.map((p) => ({
        ...p,
        ...(p.holds ? { holds: [...p.holds] } : {}),
      })),
      stash: [...this.stash],
    };
  }

  /** `layout` is the save's `houseLayout`; an older frame is moved (`legacyHouseTile`). A piece that overlaps another goes to the stash. */
  load(raw: unknown, layout = HOUSE_LAYOUT): void {
    this.list = [];
    this.reindex();
    this.stash = [];
    if (typeof raw !== "object" || raw === null) return;
    const data = raw as Partial<FurnitureSave>;
    if (Array.isArray(data.placed))
      for (const p of data.placed) {
        const ok =
          typeof p === "object" &&
          p !== null &&
          typeof p.map === "string" &&
          isHouseMap(p.map) &&
          Number.isInteger(p.x) &&
          Number.isInteger(p.y) &&
          furnitureById(p.id);
        if (!ok) continue;
        const at = legacyHouseTile(p.map, p.x, p.y, layout);
        const rot = canTurnTo(furnitureById(p.id), p.rot ?? 0)
          ? (p.rot ?? 0)
          : 0;
        const shown =
          typeof p.item === "string" && validShown(p.item) ? p.item : undefined;
        const added = this.add(at.map, at.x, at.y, p.id, rot);
        const holds = Array.isArray(p.holds)
          ? p.holds.filter(
              (i: unknown): i is string =>
                typeof i === "string" && isWearable(i),
            )
          : [];
        if (added && isDresser(p.id) && holds.length > 0)
          this.recordAt(at.map, at.x, at.y)!.holds = holds;
        else this.stash.push(...holds);
        if (added && p.lit === true && isHearth(p.id))
          this.recordAt(at.map, at.x, at.y)!.lit = true;
        if (!added) {
          this.stash.push(p.id);
          if (shown) this.stash.push(shown);
        } else if (shown && furnitureById(p.id)?.kind === "table") {
          this.recordAt(at.map, at.x, at.y)!.item = shown;
        } else if (shown) this.stash.push(shown);
      }
    // The stash holds furniture and the items that sat on a table that had to move.
    if (Array.isArray(data.stash))
      this.stash.push(
        ...data.stash.filter(
          (id) =>
            typeof id === "string" && (furnitureById(id) || validShown(id)),
        ),
      );
  }

  /** Whether a hearth burns in any room of the house. */
  fireLit(): boolean {
    return this.list.some((p) => p.lit === true && isHearth(p.id));
  }

  *each(map: string): Generator<PlacedFurniture> {
    for (const p of this.list) if (p.map === map) yield p;
  }

  /** The piece covering a tile (a piece, then a wall piece, then a rug), with its anchor and turn. */
  recordAt(map: string, x: number, y: number): PlacedFurniture | undefined {
    const k = key(map, x, y);
    return this.pieceIdx.get(k) ?? this.wallIdx.get(k) ?? this.rugIdx.get(k);
  }

  /** The wall piece hung on a tile, if any. */
  wallAt(map: string, x: number, y: number): PlacedFurniture | undefined {
    return this.wallIdx.get(key(map, x, y));
  }

  /** The rug covering a tile, if any. */
  rugAt(map: string, x: number, y: number): PlacedFurniture | undefined {
    return this.rugIdx.get(key(map, x, y));
  }

  /** The non-rug piece covering a tile, if any. */
  pieceAt(map: string, x: number, y: number): PlacedFurniture | undefined {
    return this.pieceIdx.get(key(map, x, y));
  }

  /** The piece id on a tile, if any (a piece before a rug). */
  at(map: string, x: number, y: number): string | undefined {
    return this.recordAt(map, x, y)?.id;
  }

  /** True if a piece that blocks movement covers the tile. */
  blocks(map: string, x: number, y: number): boolean {
    return this.pieceIdx.has(key(map, x, y));
  }

  /** True if a piece with this id stands anywhere. */
  has(id: string): boolean {
    return this.list.some((p) => p.id === id);
  }

  get count(): number {
    return this.list.length;
  }

  /** Stand a piece: refused if it overlaps another piece (or another rug, for a rug). Floor is the caller's check. */
  add(map: string, x: number, y: number, id: string, rot = 0): boolean {
    const def = furnitureById(id);
    if (!def) return false;
    const idx = this.layer(id);
    const p: PlacedFurniture = { map, x, y, id };
    if (rot && canTurnTo(def, rot)) p.rot = rot;
    if (this.covered(p).some((k) => idx.has(k))) return false;
    this.list.push(p);
    for (const k of this.covered(p)) idx.set(k, p);
    return true;
  }

  /** Take up the piece covering a tile (a piece before a rug); returns its id. */
  remove(map: string, x: number, y: number): string | undefined {
    const rec = this.recordAt(map, x, y);
    if (rec) this.removeRecord(rec);
    return rec?.id;
  }

  /** Take up exactly this placed record. */
  removeRecord(rec: PlacedFurniture): void {
    this.list = this.list.filter((p) => p !== rec);
    this.reindex();
  }

  /** Every standing piece with this id. */
  all(id: string): PlacedFurniture[] {
    return this.list.filter((p) => p.id === id);
  }

  /** Every dresser with something in it. */
  holders(): PlacedFurniture[] {
    return this.list.filter((p) => p.holds !== undefined);
  }

  /** Every piece of the same home standing on another of its maps, with its tile. Other homes are left alone. */
  elsewhere(map: string): PlacedFurniture[] {
    return this.list.filter(
      (p) => p.map !== map && homeKey(p.map) === homeKey(map),
    );
  }
}

export interface FurnitureSave {
  placed: PlacedFurniture[];
  stash: string[];
}

/**
 * True when the tile can hold a piece: open floor, not a door, entry or service.
 * With `id` the whole footprint at `rot` (x, y the anchor) must fit: a piece needs
 * no other piece and a rug no other rug, but a piece may stand on a rug. Without
 * `id` the tile must be bare, for machines, chests and casks.
 */
export function canStand(
  g: GameState,
  map: FarmMap,
  mapId: string,
  x: number,
  y: number,
  id?: string,
  rot = 0,
): boolean {
  const def = furnitureById(id);
  const tiles = id ? footprintTiles(x, y, def, rot) : [{ x, y }];
  // A wall piece hangs on back wall tiles (blocked, with floor below), free of other wall pieces.
  // On a built-in house window only a window hangs: it swaps the window's style (note 135).
  if (def?.wall)
    return tiles.every(
      (t) =>
        map.isBackWall(t.x, t.y) &&
        (def.kind === "window" ||
          !houseWindowAt(mapId, g.houseTier, t.x, t.y)) &&
        !map.exitAt(t.x, t.y) &&
        !map.entries.some((e) => e.x === t.x && e.y === t.y) &&
        !map.serviceAt(t.x, t.y) &&
        !g.furniture.wallAt(mapId, t.x, t.y),
    );
  return tiles.every(
    (t) =>
      !map.isBlocked(t.x, t.y) &&
      !map.exitAt(t.x, t.y) &&
      !map.entries.some((e) => e.x === t.x && e.y === t.y) &&
      !map.serviceAt(t.x, t.y) &&
      !(isFarmMap(mapId) && ringKeeps(g, t.x, t.y)) &&
      (id
        ? def?.rug
          ? !g.furniture.rugAt(mapId, t.x, t.y)
          : !g.furniture.pieceAt(mapId, t.x, t.y)
        : g.furniture.at(mapId, t.x, t.y) === undefined) &&
      // A machine or cask on the floor (owner 2026-11-25) takes the tile.
      g.indoorMachines.get(t.x, t.y, mapId) === undefined &&
      !g.casks.at(t.x, t.y, mapId),
  );
}

const fail = (reason: string): Outcome => ({ ok: false, reason });

/** Stand a piece from the backpack with its anchor (top left) at x, y. Free. */
export function placeFurniture(
  g: GameState,
  map: FarmMap,
  mapId: string,
  x: number,
  y: number,
  id: string,
  rot = 0,
): Outcome {
  if (!isHouseMap(mapId)) return fail("furniture needs the house");
  const def = furnitureById(id);
  if (!def) return fail("not furniture");
  if (g.inventory.count(id) < 1) return fail("no furniture");
  if (!canTurnTo(def, rot)) return fail("cannot turn that way");
  if (!canStand(g, map, mapId, x, y, id, rot)) return fail("cannot place here");
  g.inventory.remove(id);
  g.furniture.add(mapId, x, y, id, rot);
  return { ok: true };
}

/** Take a piece up into the backpack from any tile it covers. If the pack is full it stays. A rug with a piece on it stays. */
export function pickUpFurniture(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): Outcome {
  const rec = g.furniture.recordAt(mapId, x, y);
  if (!rec) return fail("nothing to act on");
  const def = furnitureById(rec.id);
  if (
    def?.rug &&
    footprintTiles(rec.x, rec.y, def, rec.rot ?? 0).some((t) =>
      g.furniture.pieceAt(mapId, t.x, t.y),
    )
  )
    return fail("clear the rug first");
  if (rec.item) return fail("take the item off first");
  if (rec.holds) return fail("empty the dresser first");
  if (g.inventory.room(rec.id) < 1) return fail("backpack full");
  g.furniture.removeRecord(rec);
  g.inventory.add(rec.id);
  return { ok: true, item: rec.id };
}

/** The table covering a tile, if the piece there is a table. */
function tableAt(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): PlacedFurniture | undefined {
  const rec = g.furniture.pieceAt(mapId, x, y);
  return furnitureById(rec?.id)?.kind === "table" ? rec : undefined;
}

/** Put one of a held plain item on the table covering a tile, if the table shows nothing. */
export function putOnTable(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
  id: string,
): Outcome {
  const t = tableAt(g, mapId, x, y);
  if (!t) return fail("no table here");
  if (!validShown(id)) return fail("that cannot go on a table");
  if (t.item) return fail("the table is taken");
  if (g.inventory.count(id) < 1) return fail("nothing to put down");
  g.inventory.remove(id);
  t.item = id;
  return { ok: true };
}

/** Take the item off the table covering a tile into the backpack. */
export function takeFromTable(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): Outcome {
  const t = tableAt(g, mapId, x, y);
  if (!t?.item) return fail("nothing on the table");
  if (g.inventory.room(t.item) < 1) return fail("backpack full");
  const id = t.item;
  g.inventory.add(id);
  delete t.item;
  return { ok: true, item: id };
}

/** The seat a faced tile belongs to: its tile and the way it faces (from the turn), or undefined if not a seat. */
export function seatAt(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): { x: number; y: number; facing: Facing } | undefined {
  const rec = g.furniture.pieceAt(mapId, x, y);
  const kind = furnitureById(rec?.id)?.kind;
  if (!rec || (kind !== "chair" && kind !== "seat")) return undefined;
  return { x, y, facing: TURN_FACING[(rec.rot ?? 0) % 4] ?? "down" };
}

/**
 * Move furniture from other house maps onto this one after an upgrade. A piece
 * keeps its tile and turn if its footprint fits, else goes to the backpack, else
 * waits in the stash. Also tries to empty the stash into the backpack. Safe to repeat.
 */
export function carryFurniture(
  g: GameState,
  map: FarmMap,
  mapId: string,
): void {
  for (const p of g.furniture.elsewhere(mapId)) {
    g.furniture.removeRecord(p);
    if (canStand(g, map, mapId, p.x, p.y, p.id, p.rot ?? 0)) {
      g.furniture.add(mapId, p.x, p.y, p.id, p.rot ?? 0);
      if (p.item) g.furniture.pieceAt(mapId, p.x, p.y)!.item = p.item;
      if (p.lit) g.furniture.pieceAt(mapId, p.x, p.y)!.lit = true;
      if (p.holds) g.furniture.pieceAt(mapId, p.x, p.y)!.holds = p.holds;
    } else g.furniture.stash.push(...itemsOfPiece(p));
  }
  g.furniture.stash = g.furniture.stash.filter((id) => !g.inventory.add(id));
}

/** True for a piece of a style's core set (note 130, ruling 6): a styled piece of a core kind. */
export const isCorePiece = (f: FurnitureDef): boolean =>
  f.style !== undefined &&
  (CORE_KINDS as readonly string[]).includes(f.kind ?? "");

/**
 * The daily pool: the ordinary pieces and every style's core pieces. Festival, keepsake, station and
 * book pieces stay out, and a piece marked `catalogue` that is not core (a dresser) is catalogue only.
 */
export const inDailyPool = (f: FurnitureDef): boolean =>
  !f.festival &&
  !f.station &&
  !f.catalogueBook &&
  !f.keepsake &&
  (!f.catalogue || isCorePiece(f));

/**
 * The carpenter's pieces for a day: the same for the whole day, a different
 * pick on other days. `DAILY_STOCK` of the pool, chosen by a hash of the day.
 */
export function dailyStock(day: number): FurnitureDef[] {
  const scored = FURNITURE.filter(inDailyPool).map((f, i) => ({
    f,
    score: Math.imul(day * 7919 + i * 104729 + 13, 2654435761) >>> 0,
  }));
  scored.sort((a, b) => a.score - b.score);
  return scored.slice(0, DAILY_STOCK).map((s) => s.f);
}

/** A style's core set (note 130, ruling 6), which that people's seller always stocks (note 132, ruling 5). */
export const coreSet = (style: FurnitureStyle): FurnitureDef[] =>
  FURNITURE.filter(
    (f) =>
      f.style === style &&
      isCorePiece(f) &&
      !f.festival &&
      !f.keepsake &&
      !f.station &&
      !f.catalogueBook,
  );

/** The carpenter's list for a day: stations, the Brimmer core set, then the daily pick without repeats. */
export function carpenterStock(day: number): FurnitureDef[] {
  const seen = new Set<string>();
  return [...stationStock(), ...coreSet("brimmer"), ...dailyStock(day)].filter(
    (f) => !seen.has(f.id) && !!seen.add(f.id),
  );
}

/** Crafting stations the carpenter always sells, whatever the day. */
export const stationStock = (): FurnitureDef[] =>
  FURNITURE.filter((f) => f.station);

/**
 * Every piece a people's catalogue gives: that style's pieces. The Brimmer one also gives the
 * pieces with no style that the old catalogue gave, so nothing is lost.
 */
export const catalogueStock = (
  style: FurnitureStyle = "brimmer",
): FurnitureDef[] =>
  FURNITURE.filter(
    (f) =>
      !f.festival &&
      !f.station &&
      !f.catalogueBook &&
      !f.keepsake &&
      (f.style === style || (style === "brimmer" && f.style === undefined)),
  );

/** True when the player's catalogue item is somewhere we can find it. */
function hasCatalogueItem(
  g: GameState,
  item: string = CATALOGUE_ITEM,
): boolean {
  return (
    g.inventory.count(item) > 0 ||
    g.furniture.stash.includes(item) ||
    g.furniture.has(item)
  );
}

/**
 * Old saves bought the catalogue as a shop unlock. Give those players the
 * item instead, via the stash (it moves to the backpack when there is room).
 */
export function migrateCatalogue(g: GameState): void {
  if (g.catalogue && !hasCatalogueItem(g))
    g.furniture.stash.push(CATALOGUE_ITEM);
}

/** Take a free copy of a catalogue piece into the backpack (0g). Needs a catalogue placed in the house, which the caller checks. */
export function takeCatalogueCopy(
  g: GameState,
  id: string,
  style: FurnitureStyle = "brimmer",
): Outcome {
  if (!catalogueStock(style).some((f) => f.id === id))
    return fail("not in the catalog");
  if (g.inventory.room(id) < 1) return fail("backpack full");
  g.inventory.add(id);
  return { ok: true, item: id };
}

/** Why a people's catalogue cannot be bought now, or undefined if it can. */
export function catalogueProblem(
  g: GameState,
  style: FurnitureStyle = "brimmer",
): string | undefined {
  const owned =
    style === "brimmer"
      ? g.catalogue
      : hasCatalogueItem(g, catalogueItemOf(style));
  if (owned) return "You already own that catalog.";
  if (g.houseTier < CATALOGUE_MIN_TIER)
    return "The carpenter offers it after your first house upgrade.";
  const price = cataloguePrice(style);
  if (g.money < price) return `You need ${price - g.money}g more.`;
  return undefined;
}

/** A seller's furniture piece into the backpack at its own price, for any seller (the stock is checked by the caller). */
export function buySellerPiece(g: GameState, id: string): boolean {
  const def = furnitureById(id);
  if (!def || g.money < def.price || g.inventory.room(id) < 1) return false;
  g.money -= def.price;
  return g.inventory.add(id);
}

/** True when a seller still lists a people's catalogue: the house is at tier 1 and it is not owned (money does not matter). */
export function catalogueListed(g: GameState, style: FurnitureStyle): boolean {
  const why = catalogueProblem(g, style);
  return why === undefined || why.startsWith("You need");
}

/** Buy a people's catalogue once. Brimmer keeps its flag, the others are found by where the book is. */
export function buyCatalogue(
  g: GameState,
  style: FurnitureStyle = "brimmer",
): boolean {
  if (catalogueProblem(g, style) !== undefined) return false;
  g.money -= cataloguePrice(style);
  if (style === "brimmer") g.catalogue = true;
  const item = catalogueItemOf(style);
  if (!g.inventory.add(item)) g.furniture.stash.push(item);
  return true;
}

/** Tiles given in the layout 5 frame, moved to the current one. */
const at5 = (...at: [number, number][]): [number, number][] =>
  at.map(([x, y]) => [x, houseTile5(x, y).y]);

/** Where each start slot's piece goes: the kind, and tiles to try in turn (note 130, ruling 9; note 133, ruling 4). */
const startSlots = (): { kind: string; at: [number, number][] }[] => [
  // The old tier 0 bed tile (40,37) sits in a one tile niche at the south wall, so no 2x2 bed can cover it
  // (note 134 B2). The bed stands in the south east corner of the room beside it, with floor below its foot.
  { kind: "bed", at: at5([38, 29], [38, 24]) },
  // Under the chimney, where the built-in hearth stood (note 135 I2b); the old tile is the fallback.
  { kind: "hearth", at: at5([36, 24], [32, 24]) },
  { kind: "table", at: at5([34, 27]) },
  {
    kind: "chair",
    at: at5([36, 27], [33, 29]),
  },
  {
    kind: "rug",
    at: at5([34, 28], [35, 28]),
  },
  // No window: the house's windows are built in (note 135, built-in windows).
  {
    kind: "plant",
    at: at5([40, 26], [40, 27]),
  },
];

/** The trunk the letter names (note 09, note 148). */
export const ORIEL_TRUNK = "oriel-trunk";

/** Oriel's keepsake, the same for every people. */
const startKeepsake = () => ({
  id: "oriel-keepsake",
  at: at5([40, 29], [39, 30]),
});

/** Oriel's trunk of odd seeds (note 148): against the back wall, in sight of the door. */
export const trunkSpots = (): [number, number][] =>
  at5([32, 24], [32, 25], [32, 26]);

/** The furniture style of a people: the halflings are the Brimmer style. */
export const styleOfPeople = (p: People): FurnitureStyle =>
  p === "halfling" ? "brimmer" : p;

/** The human start pieces Oriel always left (note 130, ruling 9): preferred where a style has two of a kind. */
const START_PREFERRED = new Set(["rush-chair", "farmhouse-table", "wool-rug"]);

/** The start piece of a kind in a style's core set: the preferred one, else the first in data order. */
export function startPiece(
  style: FurnitureStyle,
  kind: string,
): string | undefined {
  // A wall piece belongs to the window slot only (the elf's hanging planter is not the plant).
  const of = coreSet(style).filter(
    (f) => f.kind === kind && !!f.wall === (kind === "window"),
  );
  return (of.find((f) => START_PREFERRED.has(f.id)) ?? of[0])?.id;
}

/**
 * Stand the start set in the cottage, in the player's people's style (note 133, ruling 4); a piece
 * that does not fit goes to the stash. Not for existing saves.
 */
export function giveStartFurniture(
  g: GameState,
  map: FarmMap,
  mapId: string,
): void {
  const style = styleOfPeople(peopleOf(g.look.body));
  const pieces = startSlots().map((s) => ({
    id: startPiece(style, s.kind),
    at: s.at,
  }));
  pieces.push(startKeepsake());
  pieces.push({ id: ORIEL_TRUNK, at: trunkSpots() });
  for (const piece of pieces) {
    if (!piece.id) continue;
    const id = piece.id;
    const spot = piece.at.find(([x, y]) => canStand(g, map, mapId, x, y, id));
    if (spot) g.furniture.add(mapId, spot[0], spot[1], id, 0);
    else g.furniture.stash.push(id);
  }
}

/** Why a piece cannot be bought today, or undefined if it can. */
export function furnitureProblem(g: GameState, id: string): string | undefined {
  const def = carpenterStock(g.day.clock.day).find((f) => f.id === id);
  if (!def) return "The carpenter does not have that today.";
  if (g.money < def.price) return `You need ${def.price - g.money}g more.`;
  if (g.inventory.room(id) < 1) return "Your pack is full.";
  return undefined;
}

/** Buy a piece from today's stock into the backpack. */
export function buyFurniture(g: GameState, id: string): boolean {
  if (furnitureProblem(g, id) !== undefined) return false;
  g.money -= furnitureById(id)!.price;
  return g.inventory.add(id);
}
