import type { TiledMapJson } from "./map";

/**
 * The farmhouse as the thatched cottage (note 119 decision 3 and step 7): one building
 * sprite over the house footprint, sorted with the figures, so the player walks behind
 * its roof and in front of its base. Pure placement maths; the scene draws it.
 */

/** The maps whose house collision is fitted to the cottage: every farm map so far. */
export const COTTAGE_MAPS: readonly string[] = ["farm", "farm-woodland"];

/** The cottage sheet key for a season (`art/buildings/buildings-<season>.png`). */
export const cottageKey = (season: string): string =>
  `building-cottage-${season}`;

/** The placeholder tile ids a house is stamped from: wall, roof and door. */
export const HOUSE_TILE_IDS: readonly number[] = [7, 8, 9];

/**
 * Where things are in the cottage picture (160 by 145, `art/buildings`, note 125 step 6;
 * numbers from `art-source/objects/cottage2-spec.json`), in its pixels:
 * the door's centre column (the doorstep runs 69 to 91), the bottom row of the walls,
 * the line a figure must be below to stand in front, and the solid part, the lower
 * roof, the walls and the step, whose tiles stay blocked. The upper roof is walked behind.
 */
export const COTTAGE_ART: CottageArt = {
  width: 160,
  height: 145,
  doorX: 80,
  baseRow: 140,
  solid: { x: 2, y: 33, w: 156, h: 112 },
};

/**
 * What stands on or by the cottage picture (note 119 step 12.15), in its pixels: the
 * chimney pot's top middle (where the smoke starts, one row above the pot's top), the top
 * left of each window's lit panes (8 by 4), and the water butt and the woodpile, each by
 * its left edge, its size, and `feetY`, the picture row just under its feet. Both stand
 * against the walls on tiles the cottage's solid part already blocks (a test checks), so
 * no tile changes: they are look only.
 */
export const COTTAGE_DETAILS = {
  smoke: { x: 106, y: 1 },
  windows: [
    { x: 33, y: 114 },
    { x: 113, y: 114 },
  ],
  butt: { x: 6, feetY: 143, w: 15, h: 19 },
  woodpile: { x: 136, feetY: 143, w: 18, h: 12 },
} as const;

/**
 * Spots kept clean on the tier 0 picture for the later tiers' overlays (note 125 step 6
 * rulings; rects in the picture's pixels, `tier` the house tier that draws there).
 * Read by `cottageOverlays` and `cottageWindowSpots`.
 */
export const COTTAGE_TIER_SPOTS = {
  /** Tier 1: a second chimney left of the ridge, with its own smoke. */
  secondChimney: { x: 34, y: 4, w: 9, h: 23, tier: 1, smoke: { x: 38, y: 3 } },
  /** Tier 1: a window box under the right ground window's sill. */
  windowBox: { x: 111, y: 126, w: 19, h: 6, tier: 1 },
  /** Tier 2: the lit panes (15 by 7) of the two roof storey windows. */
  dormers: [
    { x: 33, y: 83, tier: 2 },
    { x: 113, y: 83, tier: 2 },
  ],
  /** Tier 3: a cellar hatch at the wall foot between the left window and the door. */
  cellarHatch: { x: 50, y: 130, w: 16, h: 10, tier: 3 },
  /** Tier 3: a stone plinth along the wall foot. */
  plinth: { x: 4, y: 134, w: 152, h: 7, tier: 3 },
} as const;

/** The house tiers that change the cottage's drawing (note 41 and note 125 step 6). */
export const COTTAGE_TIERS = [0, 1, 2, 3] as const;

/** Clamp a house tier to 0 to 3 (undefined is tier 0). */
const tierOf = (tier: number | undefined): number =>
  Math.min(Math.max(Math.trunc(tier ?? 0), 0), 3);

/** Tiers 0 and 1 draw the low cottage, tiers 2 and 3 the tall one (the roof storey). */
export const cottageIsTall = (tier: number | undefined): boolean =>
  tierOf(tier) >= 2;

/** The base picture's sheet key for a house tier and season. */
export function cottageBaseKey(
  season: string,
  tier: number | undefined,
): string {
  return cottageIsTall(tier)
    ? cottageKey(season)
    : `building-cottage-low-${season}`;
}

/** An overlay picture's sheet key for a season (`cottage-<name>-<season>`). */
export const cottageOverlayKey = (name: string, season: string): string =>
  `cottage-${name}-${season}`;

/**
 * Where things are on the low base (rows above the low roof are empty; spec `low` block):
 * the main chimney's smoke start and the second chimney's spot, both 42 rows below the
 * tall picture's. The walls, windows, butt and woodpile are the tall picture's pixels.
 */
export const COTTAGE_LOW = {
  smoke: { x: 106, y: 43 },
  secondChimney: { x: 34, y: 46, smoke: { x: 38, y: 45 } },
} as const;

/** One overlay picture drawn on the base at a spot, by its top left pixel in the picture. */
export interface CottageOverlay {
  /** The overlay's name in its sheet key (`cottage-<name>-<season>`). */
  name: "chimney2" | "windowbox" | "hatch" | "plinth";
  x: number;
  y: number;
}

/** The overlays a house tier draws on its base, in draw order (each tier keeps the last's). */
export function cottageOverlays(tier: number | undefined): CottageOverlay[] {
  const t = tierOf(tier);
  const out: CottageOverlay[] = [];
  const box = COTTAGE_TIER_SPOTS.windowBox;
  if (t === 1)
    out.push({
      name: "chimney2",
      x: COTTAGE_LOW.secondChimney.x,
      y: COTTAGE_LOW.secondChimney.y,
    });
  if (t >= 2)
    out.push({
      name: "chimney2",
      x: COTTAGE_TIER_SPOTS.secondChimney.x,
      y: COTTAGE_TIER_SPOTS.secondChimney.y,
    });
  if (t >= 1) out.push({ name: "windowbox", x: box.x, y: box.y });
  if (t >= 3) {
    const h = COTTAGE_TIER_SPOTS.cellarHatch;
    const p = COTTAGE_TIER_SPOTS.plinth;
    out.push({ name: "hatch", x: h.x, y: h.y });
    out.push({ name: "plinth", x: p.x, y: p.y });
  }
  return out;
}

/** Where the chimney smoke starts for a tier, in the picture's pixels: one spot, two from tier 1. */
export function cottageSmokeSpots(
  tier: number | undefined,
): { x: number; y: number }[] {
  const t = tierOf(tier);
  const tall = cottageIsTall(t);
  const spots: { x: number; y: number }[] = [
    tall ? COTTAGE_DETAILS.smoke : COTTAGE_LOW.smoke,
  ];
  if (t >= 1)
    spots.push(
      tall
        ? COTTAGE_TIER_SPOTS.secondChimney.smoke
        : COTTAGE_LOW.secondChimney.smoke,
    );
  return spots.map((s) => ({ x: s.x, y: s.y }));
}

/** The lit pane spots (top left, 15 by 7) for a tier: the ground windows, plus the dormers from tier 2. */
export function cottageWindowSpots(
  tier: number | undefined,
): { x: number; y: number }[] {
  const spots: { x: number; y: number }[] = COTTAGE_DETAILS.windows.map(
    (w) => ({ x: w.x, y: w.y }),
  );
  if (tierOf(tier) >= 2)
    for (const d of COTTAGE_TIER_SPOTS.dormers) spots.push({ x: d.x, y: d.y });
  return spots;
}

export interface CottageArt {
  width: number;
  height: number;
  doorX: number;
  baseRow: number;
  solid: { x: number; y: number; w: number; h: number };
}

/**
 * Whether the cottage sprite draws instead of the placeholder house: on a cottage map,
 * at every house tier (the low or the tall base), when a sheet gave the season's cottage. The map art and the
 * collision both ask this, so what blocks matches what is drawn.
 */
export function cottageDraws(o: {
  mapId: string;
  houseTier: number | undefined;
  hasSheet: boolean;
}): boolean {
  return COTTAGE_MAPS.includes(o.mapId) && o.hasSheet;
}

/** Where the cottage goes, for an image drawn with origin (0.5, 1). */
export interface CottagePlacement {
  /** World x of the picture's bottom centre. */
  x: number;
  /** World y of the picture's bottom edge. */
  y: number;
  /** World y it sorts by: the bottom edge of the walls. Feet below it draw in front. */
  depthY: number;
  /** The picture row the fade area ends at (for the canopy fade): the same line. */
  fadeRow: number;
  /** The picture's left and top edges in world pixels. */
  left: number;
  top: number;
}

/**
 * Place the cottage so its door stands on the house door tile: the door's centre column
 * over the tile's centre, the doorstep's bottom row on the tile's bottom row.
 * `anchor` is the sheet's anchor (the doorstep's bottom row) when the name file gives one.
 */
export function placeCottage(
  door: { x: number; y: number },
  tileSize: number,
  art: CottageArt = COTTAGE_ART,
  anchor?: readonly [number, number],
): CottagePlacement {
  const ay = anchor?.[1] ?? art.height - 1;
  const left = door.x * tileSize + Math.floor(tileSize / 2) - art.doorX;
  // The anchor row sits on the door tile's last pixel row.
  const top = (door.y + 1) * tileSize - 1 - ay;
  return {
    x: left + art.width / 2,
    y: top + art.height,
    depthY: top + art.baseRow + 1,
    fadeRow: art.baseRow + 1,
    left,
    top,
  };
}

/**
 * The house's placeholder cells: the wall, roof and door tiles joined (4 ways) to the
 * house door cell. `tileAt` reads the objects layer; `ids` are the wall, roof and door ids.
 */
export function houseFootprint(
  tileAt: (x: number, y: number) => number,
  door: { x: number; y: number },
  ids: readonly number[],
): Set<string> {
  const seen = new Set<string>();
  if (!ids.includes(tileAt(door.x, door.y))) return seen;
  const queue = [door];
  seen.add(`${door.x},${door.y}`);
  while (queue.length > 0) {
    const c = queue.pop()!;
    for (const [dx, dy] of [
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
    ] as const) {
      const x = c.x + dx;
      const y = c.y + dy;
      const k = `${x},${y}`;
      if (seen.has(k) || !ids.includes(tileAt(x, y))) continue;
      seen.add(k);
      queue.push({ x, y });
    }
  }
  return seen;
}

/** The house door (the map's `house` exit) and the placeholder cells joined to it. */
export function houseOf(
  json: TiledMapJson,
): { door: { x: number; y: number }; cells: Set<string> } | undefined {
  const ts = json.tilewidth;
  const exit = json.layers
    .flatMap((l) => l.objects ?? [])
    .find((o) => o.name === "house");
  const objects = json.layers.find((l) => l.name === "objects")?.data;
  if (!exit || !objects) return undefined;
  const door = { x: Math.floor(exit.x / ts), y: Math.floor(exit.y / ts) };
  const tileAt = (x: number, y: number) =>
    x < 0 || y < 0 || x >= json.width || y >= json.height
      ? 0
      : (objects[y * json.width + x] ?? 0);
  const cells = houseFootprint(tileAt, door, HOUSE_TILE_IDS);
  return cells.size > 0 ? { door, cells } : undefined;
}

/**
 * The tiles of the house footprint the cottage leaves open: those its solid part does
 * not touch (the upper roof's rows, and a column it does not reach). The map's
 * collision keeps the placeholder's whole block; the scene opens these only when the
 * cottage draws.
 */
export function cottageOpenTiles(
  json: TiledMapJson,
  art: CottageArt = COTTAGE_ART,
  anchor?: readonly [number, number],
): { x: number; y: number }[] {
  const house = houseOf(json);
  if (!house) return [];
  const ts = json.tilewidth;
  const at = placeCottage(house.door, ts, art, anchor);
  const sx0 = at.left + art.solid.x;
  const sy0 = at.top + art.solid.y;
  const sx1 = sx0 + art.solid.w;
  const sy1 = sy0 + art.solid.h;
  const out: { x: number; y: number }[] = [];
  for (const key of house.cells) {
    const [x, y] = key.split(",").map(Number) as [number, number];
    const touches =
      x * ts < sx1 && (x + 1) * ts > sx0 && y * ts < sy1 && (y + 1) * ts > sy0;
    if (!touches) out.push({ x, y });
  }
  return out.sort((a, b) => a.y - b.y || a.x - b.x);
}
