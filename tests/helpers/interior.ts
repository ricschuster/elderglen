import { mapFiles, maps } from "../../src/content/maps";
import type { FarmMap } from "../../src/core/map";

// Shared interior reachability checks (note 86, build work item 2, #854).
// Each check returns a list of problems in words, empty when the map is fine,
// so a test can assert on the list and a later batch can reuse one check alone.

/** The house is one map with conditional layers and has its own test (`house-reach.test.ts`). */
const NOT_VILLAGE_INTERIORS: Record<string, string> = {
  house: "own test, tests/house-reach.test.ts (note 85)",
  barn: "farm building, laid out by the animals notes, not note 86",
  coop: "farm building, laid out by the animals notes, not note 86",
  greenhouse: "farm building, a growing room, not note 86",
  "farm-cave": "farm building, the cave, not note 86",
  mine: "a mines entrance with its own layout, not note 86",
};

/**
 * Every interior: a map with a `door` entry and a `door` exit out to another
 * map (the shops, homes, huts and the hall). Outdoor maps have no `door` entry;
 * the farm buildings and the house are named in NOT_VILLAGE_INTERIORS.
 */
export const interiorIds = (): string[] =>
  Object.keys(mapFiles).filter((id) => {
    if (id in NOT_VILLAGE_INTERIORS) return false;
    const m = maps.get(id);
    return (
      m.entry("door") !== undefined && m.exits.some((e) => e.id === "door")
    );
  });

export const key = (x: number, y: number) => `${x},${y}`;

const tilesOf = (r: { x: number; y: number; w: number; h: number }) => {
  const out: string[] = [];
  for (let y = r.y; y < r.y + r.h; y++)
    for (let x = r.x; x < r.x + r.w; x++) out.push(key(x, y));
  return out;
};

const SIDES = [
  [0, 1],
  [0, -1],
  [-1, 0],
  [1, 0],
] as const;

/** The tiles the player can reach from the `door` entry, as the game walks (`isBlocked`). */
export const walkable = (m: FarmMap): ReadonlySet<string> =>
  m.reachable(m.entry("door")!);

/**
 * Whether a tile is reachable, or sits on a solid tile the player faces from a
 * reachable one. Fixtures and counters are solid, so they are used from beside.
 */
const touched = (
  m: FarmMap,
  reach: ReadonlySet<string>,
  x: number,
  y: number,
) =>
  reach.has(key(x, y)) ||
  SIDES.some(([dx, dy]) => reach.has(key(x + dx, y + dy)));

/** Marks a story scene only aims at (a `toward`); nobody ever stands on them. The hall's is the hearth. */
const AIM_MARKS: Record<string, string[]> = { hall: ["he_27_1"] };

/** Every marker (service, exit, mark, fixture) is reachable, or faced from a reachable tile. */
export function unreachableMarkers(id: string): string[] {
  const m = maps.get(id);
  const reach = walkable(m);
  const out: string[] = [];
  for (const e of m.exits)
    if (!tilesOf(e).some((t) => reach.has(t))) out.push(`exit ${e.id}`);
  for (const s of m.services)
    if (!touched(m, reach, s.x, s.y)) out.push(`service ${s.id}`);
  const { marks, fixtures } = maps.marksWith(id, new Set(), 0);
  for (const k of marks)
    if (!AIM_MARKS[id]?.includes(k.name) && !touched(m, reach, k.x, k.y))
      out.push(`mark ${k.name}`);
  for (const f of fixtures)
    if (
      !tilesOf(f).some((t) => {
        const [x, y] = t.split(",").map(Number) as [number, number];
        return touched(m, reach, x, y);
      })
    )
      out.push(`fixture ${f.id}`);
  return out;
}

/**
 * Wall-mounted services, read like a sign: one player tile in front is enough (owner,
 * 2026-12-16). The hall's six room scrolls hang in the top wall of each room or on the tank and
 * board in the entry hall bays (note 40 decision 9). Counters keep the two-tile rule.
 */
export const WALL_FIXTURES: Record<string, string[]> = {
  hall: [
    "foragers-shelf",
    "larder",
    "hearth",
    "last-seat",
    "water-room",
    "guests-board",
  ],
  inn: ["lantern-box", "lantern-box-2", "cart-box", "cart-box-2"],
};

/**
 * Every counter or service marker has at least two reachable player tiles beside it; a wall
 * fixture (`WALL_FIXTURES`) needs one.
 */
export function thinCounters(id: string): string[] {
  const m = maps.get(id);
  const reach = walkable(m);
  const fixtures = new Set(WALL_FIXTURES[id] ?? []);
  const out: string[] = [];
  for (const s of m.services) {
    const n = SIDES.filter(([dx, dy]) =>
      reach.has(key(s.x + dx, s.y + dy)),
    ).length;
    const need = fixtures.has(s.id) ? 1 : 2;
    if (n < need) out.push(`service ${s.id} has ${n} player tile(s)`);
  }
  return out;
}

/**
 * Public aisles that are narrower than two tiles. A reachable tile is wide
 * enough when it lies in some 2 by 2 block of tiles that are all reachable, so
 * two people can pass or stand side by side (note 86 decision 12). A one tile
 * corridor, doorway or gap between a counter and a wall fails, except the door
 * itself, which is one tile (owner, 2026-11-12). By-design exceptions are named in AISLE_EXCEPTIONS
 * and are skipped, tile by tile.
 */
export function narrowAisles(id: string): string[] {
  const m = maps.get(id);
  const reach = walkable(m);
  const skip = new Set(AISLE_EXCEPTIONS[id]?.tiles ?? []);
  const wide = (x: number, y: number) =>
    reach.has(key(x, y)) &&
    [
      [0, 0],
      [-1, 0],
      [0, -1],
      [-1, -1],
    ].some(([ox, oy]) =>
      [
        [0, 0],
        [1, 0],
        [0, 1],
        [1, 1],
      ].every(([dx, dy]) => reach.has(key(x + ox! + dx!, y + oy! + dy!))),
    );
  const out: string[] = [];
  for (const t of reach) {
    if (skip.has(t)) continue;
    const [x, y] = t.split(",").map(Number) as [number, number];
    // The door itself is one tile, like the door outside (owner, 2026-11-12).
    if (m.exitAt(x, y)?.id === "door") continue;
    if (!wide(x, y)) out.push(`narrow at ${t}`);
  }
  return out;
}

/**
 * Narrow tiles allowed by design, by map id. Each entry names the tiles and
 * says why. A gated bedroom door or a ladder is one tile wide on purpose, for
 * example. Add a map's tiles only for spots the owner checked draft draws 1 wide.
 */
const RAW_AISLE_EXCEPTIONS: Record<
  string,
  { tiles: string[]; reason: string }
> = {
  "general-store": {
    tiles: [
      // the keeper's aisle behind the counter, its west gap and the stock gap (shop, as approved)
      ...[1, 2, 3, 4, 5, 6, 7].map((x) => key(x, 27)),
      key(1, 26),
      key(1, 28),
      key(1, 29),
      key(8, 26),
      // the display bay's corner beside the display
      key(20, 31),
      // the family part (note 136 P1 plan): the stockroom's gap between the shelves and the
      // table, its west edge by the crates, and the diner's corners and east edge
      ...[15, 16, 17].map((x) => key(x, 18)),
      key(8, 21),
      key(8, 22),
      key(21, 13),
      key(34, 13),
      key(34, 14),
      key(34, 22),
    ],
    reason:
      "owner-checked draft (note 86, 2026-11-11) for the shop and its keeper's aisle, note 136 P1 plan for the family part (P2d): the staff aisle, display corner, stockroom gaps and the diner's edge strips are one tile wide; the public aisles are 2 wide",
  },
  "fisher-hut": {
    tiles: ["3,3", "4,3", "5,3", "5,2", "1,4", "10,2", "10,6", "8,8", "9,8"],
    reason:
      "Checked draft: 1 wide strips between the shop counter and the loft ladder or wall fixtures, and beside the corner crates. None is the only way through the room.",
  },
  "fisher-loft": {
    tiles: ["3,2", "8,4", "9,4", "8,6", "9,6"],
    reason:
      "Checked draft: the bedside nook beside the fisher's bed and the 1 wide strips beside the table and crates. None is the only way through the room.",
  },
  sawmill: {
    tiles: [
      "3,3",
      "6,3",
      "8,5",
      "17,5",
      "19,12",
      "14,13",
      "15,13",
      "16,13",
      "17,13",
      "18,13",
      "16,14",
      "3,17",
      "4,17",
      "19,17",
      "20,17",
      "21,17",
      "22,17",
      "23,17",
      "24,17",
      "28,21",
      "19,22",
      "20,22",
      "21,22",
      "22,22",
      "27,22",
      "28,22",
      "5,23",
      "6,23",
      "7,23",
      "8,23",
      "12,26",
      "3,29",
      "9,29",
      "10,29",
      "11,29",
      "12,29",
      "18,30",
      "19,30",
      "20,30",
    ],
    reason:
      "Shop part: the checked draft's 1 wide strips between fixture blocks and walls (counter, rack and workshop bench edges), moved with the shop in note 136 P2b. Family part: the P1 plan (2026-12-14) draws the bedroom corners, the gallery ends, the hearth and kitchen run edges and the hall's south strip 1 wide on purpose. None is the only way through a room.",
  },
  healer: {
    tiles: [
      "9,17",
      "10,17",
      "1,18",
      "10,18",
      "6,14",
      "5,14",
      "3,14",
      "4,14",
      "1,13",
      "12,17",
      "12,18",
      "12,13",
      "15,17",
      "12,12",
      "15,18",
      "17,17",
      "15,13",
      "6,8",
      "17,18",
      "15,12",
      "5,8",
      "17,13",
      "20,17",
      "17,12",
      "2,9",
      "20,18",
      "20,13",
      "12,5",
      "20,12",
      "12,4",
      "2,3",
      "1,3",
    ],
    reason:
      "Checked draft: the ward's bed pairs and screens leave 1 wide gaps beside each bed, the waiting room and flat have 1 wide fixture edges, and the gated bedroom door is 1 wide. None is the only way through a room.",
  },
  smithy: {
    tiles: [
      "5,3",
      "9,4",
      "3,5",
      "1,7",
      "2,7",
      "3,8",
      "16,9",
      "19,9",
      "15,10",
      "20,14",
      "20,15",
      "12,16",
      "13,16",
      "14,16",
      "5,17",
      "6,17",
      "7,17",
      "10,17",
      "11,17",
      "19,17",
      "5,18",
      "17,18",
      "5,19",
      "15,20",
      "16,20",
      "17,20",
      "20,20",
      "13,22",
      "14,22",
    ],
    reason:
      "Shop part: the checked draft's 1 wide strips (ore bins, forge wing, counter and rack edges), moved with the shop in note 136 P2b. Family room: the P1 plan (2026-12-14) draws the kitchen run, the bed alcove and the gated door 1 wide on purpose. None is the only way through a room.",
  },
  library: {
    tiles: [
      "11,23 10,23 9,23 8,23 6,24 6,25 1,17 20,8 11,10 10,10 11,7 28,7",
      "9,10 28,6 31,6 8,3 7,3",
    ].flatMap((l) => l.split(" ")),
    reason:
      "owner-checked draft (note 86, 2026-11-11): the strip between the north stack and the reading tables, the gaps round the reading tables, nooks beside the bed and the archive, and the keeper's counter ends are one tile wide",
  },
  hatter: {
    tiles: [
      "7,3",
      "11,3",
      "16,3",
      "7,4",
      "16,4",
      "6,12",
      "9,12",
      "16,15",
      "17,15",
      "18,15",
      "16,18",
      "17,18",
      "18,18",
      "15,23",
      "16,23",
      "17,23",
      "8,30",
      "9,30",
      "10,30",
      "1,31",
      "2,31",
      "3,31",
      "4,31",
      "5,31",
      "3,32",
      "1,34",
      "2,34",
      "15,35",
    ],
    reason:
      "Shop part: the checked draft's fitting strip beside the stand and mirrors and the gaps behind the counter, moved with the shop in note 136 P2b. Family part: the P1 plan (2026-12-14) draws Barnaby's room corners, Cordelia's door nook, the kitchen run and the workroom's bench edges 1 wide on purpose. None is the only way through a room.",
  },
  "forest-farmstead": {
    tiles: [
      "8,14 7,14 7,13 20,16 20,17 20,9 12,4 11,4 10,4 20,6 30,13 21,6 20,3",
      "30,14 22,6 21,3 3,2 22,3 29,3",
    ].flatMap((l) => l.split(" ")),
    reason:
      "owner-checked draft (note 86, 2026-11-11): the keeper's strip behind the counter, the ring round the dining table, the barn and bedroom nooks and the store room edge are one tile wide",
  },
  "burrow-gardener": {
    tiles: [
      "26,6",
      "30,9",
      "27,6",
      "31,9",
      "30,8",
      "28,6",
      "30,7",
      "29,6",
      "17,10",
      "30,6",
      "17,11",
      "30,5",
      "31,5",
      "17,5",
      "12,7",
      "11,7",
      "10,7",
      "9,7",
      "8,7",
      "8,8",
      "7,8",
      "6,8",
      "3,3",
    ],
    reason:
      "P1 plan (note 136, 2026-12-14), drawn 1 wide on purpose: the gated bedroom door and the bedside corner (x 3 to 8, y 3 to 8), the kitchen and sitting room's edge beside the cooker run (x 9 to 12, y 7), and the garden room's bench, shelf and window run edges (x 17 and x 26 to 31). None is the only way through a room.",
  },
  "burrow-retired": {
    tiles: [
      "17,18",
      "17,17",
      "17,16",
      "17,15",
      "14,15",
      "14,16",
      "7,13",
      "20,8",
      "21,8",
      "4,13",
      "10,8",
      "9,8",
      "22,6",
      "8,8",
      "12,3",
    ],
    reason:
      "P1 plan (note 136, 2026-12-14), drawn 1 wide on purpose: the kitchen and pantry corners (x 8 to 22, y 3 to 8), the couple's gated door nook (4 and 7,13), and the round parlor's rim beside the central stove (x 14 and 17, y 15 to 18). None is the only way through a room.",
  },
  "burrow-young": {
    tiles: [
      "6,18",
      "7,18",
      "8,18",
      "9,18",
      "9,17",
      "2,14",
      "9,16",
      "17,12",
      "20,12",
      "21,18",
      "22,18",
      "16,8",
      "16,9",
      "8,5",
      "16,4",
      "8,4",
    ],
    reason:
      "P1 plan (note 136, 2026-12-14), drawn 1 wide on purpose: the shared nook's corners (x 8 and 16, y 4 to 9), the kitchen's table and west edges (x 2 to 9, y 14 to 18), and Thistle's room beside the gate and east bed (x 17 to 22, y 12 and 18). None is the only way through a room.",
  },
  "hermit-tower": {
    tiles:
      "19,29 19,26 7,25 5,26 4,26 11,18 11,15 21,7 13,6 21,5 13,5 15,3 16,3".split(
        " ",
      ),
    reason:
      "owner-approved plan (note 142, 2026-12-22): the round rooms' curved edges and the strips beside the furniture are one tile wide. None is the only way through a room.",
  },
  "mine-room": {
    tiles: "12,8 7,3 1,6 3,3 11,4 2,3 12,4".split(" "),
    reason:
      "owner-approved plan (note 142, 2026-12-22): the cut rock edges and the strips beside the furniture are one tile wide. None is the only way through the room.",
  },
  "quarry-tent": {
    tiles: "2,8 9,8 10,8 9,6 2,5 4,3 10,6 7,3".split(" "),
    reason:
      "owner-approved plan (note 142, 2026-12-22): the peaked canvas edges and the strips beside the furniture are one tile wide. None is the only way through the room.",
  },
  outpost: {
    tiles:
      "15,18 16,18 15,15 14,14 16,15 14,13 15,13 1,13 16,13 4,7 12,4 13,4 5,4 4,4".split(
        " ",
      ),
    reason:
      "owner-checked draft (note 86, 2026-11-11): the post hall's side stalls and bunks, the gap round the notice table and the strips at the top wall near the steward's door are one tile wide",
  },
  "outpost-rooms": {
    tiles:
      "1,12 3,10 1,11 2,10 1,10 4,6 10,9 3,6 2,6 12,9 1,6 4,3 1,5 3,3 1,4 2,3 15,9 1,3 15,3 15,6 16,3 16,6".split(
        " ",
      ),
    reason:
      "owner-checked draft (note 86, 2026-11-11): the steward's rooms: bed and shelf nooks, the gap between the rooms and the gated bedroom door are one tile wide",
  },
  forge: {
    tiles:
      "9,16 10,16 3,11 4,11 12,15 12,16 13,16 14,16 12,7 5,3 8,4 1,5".split(
        " ",
      ),
    reason:
      "owner-checked draft (note 86, 2026-11-11; nook note 142, 2026-12-21): the strip under the tool display, the keeper's end of the counter, the grindstone and furnace edges and three corners of Korvi's nook are one tile wide. None is the only way through a room.",
  },
  "beach-elf-house": {
    tiles: "2,9 11,9 11,6 1,6 12,6 6,4 7,4 11,3 6,2 7,2".split(" "),
    reason:
      "owner-checked draft (note 86, 2026-11-11): the bed, trunks and stall counter edges in the small cottage are one tile wide",
  },
  inn: {
    tiles:
      "4,10 4,11 24,5 24,4 4,4 4,3 27,4 25,21 25,22 25,23 25,24 30,20 26,24 27,24 30,16 28,24 29,24 30,24 31,24 32,24 39,19 39,18 37,33 38,33 30,17 36,12 37,12 36,9 37,9".split(
        " ",
      ),
    reason:
      "owner-checked draft (note 86, 2026-11-11) for the guest wing and the courier's room, note 136 P1 plan for the family part (P2c): the guest wing and courier nooks, the kitchen's edge strips beside the big table and the hearth, the hearth's flanks, the pantry shelf corners, Pim's bed nook and the parents' bed ends are one tile wide",
  },
};

/**
 * Rows added to the maps by note 136 V0 and note 142 N0 (3 row top walls): the rows added at the top, then each
 * insert as [old row, rows] in the order they were done (each row in the numbering at that point).
 * Tile and marker numbers written against the earlier maps move with `v0Row`.
 */
const V0_INSERTS: Record<string, [number, ...[number, number][]]> = {
  healer: [1, [13, 2], [10, 1], [7, 2]],
  library: [1, [13, 1], [6, 2]],
  outpost: [1],
  "outpost-rooms": [1, [8, 1]],
  hall: [2, [14, 1], [14, 1], [10, 1]],
  "fisher-hut": [1],
  "fisher-loft": [1],
  "beach-elf-house": [1],
  "forest-farmstead": [1, [10, 1]],
};

/**
 * The rows an earlier tile stands on now. A tile beside an insert line gains the inserted rows too:
 * the floor there was stretched, and the narrow spot stretched with it.
 */
export function v0Rows(id: string, y: number): number[] {
  const [top, ...ins] = V0_INSERTS[id] ?? [0];
  let rows = [y + top];
  for (const [at, n] of ins) {
    const next = new Set<number>();
    for (const r of rows) {
      next.add(r >= at ? r + n : r);
      if (r === at - 1 || r === at)
        for (let i = 0; i < n; i++) next.add(at + i);
    }
    rows = [...next];
  }
  return rows;
}

export const AISLE_EXCEPTIONS: typeof RAW_AISLE_EXCEPTIONS = Object.fromEntries(
  Object.entries(RAW_AISLE_EXCEPTIONS).map(([id, e]) => [
    id,
    {
      ...e,
      tiles: e.tiles.flatMap((t) => {
        const [x, y] = t.split(",").map(Number) as [number, number];
        return v0Rows(id, y).map((r) => key(x, r));
      }),
    },
  ]),
);
