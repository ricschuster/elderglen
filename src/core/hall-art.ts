import hallArt from "../content/hall-art.json";

/**
 * The village hall drawn from its approved key frames (note 136, owner ruling V6s): baked region
 * pictures, one restored and one ruined per region (six rooms and "shared"), written by
 * `art-source/interiors/export.py hall` with `src/content/hall-art.json` saying where each goes.
 * A room's region is restored once the room is in `Hall.completedRooms`; "shared" (the great hall,
 * the hearth bay, the entry hall, the passages) only once every room is. Free of Phaser and the DOM;
 * the painter is `src/scenes/farm-draw.ts` (`drawHall`).
 */

/** The map drawn this way. */
export const HALL_ART_MAP = "hall";

export type HallState = "restored" | "ruined";

interface RegionDef {
  /** Pixel rect [x0, y0, x1, y1], walls included ("shared": the whole map, the room rects clear). */
  rect: number[];
  /** The hall room id whose completion restores it; none for "shared". */
  room?: string;
}
interface Placed {
  key: string;
  region: string;
  x: number;
  y: number;
}

const data = hallArt as {
  size: number[];
  regions: Record<string, RegionDef>;
  seams: Placed[];
  fronts: (Placed & { state: HallState; foot: number })[];
  lamps: { x: number; y: number; flip: boolean; region: string }[];
  windows: { x: number; y: number; region: string }[];
  /** Blocked tiles [x, y] per state and region (note 136 V6s2), the piece bases written by the export. */
  blocks: Record<HallState, Record<string, number[][]>>;
  /** The plaque (V6s3): its pixel rect, the six marks' top left spots and their textures. */
  plaque: { rect: number[]; spots: number[][]; unlit: string; lit: string[] };
};

export const SHARED_REGION = "shared";
/** Region names: the six rooms, then "shared". */
export const HALL_REGIONS: readonly string[] = Object.keys(data.regions);
/** The pixel rect of a region. */
export const regionRect = (region: string): readonly number[] =>
  data.regions[region]!.rect;
/** The room ids the regions stand for (six). */
export const HALL_ROOM_IDS: readonly string[] = HALL_REGIONS.flatMap((r) => {
  const room = data.regions[r]!.room;
  return room ? [room] : [];
});

/** The hall room id a region stands for (none for "shared"). */
export const hallRegionRoom = (region: string): string | undefined =>
  data.regions[region]?.room;

/** Each region's state for a set of completed room ids. */
export function hallRegionStates(
  completed: ReadonlySet<string>,
): Record<string, HallState> {
  const out: Record<string, HallState> = {};
  for (const r of HALL_REGIONS) {
    const room = data.regions[r]!.room;
    const done = room
      ? completed.has(room)
      : HALL_ROOM_IDS.every((id) => completed.has(id));
    out[r] = done ? "restored" : "ruined";
  }
  return out;
}

/** The texture key of a region's picture in a state. */
export const hallRegionKey = (region: string, state: HallState): string =>
  `int-hall-${region}-${state}`;

/** The seams to draw: a restored room's sill and spill while "shared" is still ruined. */
export function hallSeams(states: Record<string, HallState>): Placed[] {
  if (states[SHARED_REGION] === "restored") return [];
  return data.seams.filter((s) => states[s.region] === "restored");
}

/** The fronts (pixels a person can stand behind) of the pictures shown, each with its foot y in pixels. */
export function hallFronts(
  states: Record<string, HallState>,
): (Placed & { foot: number })[] {
  return data.fronts.filter((f) => states[f.region] === f.state);
}

/** The built-in lamps that burn: only in restored regions (a ruined room has bracket stubs). Pixels, top left. */
export function hallLamps(
  states: Record<string, HallState>,
): { x: number; y: number; flip: boolean }[] {
  return data.lamps.filter((l) => states[l.region] === "restored");
}

/** The windows (16 by 32, top left in pixels): the night glass goes over them. */
export const HALL_WINDOWS: readonly { x: number; y: number }[] = data.windows;

const blockSets: Record<HallState, Map<string, Set<number>>> = {
  restored: new Map(),
  ruined: new Map(),
};
for (const st of ["restored", "ruined"] as const)
  for (const [r, tiles] of Object.entries(data.blocks[st]))
    blockSets[st].set(r, new Set(tiles.map(([x, y]) => y! * 1000 + x!)));

/**
 * True when a hall furniture or wreckage piece stands on the tile in the shown state (note 136, ruling 4): a
 * restored region blocks its furniture, a ruined one only big wreckage. The map's walls are the map's.
 */
export function hallTileBlocked(
  states: Record<string, HallState>,
  x: number,
  y: number,
): boolean {
  const key = y * 1000 + x;
  for (const r of HALL_REGIONS)
    if (blockSets[states[r]!].get(r)?.has(key)) return true;
  return false;
}

/** The blocked tiles [x, y] of the shown states (the review image and the tests). */
export function hallBlockedTiles(
  states: Record<string, HallState>,
): [number, number][] {
  return HALL_REGIONS.flatMap((r) => data.blocks[states[r]!][r] ?? []).map(
    ([x, y]) => [x!, y!],
  );
}

/** The plaque's pixel rect [x0, y0, x1, y1] and its six marks (spot top left, 9 by 9) with the unlit and lit keys. */
export const HALL_PLAQUE = data.plaque;

/** The wash over a hall room that is not ready (locked, or no bundles yet), V6s3: [colour, alpha]. */
export const HALL_NOT_READY_WASH: readonly [number, number] = [0x606870, 0.35];

/**
 * The wash over a room's region on the baked hall: none for done and ready (the pictures show the state), a lighter
 * grey for a room that is not ready. Other maps keep their placeholder wash.
 */
export function hallWash(
  status: "done" | "ready" | "locked" | "empty",
): readonly [number, number] | undefined {
  return status === "locked" || status === "empty"
    ? HALL_NOT_READY_WASH
    : undefined;
}

/** The texture key of the mark at an index (one per room in the hall's order): lit or unlit. */
export const hallMarkKey = (index: number, lit: boolean): string =>
  lit ? data.plaque.lit[index]! : data.plaque.unlit;
