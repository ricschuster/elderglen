import {
  GROUND_LAYER,
  layerBase,
  type TiledLayer,
  type TiledMapJson,
} from "./map";

/**
 * The interior shell picker (note 133 I1e): which piece of an interior set to draw in each
 * cell of a room grid. A port of the key frame's renderer
 * (`art-source/interiors/human/seed.py` `render`, `art-source/interiors/keyframe_farmhouse.py`):
 * top walls are 3 row face strips, wall tops are the rim (7 px of wall next to the room, the
 * rest void), floors are 48 by 48 flag blocks picked per 3 by 3 tile group. Free of Phaser and
 * the DOM; the painter is `src/scenes/art-interiors.ts`.
 */

export const TS = 16;
/** The rim width in px: the cap line and the side and bottom caps. */
export const RIM = 7;
/** The rim colour classes: the lip, the inner bevel, the bevel, the lit edge, the outline, void. */
export const RIM_VOID = 5;
/** A pixel the rule leaves alone (face or floor). */
export const NO_RIM = 255;

export type ShellCell = "F" | "W" | ".";

export interface ShellGrid {
  width: number;
  height: number;
  cells: ShellCell[];
}

const WALL_TILE = 7;
/** The tile id of a door or stair cell in the placeholder tileset (`TILE.door`). */
const DOOR_TILE = 9;

/** Which column of a stair a cell is: the dwarf wall on the left, the right, or the treads. */
export type StairRole = "left" | "tread" | "right";

/** A grid from tile ids: 0 is outside, 7 a wall, anything else a floor. */
export function gridFromIds(
  ids: ArrayLike<number>,
  width: number,
  height: number,
): ShellGrid {
  const cells: ShellCell[] = [];
  for (let i = 0; i < width * height; i++) {
    const id = ids[i] ?? 0;
    cells.push(id === 0 ? "." : id === WALL_TILE ? "W" : "F");
  }
  return { width, height, cells };
}

/** A grid from rows of `.`, `W` and `F` (tests and the named pieces). */
export function gridFromRows(rows: readonly string[]): ShellGrid {
  const width = rows[0]?.length ?? 0;
  return {
    width,
    height: rows.length,
    cells: rows.join("").split("") as ShellCell[],
  };
}

const at = (g: ShellGrid, x: number, y: number): ShellCell =>
  x < 0 || y < 0 || x >= g.width || y >= g.height
    ? "."
    : (g.cells[y * g.width + x] ?? ".");

/** The face row of a wall cell (0 top, 2 bottom) with a floor 1 to 3 cells below through walls; -1 else. */
export function faceRow(g: ShellGrid, x: number, y: number): number {
  if (at(g, x, y) !== "W") return -1;
  for (let d = 1; d <= 3; d++) {
    if (y + d >= g.height) return -1;
    const c = at(g, x, y + d);
    if (c === "F") return 3 - d;
    if (c !== "W") return -1;
  }
  return -1;
}

/** Which bands of a face cell the rim covers: the cap line on top, a wall end beside a floor. */
function bands(g: ShellGrid, x: number, y: number, k: number) {
  return {
    top: k === 0 && !(y > 0 && faceRow(g, x, y - 1) >= 0),
    left: at(g, x - 1, y) === "F",
    right: at(g, x + 1, y) === "F",
  };
}

type Rect = [number, number, number, number]; // x0, y0, x1, y1 (exclusive), cell px

/** The part of a cell that is room (floor, or a face outside its bands), or null. */
function insideRect(g: ShellGrid, x: number, y: number): Rect | null {
  const c = at(g, x, y);
  if (c === "F") return [0, 0, TS, TS];
  const k = faceRow(g, x, y);
  if (c !== "W" || k < 0) return null;
  const b = bands(g, x, y, k);
  return [b.left ? RIM : 0, b.top ? RIM : 0, b.right ? TS - RIM : TS, TS];
}

function rimClass(d: number): number {
  if (d <= 1) return 0;
  if (d <= 2) return 1;
  if (d <= RIM - 1.5) return 2;
  if (d <= RIM - 0.6) return 3;
  if (d <= RIM + 0.4) return 4;
  return RIM_VOID;
}

/**
 * The rim rule (`rim` in the seed): each rim pixel of a cell coloured by its distance to the
 * nearest room pixel in the 3 by 3 neighbourhood. A wall cell that is not a face is all rim; a
 * face is rim on its bands. NO_RIM elsewhere; null for a cell with no rim.
 */
export function rimClasses(
  g: ShellGrid,
  x: number,
  y: number,
): Uint8Array | null {
  if (at(g, x, y) !== "W") return null;
  const k = faceRow(g, x, y);
  const b = k >= 0 ? bands(g, x, y, k) : null;
  if (b && !b.top && !b.left && !b.right) return null;
  const rects: Rect[] = [];
  for (let dy = -1; dy <= 1; dy++)
    for (let dx = -1; dx <= 1; dx++) {
      const r = insideRect(g, x + dx, y + dy);
      if (r)
        rects.push([
          r[0] + dx * TS,
          r[1] + dy * TS,
          r[2] + dx * TS,
          r[3] + dy * TS,
        ]);
    }
  const out = new Uint8Array(TS * TS).fill(NO_RIM);
  for (let py = 0; py < TS; py++)
    for (let px = 0; px < TS; px++) {
      if (
        b &&
        !(
          (b.top && py < RIM) ||
          (b.left && px < RIM) ||
          (b.right && px >= TS - RIM)
        )
      )
        continue;
      let best = Infinity;
      for (const [x0, y0, x1, y1] of rects) {
        const gx = Math.max(x0 - px, 0, px - (x1 - 1));
        const gy = Math.max(y0 - py, 0, py - (y1 - 1));
        best = Math.min(best, Math.hypot(gx, gy));
      }
      out[py * TS + px] = rimClass(best > RIM + 1 ? RIM + 2 : best);
    }
  return out;
}

/** The named wall tops: the grid the seed cut each from, and the cell. */
const CAPS: Record<string, [string[], number, number]> = {
  "cap-left": [["WWF", "WWF", "WWF"], 1, 1],
  "cap-right": [["FWW", "FWW", "FWW"], 1, 1],
  "cap-bottom": [["FFF", "WWW", "WWW"], 1, 1],
  "corner-out-tl": [["....", "WWWW", "WWWW", "WWWW", "WFFF", "WFFF"], 0, 1],
  "corner-out-tr": [["....", "WWWW", "WWWW", "WWWW", "FFFW", "FFFW"], 3, 1],
  "corner-out-bl": [["WFF", "WFF", "WWW"], 0, 2],
  "corner-out-br": [["FFW", "FFW", "WWW"], 2, 2],
  "notch-left": [["FFF", "WFW", "WFW"], 0, 1],
  "notch-right": [["FFF", "WFW", "WFW"], 2, 1],
  "stub-top": [["FFF", "FWF", "FWF"], 1, 1],
};
/** The overlays on a face: the grid, the cell, and the pixels the overlay covers. */
const OVERLAYS: Record<
  string,
  [string[], number, number, (px: number, py: number) => boolean]
> = {
  "cap-top": [["...", "WWW", "WWW", "WWW", "FFF"], 1, 1, (_, py) => py < RIM],
  "face-end-left": [["....", "FWWW", "FWWW", "FFFF"], 1, 2, (px) => px < RIM],
  "face-end-right": [
    ["....", "WWWF", "WWWF", "FFFF"],
    2,
    2,
    (px) => px >= TS - RIM,
  ],
};

let signatures: Map<string, Uint8Array> | undefined;
function signature(name: string): Uint8Array {
  if (!signatures) {
    signatures = new Map();
    for (const [n, [rows, cx, cy]] of [
      ...Object.entries(CAPS),
      ...Object.entries(OVERLAYS).map(
        ([n, [r, cx, cy]]) => [n, [r, cx, cy]] as const,
      ),
    ])
      signatures.set(n, rimClasses(gridFromRows(rows), cx, cy)!);
  }
  return signatures.get(name)!;
}

const sameAll = (a: Uint8Array, b: Uint8Array) => a.every((v, i) => v === b[i]);

/** The floor blocks in pick order: `flag-d` holds the one grey flag, once in seven groups. */
export const FLAG_BLOCKS = [
  "flag-a",
  "flag-b",
  "flag-c",
  "flag-a",
  "flag-b",
  "flag-c",
  "flag-d",
] as const;

/** The flag block of the 3 by 3 tile group holding map cell x, y (the key frame's hash). */
export function flagBlock(x: number, y: number): string {
  const bx = Math.floor(x / 3);
  const by = Math.floor(y / 3);
  const h = ((bx * 73856093) ^ (by * 19349663) ^ (bx * by * 83492791)) & 0xffff;
  return FLAG_BLOCKS[h % FLAG_BLOCKS.length]!;
}

/**
 * The farm house's face strip per map column (the key frame's choice: posts, patches). The window
 * lintel strip goes in a built-in window's own wall only (`houseWindowFace`, note 135).
 */
export const HOUSE_STRIPS: Readonly<Record<number, string>> = {
  26: "post",
  33: "post",
  38: "post",
  42: "post",
  47: "post",
  29: "patch",
  50: "patch",
};

export const defaultStrip = (x: number): string =>
  HOUSE_STRIPS[x] ?? (x % 2 ? "plain-0" : "plain-1");

/** What to draw in one cell, bottom to top: `base`, then `rule` pixels, then `overlays`, then `shade`. */
export interface CellArt {
  /** A piece of the set: `face-<strip>-<row>`, `flag-<block>-<i>`, `passage`, `doorway`, `void` or a wall top. */
  base: string;
  /** Rim classes (0 to 5) the rule draws where no named piece covers it; NO_RIM leaves the pixel. */
  rule?: Uint8Array;
  overlays: string[];
  /** Floor pixels one step darker (the 2 px contact shade), 1 per pixel. */
  shade?: Uint8Array;
}

export interface PickOptions {
  /** Cells (y * width + x) that are a doorway out. */
  doors?: ReadonlySet<number>;
  /** The face strip of a face cell. */
  strip?: (x: number, y: number) => string;
  /** Stair cells (y * width + x) and their column; drawn before a doorway or a floor. */
  stairs?: ReadonlyMap<number, StairRole>;
}

function contactShade(
  g: ShellGrid,
  x: number,
  y: number,
): Uint8Array | undefined {
  const off = (dx: number, dy: number) => {
    const c = at(g, x + dx, y + dy);
    const onMap =
      x + dx >= 0 && y + dy >= 0 && x + dx < g.width && y + dy < g.height;
    return onMap && c !== "F";
  };
  const n = off(0, -1);
  const s = off(0, 1);
  const w = off(-1, 0);
  const e = off(1, 0);
  const corners = [off(-1, -1), off(1, -1), off(-1, 1), off(1, 1)];
  if (!n && !s && !w && !e && !corners.some(Boolean)) return undefined;
  const m = new Uint8Array(TS * TS);
  for (let py = 0; py < TS; py++)
    for (let px = 0; px < TS; px++) {
      const hit =
        (n && py < 2) ||
        (s && py >= TS - 2) ||
        (w && px < 2) ||
        (e && px >= TS - 2) ||
        (corners[0] && px === 0 && py === 0) ||
        (corners[1] && px === TS - 1 && py === 0) ||
        (corners[2] && px === 0 && py === TS - 1) ||
        (corners[3] && px === TS - 1 && py === TS - 1);
      if (hit) m[py * TS + px] = 1;
    }
  return m;
}

/**
 * An outside cell touching the house (8 neighbours): drawn as void, so the margin has no
 * black notches in its corners where the map left the tile blank.
 */
export function nearRoom(g: ShellGrid, x: number, y: number): boolean {
  for (let dy = -1; dy <= 1; dy++)
    for (let dx = -1; dx <= 1; dx++)
      if ((dx || dy) && at(g, x + dx, y + dy) !== ".") return true;
  return false;
}

/** What to draw at map cell x, y, or null for an outside cell. */
export function pickCell(
  g: ShellGrid,
  x: number,
  y: number,
  options: PickOptions = {},
): CellArt | null {
  const c = at(g, x, y);
  if (c === ".")
    return nearRoom(g, x, y) ? { base: "void", overlays: [] } : null;
  if (c === "F") {
    const stair = options.stairs?.get(y * g.width + x);
    if (stair) return { base: `stair-${stair}`, overlays: [] };
    if (options.doors?.has(y * g.width + x))
      return { base: "doorway", overlays: [] };
    const shade = contactShade(g, x, y);
    // a floor between two walls is the door passage through a thick wall (I1c)
    if (at(g, x - 1, y) === "W" && at(g, x + 1, y) === "W")
      return { base: "passage", overlays: [], shade };
    const i = (y % 3) * 3 + (x % 3);
    return { base: `${flagBlock(x, y)}-${i}`, overlays: [], shade };
  }
  const k = faceRow(g, x, y);
  const cls = rimClasses(g, x, y);
  if (k >= 0) {
    const strip = (options.strip ?? defaultStrip)(x, y);
    const art: CellArt = { base: `face-${strip}-${k}`, overlays: [] };
    if (!cls) return art;
    const covered = new Uint8Array(TS * TS);
    for (const [name, [, , , mask]] of Object.entries(OVERLAYS)) {
      const sig = signature(name);
      let ok = true;
      for (let i = 0; i < TS * TS && ok; i++)
        if (mask(i % TS, Math.floor(i / TS)) && cls[i] !== sig[i]) ok = false;
      if (!ok) continue;
      art.overlays.push(name);
      for (let i = 0; i < TS * TS; i++)
        if (mask(i % TS, Math.floor(i / TS))) covered[i] = 1;
    }
    const rule = cls.map((v, i) => (covered[i] ? NO_RIM : v));
    if (rule.some((v) => v !== NO_RIM)) art.rule = rule;
    return art;
  }
  if (!cls || cls.every((v) => v === RIM_VOID))
    return { base: "void", overlays: [] };
  for (const name of Object.keys(CAPS))
    if (sameAll(cls, signature(name))) return { base: name, overlays: [] };
  return { base: "void", rule: cls, overlays: [] };
}

/** A fixture placed by a `markers-fixtures*` layer. */
export interface ShellFixture {
  name: string;
  x: number;
  y: number;
  w: number;
  /** The fixture tile layer it belongs to. */
  layer: string;
}

export interface Shell {
  grid: ShellGrid;
  /** Per cell, the index in `layers` of the topmost ground layer holding it; -1 if none. */
  owner: Int16Array;
  doors: Set<number>;
  /** Stair cells (y * width + x) with their column, on the topmost layer holding the cell. */
  stairs: Map<number, StairRole>;
  /** Entry points (cells) inside the doors. */
  entries: { x: number; y: number }[];
  fixtures: ShellFixture[];
  pick(x: number, y: number): CellArt | null;
}

/**
 * The shell of a map from its visible tile layers in draw order: the ground layers composed
 * (a non empty cell of a later layer wins), exits on floor cells as doorways, the entries and
 * the fixtures of the visible fixture layers.
 */
export function composeShell(
  json: TiledMapJson,
  layers: readonly TiledLayer[],
  strip: (x: number, y: number) => string = defaultStrip,
): Shell {
  const { width, height } = json;
  const ids = new Int32Array(width * height);
  const owner = new Int16Array(width * height).fill(-1);
  layers.forEach((layer, li) => {
    if (layerBase(layer.name) !== GROUND_LAYER || !layer.data) return;
    layer.data.forEach((id, i) => {
      if (!id) return;
      ids[i] = id;
      owner[i] = li;
    });
  });
  const grid = gridFromIds(ids, width, height);
  const doors = new Set<number>();
  const stairs = new Map<number, StairRole>();
  const entries: { x: number; y: number }[] = [];
  const floor = (x: number, y: number) => at(grid, x, y) === "F";
  for (const l of json.layers) {
    if (!l.name.startsWith("markers") || l.name.startsWith("markers-fixtures"))
      continue;
    for (const o of l.objects ?? []) {
      const kind = o.type ?? o.class;
      const x0 = Math.floor(o.x / TS);
      const y0 = Math.floor(o.y / TS);
      if (kind === "exit") {
        const w = Math.max(1, Math.round((o.width ?? TS) / TS));
        const h = Math.max(1, Math.round((o.height ?? TS) / TS));
        for (let y = y0; y < y0 + h; y++)
          for (let x = x0; x < x0 + w; x++)
            if (floor(x, y)) doors.add(y * width + x);
      } else if (kind === "stairs") {
        // A `stairs` rect marks the run; a cell counts only while the topmost ground layer
        // holding it has the door tile there, so a stair of a tier or renovation layer is
        // a stair only while that layer is drawn.
        const w = Math.max(1, Math.round((o.width ?? TS) / TS));
        const h = Math.max(1, Math.round((o.height ?? TS) / TS));
        for (let y = y0; y < y0 + h; y++)
          for (let x = x0; x < x0 + w; x++)
            if (ids[y * width + x] === DOOR_TILE)
              stairs.set(
                y * width + x,
                w === 1
                  ? "tread"
                  : x === x0
                    ? "left"
                    : x === x0 + w - 1
                      ? "right"
                      : "tread",
              );
      } else if (kind === "entry" && floor(x0, y0))
        entries.push({ x: x0, y: y0 });
    }
  }
  const fixtures: ShellFixture[] = [];
  for (const layer of layers) {
    if (!layer.name.startsWith("fixtures")) continue;
    const marks = json.layers.find((l) => l.name === `markers-${layer.name}`);
    for (const o of marks?.objects ?? [])
      fixtures.push({
        name: o.name,
        x: Math.floor(o.x / TS),
        y: Math.floor(o.y / TS),
        w: Math.max(1, Math.round((o.width ?? TS) / TS)),
        layer: layer.name,
      });
  }
  const cache = new Map<number, CellArt | null>();
  return {
    grid,
    owner,
    doors,
    stairs,
    entries,
    fixtures,
    pick(x, y) {
      const i = y * width + x;
      if (!cache.has(i))
        cache.set(i, pickCell(grid, x, y, { doors, strip, stairs }));
      return cache.get(i)!;
    },
  };
}

/**
 * The part of a wall cell the wallpaper covers, in cell px [x0, y0, x1, y1): the face below
 * its cap line and between its wall ends (ruling 2: the whole face, never the cap). Null for
 * a cell that is not a face.
 */
export function wallpaperRect(
  g: ShellGrid,
  x: number,
  y: number,
): [number, number, number, number] | null {
  if (faceRow(g, x, y) < 0) return null;
  return insideRect(g, x, y);
}
