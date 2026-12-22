import roomData from "../content/interior-rooms.json";
import { floorSource, coveringKey } from "./coverings";
import {
  faceRow,
  gridFromRows,
  nearRoom,
  NO_RIM,
  RIM,
  TS,
  type ShellGrid,
} from "./interior-shell";

/**
 * The room picker for sets with more than one look (note 136 V2): a map names its set and a
 * room table; each room takes a look of that set (the Brimmer shop timber, the burrow plaster)
 * and may take a covering (wallpaper and floor, note 135 ruling 3). A port of the Brimmer
 * seed's `render` (`art-source/interiors/brimmer/seed.py`): the rim rule over the whole map in
 * pixels, the barrel vault on a burrow face (`vault`, `drop`) and the rounded burrow corners
 * (a disk opening of the rooms, `R_ROUND`). The elf set (note 136 V4e) adds its own rule, the
 * arcade of `art-source/interiors/elf/seed.py` `render`: each face run cut into bays, the face's
 * top curving down to a grown rib on every bay edge (`arcadeOf`); the dwarf set (V5e) its pilasters of
 * `art-source/interiors/dwarf/seed.py` (`pilastersOf`). Free of Phaser and the DOM; the painter is
 * `src/scenes/art-interiors.ts`, the tables are `src/content/interior-rooms.json`.
 */

/** The vault: px the cap drops at a room's end, the haunch length, the corner radius. */
export const DROP = 14;
export const RUN = 40;
export const R_ROUND = 16;
/** The face rows (cap, rib, second rib) the vault moves down. */
export const SHIFT = 15;

/** The rim swatch column of the void (the timber rim is 0 to 4, the cream rim 6 to 10). */
export const ROOMS_VOID = 5;

export interface LookDef {
  /**
   * The face strip family (`tface` gives `tface-<kind>`). A name starting `int-` is a full texture
   * key, so a look can wear another set's strips (the steward's rooms, note 136 V6l; `pieceKey`).
   */
  face: string;
  /** The floor block family (`plank` gives `plank-a` to `-d`); `cover`: the 48 px picture. */
  floor: string;
  /**
   * `block`: a 3 by 3 block per hash, flipped across; `cell`: each cell its own ninth;
   * `weighted`: a 3 by 3 block per the elf key frame's hash from `weights`, never flipped;
   * `distinct`: the kingdom key frame's hash, but never the block of the block to the left or of
   * the two above it (V6c nice 11), with the optional `floorBond`; `stagger`: a block per 3 by 3
   * group, its seams shifted `floorStagger` cells per band plus a hash (`keyframe_steward.floor_at`,
   * the sitting room planks); `cover`: the one 48 by 48 `floor` picture, a ninth per cell;
   * `knight`: the look's own `blocks` in a knight's pattern, no neighbours alike (the farm set's
   * cobbles in the farmstead's pen, as `farm-interior.ts` lays them, note 142 N1f).
   */
  floorMix:
    "block" | "cell" | "weighted" | "distinct" | "stagger" | "cover" | "knight";
  /** `knight` only: the blocks of the look's floor (another set's family has its own). */
  blocks?: string[];
  /** `stagger` only: cells each band of 3 rows shifts the seams by. */
  floorStagger?: number;
  /**
   * `distinct` only: a running bond. Each band of 3 cell rows shifts this many cells per band step
   * (band index mod 3), so no 48 px grid shows (the kingdom key frame, `keyframe_outpost.floor_at`).
   */
  floorBond?: number;
  /** The block list `weighted` picks from (a block named twice is picked twice as often). */
  weights?: string[];
  /** The first rim swatch column of this look's rim (five classes). */
  rim: number;
  /** A barrel vault on the faces of a room (the cap and ribs drop toward its ends). */
  vault?: boolean;
  /** Rounded room corners (a disk opening of the room pixels). */
  round?: boolean;
  /** The elf arcade: grown ribs on bay edges, the face top curving down between them. */
  arcade?: ArcadeDef;
  /** The dwarf pilasters: a square pilaster on every bay edge and room corner of a face run. */
  pilasters?: { bay: number };
}

/** The elf arcade rule (`art-source/interiors/elf/seed.py`: `DROP`, `SHIFT`, `BAY`). */
export interface ArcadeDef {
  /** Px the face top drops at a rib. */
  drop: number;
  /** Face rows (cap zone and arch trim) the arch moves down. */
  shift: number;
  /** Cells a bay aims at; also the rib spacing of a shelf run. */
  bay: number;
  /**
   * Built-in name prefixes of tall shelves: a face run with one standing on its floor row has no
   * arch and no trim, a full height rib every `bay` cells (V4d1 review fix 5).
   */
  shelves: string[];
}

export interface RoomSetDef {
  prefix: string;
  /** The looks in rim priority order (the first wins a tie). */
  looks: Record<string, LookDef>;
  /** The floor blocks of a family. */
  blocks: string[];
  /** Small rooms the named rim pieces are cut from, one per look. */
  samples: Record<string, string[]>;
  /** Named rim pieces: the sample's look and the cell. */
  named: Record<string, [string, number, number]>;
  /** The shell has its own daylight picture, `<shell>-day`, so its windows lay no day patch on the floor (the greenhouse, note 142 N7a, N7b). */
  dayPainted?: boolean;
  /** Built-in lamp pictures of the set, each to the furniture id whose `light` radius it casts (note 136 V5). */
  lamps?: Record<string, string>;
  /**
   * The light pool of a lamp picture where its furniture's does not fit (note 142 N3f): the radius in
   * tiles, and how far the light's middle lies from the picture's left tile and foot row. A wide piece
   * needs it, or its pool sits on its left tile. A piece named only here is drawn burning, by day too,
   * and has no `-lit` picture.
   */
  pools?: Record<string, { radius: number; dx: number; dy: number }>;
  /** A hex colour the day patch under the set's windows is multiplied by: the sea's cool light (note 142 N8). */
  patchTint?: string;
}

/** The texture key of a set piece: a name starting `int-` is already a full key (another set's piece). */
export const pieceKey = (prefix: string, name: string): string =>
  name.startsWith("int-") ? name : prefix + name;

const distinctMemo = new WeakMap<RoomSetDef, Map<number, number>>();

/** The block index of floor group (bx, by) of a `distinct` look (`keyframe_outpost.pick`). */
function distinctPick(set: RoomSetDef, bx: number, by: number): number {
  let memo = distinctMemo.get(set);
  if (!memo) distinctMemo.set(set, (memo = new Map()));
  const key = by * 4096 + bx;
  const have = memo.get(key);
  if (have !== undefined) return have;
  const bad = new Set<number>();
  if (bx > 0) bad.add(distinctPick(set, bx - 1, by));
  if (by > 0) {
    bad.add(distinctPick(set, bx, by - 1));
    bad.add(distinctPick(set, bx + 1, by - 1));
  }
  let ok = set.blocks.map((_, i) => i).filter((i) => !bad.has(i));
  if (ok.length === 0) ok = [0];
  const hh =
    (Math.imul(bx, 73856093) ^
      Math.imul(by, 19349663) ^
      Math.imul(bx * by, 83492791)) &
    0xffff;
  const v = ok[hh % ok.length]!;
  memo.set(key, v);
  return v;
}

export type Rect4 = [number, number, number, number];

export interface RoomDef {
  name: string;
  /** Floor cells, inclusive. */
  rect: Rect4;
  look: string;
  wallpaper?: string;
  floor?: string;
}

export interface RoomsPlan {
  set: string;
  /**
   * The whole shell (floors, walls, wall tops) as one picture of the map's size, for rooms no cell can
   * follow: the round rooms of the hermit's tower (note 142 N4b). No cell is composed then.
   */
  shell?: string;
  /**
   * Rows the picture rises above the map's top edge (`<shell>-over`), where the map keeps only one row of
   * back wall: the greenhouse's glass and the farm cave's rock (note 142 N7a). The camera shows them too.
   */
  over?: number;
  rooms: RoomDef[];
  /** Floor cells in no room: the look they carry on. */
  /**
   * `blind`: a passage through a side wall whose wall above it is wall top, with no face of its own
   * (else that face shows as a sliver between the two rooms' rims, note 142 N1g).
   */
  passages: { rect: Rect4; look: string; blind?: boolean }[];
  /** Cells drawn as the `step` piece (a timber passage meeting a burrow room). */
  steps: [number, number][];
  /** Exit cells drawn as plain floor, not a doorway: the foot of a ladder on a back wall (note 142). */
  floorExits?: [number, number][];
  /** Face strip kind per map column, per look; others alternate `plain-0` and `plain-1`. */
  strips: Record<string, Record<string, string>>;
  /**
   * Built-in pieces: picture, tile x, foot row, optionally px to lift it (wall pieces), and
   * optionally 1 to draw it mirrored left to right within its own footprint (east-facing seats).
   * A window may end with the rows its day patch lies lower, past a case that stands under it (note 142 N4c).
   */
  builtins: [string, number, number, number?, number?, number?][];
}

/** A face cell: a 16 by 48 strip, the row of it, and the vault drop per column. */
export interface FaceArt {
  /** A set strip (`bface-plain-0`) or a covering texture key (`int-wallpaper-sprig`). */
  strip: string;
  cover: boolean;
  row: number;
  drops?: Uint8Array;
  /** The rows the drop moves down (the vault's `SHIFT` if unset). */
  shift?: number;
  /** A shelf run of the arcade: the trim rows (8 to 12) show the boards of rows 14 to 18. */
  noTrim?: boolean;
}

/** What to draw in one cell, bottom to top: base or face, rule pixels, overlays, shade. */
export interface RoomCellArt {
  /** A set piece (`plank-a-4`, `doorway`, `void`, a named rim piece); empty under a face or a covering floor. */
  base: string;
  /** A covering floor: its texture key and the cell's source pixel. */
  cover?: { key: string; sx: number; sy: number };
  /** The base drawn mirrored across (a flipped plank block). */
  flipX?: boolean;
  face?: FaceArt;
  /** Rim swatch columns (0 to 10) the rule draws where no named piece covers; NO_RIM leaves the pixel. */
  rule?: Uint8Array;
  /** The arcade's rib pixels on a face, as rim swatch columns (NO_RIM elsewhere), drawn as `rule`. */
  rib?: Uint8Array;
  /** Pixels (1) of a face where the strip's `-dn-<row>` cell (one step down) shows: a pilaster's shade. */
  dim?: Uint8Array;
  overlays: string[];
  /** Floor pixels in the contact shade, 1 per pixel. */
  shade?: Uint8Array;
}

export interface RoomsShell {
  grid: ShellGrid;
  /** The rim swatch column per pixel of a cell (NO_RIM off the rim). */
  classes(x: number, y: number): Uint8Array;
  pick(x: number, y: number): RoomCellArt | null;
  /** The pilasters of the map: px column of the bay edge and the floor row of its face run. */
  pilasters: { px: number; fy: number }[];
}

export const dropAt = (e: number): number =>
  Math.round(DROP * Math.max(0, 1 - e / RUN) ** 2);

const INF = 1e20;

/** Python's `round` (half to even), so the ports of the seeds' rules round as they do. */
export function pyRound(v: number): number {
  const f = Math.floor(v);
  const d = v - f;
  if (d !== 0.5) return d < 0.5 ? f : f + 1;
  return f % 2 === 0 ? f : f + 1;
}

/**
 * Cell boundaries of the bays of an n cell face run (the elf seed's `bays`, V4d2 fix 10): widths
 * 2 to 4 picked by a hash of the run, neighbours differing where the run allows; else even bays.
 */
export function bays(n: number, salt: number, bay: number): number[] {
  if (salt && n >= 4)
    for (let tries = 0; tries < 24; tries++) {
      const h = (salt * 2654435761 + tries * 40503) % 4294967296;
      const parts: number[] = [];
      let left = n;
      while (left > 0) {
        let wd = 2 + (Math.floor(h / 4 ** parts.length) % 3);
        if (left - wd === 1) wd += wd < 4 ? 1 : -1;
        wd = Math.min(wd, left);
        if (wd === 1 && parts.length) {
          parts[parts.length - 1]! += 1;
          break;
        }
        parts.push(wd);
        left -= wd;
      }
      if (
        parts.every((p) => p >= 2 && p <= 5) &&
        parts.every((p, i) => i === 0 || p !== parts[i - 1])
      ) {
        const b = [0];
        for (const p of parts) b.push(b[b.length - 1]! + p);
        return b;
      }
    }
  const nb = Math.max(1, pyRound(n / bay));
  return Array.from({ length: nb + 1 }, (_, i) => pyRound((i * n) / nb));
}

/** The drop at px column centre c of a bay from px b0 to b1: a round arch (`arch_drop`). */
export function archDrop(
  c: number,
  b0: number,
  b1: number,
  drop: number,
): number {
  const m = (b0 + b1) / 2;
  const h = (b1 - b0) / 2;
  const u = Math.min(1, Math.abs(c - m) / h);
  return pyRound(drop * (1 - Math.sqrt(Math.max(0, 1 - u * u))));
}

/** Rim swatch columns of the rib colours: silver 2 to 5 and the outline (as the rim), the vine greens. */
const RIB = { S2: 0, S3: 1, S4: 2, S5: 3, O: 4, N1: 6, N2: 7, N3: 8, N4: 9 };
const KNOT: [number, number, number][] = [
  [0, 0, RIB.S2],
  [0, 1, RIB.S2],
  [1, 0, RIB.S3],
  [-1, 0, RIB.S3],
  [1, 1, RIB.S3],
  [-1, 1, RIB.S3],
];

/**
 * The ribs of one face run (the elf seed's `rib`), into `out` (map px, `W` wide, swatch columns):
 * `ribs` are the absolute px columns of the bay edges, `drops` the arch per run column.
 */
function paintRibs(
  out: Uint8Array,
  W: number,
  x0p: number,
  y0: number,
  ribs: number[],
  drops: Uint8Array,
  top = 8,
): void {
  const wd = drops.length;
  const inRun = (x: number) => x >= 0 && x < wd;
  const put = (x: number, y: number, v: number) => {
    out[(y0 + y) * W + x0p + x] = v;
  };
  for (const b of ribs) {
    for (let y = top; y < 47; y++) {
      const flare = y >= 44 ? 2 : y >= 41 ? 1 : 0;
      const cols = [
        RIB.O,
        RIB.S5,
        ...Array<number>(1 + flare).fill(RIB.S4),
        ...Array<number>(1 + flare).fill(RIB.S3),
        RIB.S3,
        RIB.S2,
        RIB.O,
      ];
      cols.forEach((col, i) => {
        const x = b - 4 - flare + i - x0p;
        if (inRun(x) && y >= drops[x]! + 8) put(x, y, col);
      });
    }
    for (const ky of [10 + ((b * 7) % 9), 24 + ((b * 5) % 8)])
      for (const [dy, dx, col] of KNOT) {
        const x = b - 2 + dx - x0p;
        const y = ky + dy;
        if (inRun(x) && y >= drops[Math.min(Math.max(x, 0), wd - 1)]! + 10)
          put(x, y, col);
      }
    const h = (b * 2654435761) % 65536;
    const vtop = h % 3 ? top + 2 : 18 + (h % 12);
    let side = h & 4 ? 1 : -1;
    for (let y = 46; y >= vtop; y--) {
      const x = b - 1 + pyRound(1.2 * Math.sin((y + (h % 7)) / 3.1)) - x0p;
      if (!inRun(x) || y < drops[x]! + 9) continue;
      put(x, y, RIB.N1);
      if (y % 6 === h % 6 && y < 44) {
        side = -side;
        if (inRun(x + side)) put(x + side, y - 1, RIB.N3);
        if (inRun(x + 2 * side)) put(x + 2 * side, y - 1, RIB.N4);
        if (inRun(x + side)) put(x + side, y, RIB.N2);
      }
    }
  }
}

/** Rim swatch columns of the dwarf pilaster colours (`export.py` `dwarf()`): K2, K3, outline, Lw5, Lw4, K1. */
const PIL = { K2: 0, K3: 1, O: 4, L5: 6, L4: 7, K1: 8 };

/**
 * The pilasters of a map (the dwarf seed's `pilaster` on every face run, `bays` of the look's
 * `bay`): `body` the shaft, capital and base pixels as rim swatch columns, `dim` the shade each
 * throws on the wall to its right, drawn from the face strip one ramp step down.
 */
function pilastersOf(
  w: number,
  h: number,
  k: Int8Array,
  lookAt: (x: number, fy: number) => LookDef,
): {
  body: Uint8Array;
  dim: Uint8Array;
  cols: { px: number; fy: number }[];
} {
  const W = w * TS;
  const body = new Uint8Array(W * h * TS).fill(NO_RIM);
  const dim = new Uint8Array(W * h * TS);
  const cols: { px: number; fy: number }[] = [];
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w;) {
      if (k[y * w + x] !== 2) {
        x++;
        continue;
      }
      const x0 = x;
      while (x < w && k[y * w + x] === 2) x++;
      const n = x - x0;
      const fy = y + 1;
      const pil = lookAt(x0, fy).pilasters;
      if (!pil) continue;
      const x0p = x0 * TS;
      const y0 = (fy - 3) * TS;
      const at = (ax: number, ry: number) =>
        ax >= x0p && ax < x0p + n * TS ? (y0 + ry) * W + ax : -1;
      for (const c of bays(n, 0, pil.bay)) {
        const b = (x0 + c) * TS;
        cols.push({ px: b, fy });
        for (let ry = 8; ry < 47; ry++)
          for (let j = 0; j < 3; j++) {
            if (ry < 13 && j === 2) continue;
            const ax = b + (ry < 13 ? 6 : 4) + j;
            const p = at(ax, ry);
            if (p >= 0 && (j < 2 || (ax + ry) % 2)) dim[p] = 1;
          }
        for (let ry = 8; ry < 47; ry++) {
          let half = TS / 4;
          let col = -1;
          if (ry < 10) {
            half = 6;
            col = ry === 8 ? PIL.L5 : PIL.L4;
          } else if (ry < 15) {
            half = 5;
            col = ry < 13 ? PIL.L4 : PIL.K1;
          } else if (ry >= 42) {
            half = 4 + (ry >= 44 ? 2 : 1);
            col = ry === 42 || ry === 44 ? PIL.L4 : PIL.K2;
          }
          for (let i = -half; i < half; i++) {
            const kk = i + half;
            let v = col;
            if (i === -half || i === half - 1) v = PIL.O;
            else if (ry < 15 && kk === 1) v = PIL.L5;
            else if (ry < 13 && i === half - 2) v = PIL.K3;
            else if (col < 0) {
              v = kk < 5 ? PIL.L5 : kk === 5 ? PIL.L4 : PIL.K2;
              if (ry === 17 || ry === 39) v = PIL.K2;
            }
            const p = at(b + i, ry);
            if (p >= 0) {
              body[p] = v;
              dim[p] = 0;
            }
          }
        }
      }
    }
  return { body, dim, cols };
}

/** The arcade of a map: per face cell (floor row, column) its drops and shelf flag; the rib pixels. */
function arcadeOf(
  w: number,
  h: number,
  k: Int8Array,
  lookAt: (x: number, fy: number) => LookDef,
  builtins: RoomsPlan["builtins"],
): {
  cells: Map<number, { drops: Uint8Array; flat: boolean }>;
  rib: Uint8Array;
} {
  const W = w * TS;
  const rib = new Uint8Array(W * h * TS).fill(NO_RIM);
  const cells = new Map<number, { drops: Uint8Array; flat: boolean }>();
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w;) {
      if (k[y * w + x] !== 2) {
        x++;
        continue;
      }
      const x0 = x;
      while (x < w && k[y * w + x] === 2) x++;
      const n = x - x0;
      const fy = y + 1;
      const arc = lookAt(x0, fy).arcade;
      if (!arc) continue;
      const drops = new Uint8Array(n * TS);
      const flat = builtins.some(
        ([name, bx, foot]) =>
          foot === fy &&
          bx >= x0 &&
          bx < x0 + n &&
          arc.shelves.some((p) => name.startsWith(p)),
      );
      let b: number[];
      if (flat) {
        b = [];
        for (let c = 0; c < n; c += arc.bay) b.push(c);
        if (n - b[b.length - 1]! < 2 && b.length > 1) b.pop();
        b.push(n);
      } else {
        b = bays(n, fy * 37 + x0 * 11 + n, arc.bay);
        for (let i = 0; i + 1 < b.length; i++)
          for (let c = b[i]! * TS; c < b[i + 1]! * TS; c++)
            drops[c] = archDrop(c + 0.5, b[i]! * TS, b[i + 1]! * TS, arc.drop);
      }
      for (let c = 0; c < n; c++)
        cells.set(fy * w + x0 + c, {
          drops: drops.slice(c * TS, (c + 1) * TS),
          flat,
        });
      paintRibs(
        rib,
        W,
        x0 * TS,
        (fy - 3) * TS,
        b.map((c) => (x0 + c) * TS),
        drops,
      );
    }
  return { cells, rib };
}

/** Squared Euclid distance to the nearest set pixel of `mask` (Felzenszwalb), INF if none. */
export function edt(mask: Uint8Array, w: number, h: number): Float64Array {
  const d = new Float64Array(w * h);
  for (let i = 0; i < w * h; i++) d[i] = mask[i] ? 0 : INF;
  const n = Math.max(w, h);
  const f = new Float64Array(n);
  const out = new Float64Array(n);
  const v = new Int32Array(n);
  const z = new Float64Array(n + 1);
  const pass = (len: number) => {
    let k = 0;
    v[0] = 0;
    z[0] = -INF;
    z[1] = INF;
    for (let q = 1; q < len; q++) {
      let s =
        (f[q]! + q * q - (f[v[k]!]! + v[k]! * v[k]!)) / (2 * q - 2 * v[k]!);
      while (s <= z[k]!) {
        k--;
        s = (f[q]! + q * q - (f[v[k]!]! + v[k]! * v[k]!)) / (2 * q - 2 * v[k]!);
      }
      k++;
      v[k] = q;
      z[k] = s;
      z[k + 1] = INF;
    }
    k = 0;
    for (let q = 0; q < len; q++) {
      while (z[k + 1]! < q) k++;
      const dq = q - v[k]!;
      out[q] = dq * dq + f[v[k]!]!;
    }
  };
  for (let x = 0; x < w; x++) {
    for (let y = 0; y < h; y++) f[y] = d[y * w + x]!;
    pass(h);
    for (let y = 0; y < h; y++) d[y * w + x] = Math.min(out[y]!, INF);
  }
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) f[x] = d[y * w + x]!;
    pass(w);
    for (let x = 0; x < w; x++) d[y * w + x] = Math.min(out[x]!, INF);
  }
  return d;
}

/** The rim class (0 lip to 4 outline) of a squared distance, or -1 past the rim (void). */
function rimClassSq(d2: number): number {
  if (d2 <= 1) return 0;
  if (d2 <= 4) return 1;
  if (d2 <= (RIM - 1.5) ** 2) return 2;
  if (d2 <= (RIM - 0.6) ** 2) return 3;
  if (d2 <= (RIM + 0.4) ** 2) return 4;
  return -1;
}

/** A small integer hash of a cell (the floor mixing). */
export function cellHash(x: number, y: number): number {
  let h = Math.imul(x, 73856093) ^ Math.imul(y, 19349663);
  h = Math.imul(h ^ (h >>> 13), 0x5bd1e995);
  return (h ^ (h >>> 15)) >>> 0;
}

const inRect = (r: Rect4, x: number, y: number) =>
  r[0] <= x && x <= r[2] && r[1] <= y && y <= r[3];

const signatureCache = new WeakMap<RoomSetDef, Map<string, Uint8Array>>();

function signatures(set: RoomSetDef): Map<string, Uint8Array> {
  let sig = signatureCache.get(set);
  if (sig) return sig;
  sig = new Map();
  const shells = new Map<string, RoomsShell>();
  for (const [name, [look, cx, cy]] of Object.entries(set.named)) {
    let s = shells.get(look);
    if (!s) {
      const rows = set.samples[look]!;
      const g = gridFromRows(rows);
      let x0 = g.width,
        y0 = g.height,
        x1 = -1,
        y1 = -1;
      g.cells.forEach((c, i) => {
        if (c !== "F") return;
        const x = i % g.width;
        const y = Math.floor(i / g.width);
        x0 = Math.min(x0, x);
        y0 = Math.min(y0, y);
        x1 = Math.max(x1, x);
        y1 = Math.max(y1, y);
      });
      const plan: RoomsPlan = {
        set: "",
        rooms: [{ name: "sample", rect: [x0, y0, x1, y1], look }],
        passages: [],
        steps: [],
        strips: {},
        builtins: [],
      };
      s = composeRooms(g, plan, set, new Set(), false);
      shells.set(look, s);
    }
    sig.set(name, s.classes(cx, cy));
  }
  signatureCache.set(set, sig);
  return sig;
}

/** The rooms shell of a grid: the rule over the whole map, then a pick per cell. */
export function composeRooms(
  g: ShellGrid,
  plan: RoomsPlan,
  set: RoomSetDef,
  exits: ReadonlySet<number> = new Set(),
  named = true,
): RoomsShell {
  const { width: w, height: h } = g;
  const W = w * TS;
  const H = h * TS;
  const N = W * H;
  const asFloor = new Set((plan.floorExits ?? []).map(([x, y]) => y * w + x));
  const doors = new Set([...exits].filter((i) => !asFloor.has(i)));
  const looks = Object.keys(set.looks);
  const cellAt = (x: number, y: number) =>
    x < 0 || y < 0 || x >= w || y >= h ? "." : g.cells[y * w + x]!;
  const k = new Int8Array(w * h);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const kk = faceRow(g, x, y);
      const cut =
        kk >= 0 &&
        plan.passages.some((q) => q.blind && inRect(q.rect, x, y + 3 - kk));
      k[y * w + x] = cut ? -1 : kk;
    }
  const steps = new Set(plan.steps.map(([x, y]) => y * w + x));
  const info = (x: number, y: number) => {
    const room = plan.rooms.find((r) => inRect(r.rect, x, y));
    if (room)
      return {
        look: room.look,
        span: [room.rect[0], room.rect[2]] as const,
        room,
      };
    const p = plan.passages.find((q) => inRect(q.rect, x, y));
    return { look: p?.look ?? looks[0]!, span: null, room: undefined };
  };
  const inside = new Map(looks.map((l) => [l, new Uint8Array(N)]));
  const passpx = new Uint8Array(N);
  const rimable = new Uint8Array(N);
  const floorpx = new Uint8Array(N);
  const noshade = new Uint8Array(N);
  const drops = new Map<number, Uint8Array>();
  const arcade = looks.some((l) => set.looks[l]!.arcade)
    ? arcadeOf(w, h, k, (x, fy) => set.looks[info(x, fy).look]!, plan.builtins)
    : undefined;
  const pil = looks.some((l) => set.looks[l]!.pilasters)
    ? pilastersOf(w, h, k, (x, fy) => set.looks[info(x, fy).look]!)
    : undefined;
  const fill = (m: Uint8Array, x: number, y: number) => {
    for (let py = 0; py < TS; py++)
      m.fill(1, (y * TS + py) * W + x * TS, (y * TS + py) * W + x * TS + TS);
  };
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const c = cellAt(x, y);
      const i = y * w + x;
      if (c === "F") {
        const inf = info(x, y);
        fill(inside.get(inf.look)!, x, y);
        fill(floorpx, x, y);
        if (!inf.span) fill(passpx, x, y);
        if (doors.has(i) || steps.has(i)) fill(noshade, x, y);
      } else if (c === "W" && k[i]! >= 0) {
        const kk = k[i]!;
        const inf = info(x, y + 3 - kk);
        let dr: Uint8Array = new Uint8Array(TS);
        const arc = arcade?.cells.get((y + 3 - kk) * w + x);
        if (set.looks[inf.look]?.arcade && arc) {
          dr = arc.drops;
          if (dr.some((v) => v)) drops.set(i, dr);
        } else if (set.looks[inf.look]?.vault && inf.span) {
          // a passage cuts a face into segments: each is a vault of its own (V1b)
          let s0 = x;
          let s1 = x;
          while (
            s0 - 1 >= inf.span[0] &&
            cellAt(s0 - 1, y) === "W" &&
            k[y * w + s0 - 1]! >= 0
          )
            s0--;
          while (
            s1 + 1 <= inf.span[1] &&
            cellAt(s1 + 1, y) === "W" &&
            k[y * w + s1 + 1]! >= 0
          )
            s1++;
          const span = (s1 - s0 + 1) * TS;
          for (let cx = 0; cx < TS; cx++) {
            const off = (x - s0) * TS + cx + 0.5;
            dr[cx] = dropAt(Math.min(off, span - off));
          }
          if (dr.some((v) => v)) drops.set(i, dr);
        }
        const top = !(y - kk - 1 >= 0 && k[(y - kk - 1) * w + x]! >= 0);
        const left = cellAt(x - 1, y) === "F";
        const right = cellAt(x + 1, y) === "F";
        const ins = inside.get(inf.look)!;
        for (let py = 0; py < TS; py++)
          for (let px = 0; px < TS; px++) {
            const band =
              (top && py < RIM + dr[px]! - kk * TS) ||
              (left && px < RIM) ||
              (right && px >= TS - RIM);
            const p = (y * TS + py) * W + x * TS + px;
            if (band) rimable[p] = 1;
            else ins[p] = 1;
          }
      } else if (c === "W") fill(rimable, x, y);
      // a blank map cell beside a room takes the rim too, so the outline runs on up a side wall
      // the map leaves short beside a face (the wall top corner holes, 2026-12-17)
      else if (nearRoom(g, x, y)) fill(rimable, x, y);
    }
  // the rounded looks round their room corners; passages join them square
  for (const l of looks) {
    if (!set.looks[l]!.round) continue;
    const ins = inside.get(l)!;
    const rooms = new Uint8Array(N);
    const outside = new Uint8Array(N);
    for (let p = 0; p < N; p++) {
      rooms[p] = ins[p]! & (1 - passpx[p]!);
      outside[p] = 1 - rooms[p]!;
    }
    const r2 = R_ROUND * R_ROUND;
    const dOut = edt(outside, W, H);
    const eroded = new Uint8Array(N);
    for (let p = 0; p < N; p++) eroded[p] = dOut[p]! > r2 ? 1 : 0;
    const dEr = edt(eroded, W, H);
    for (let p = 0; p < N; p++) {
      const now = (dEr[p]! <= r2 ? 1 : 0) | (ins[p]! & passpx[p]!);
      if (ins[p] && !now) rimable[p] = 1;
      ins[p] = now;
    }
  }
  const dist = looks.map((l) => edt(inside.get(l)!, W, H));
  for (let p = 0; p < N; p++) {
    let any = 0;
    for (const l of looks) any |= inside.get(l)![p]!;
    floorpx[p] = floorpx[p]! & any;
  }
  const notFloor = new Uint8Array(N);
  for (let p = 0; p < N; p++) notFloor[p] = 1 - floorpx[p]!;
  const near = edt(notFloor, W, H);

  const classes = (x: number, y: number): Uint8Array => {
    const out = new Uint8Array(TS * TS).fill(NO_RIM);
    if (x < 0 || y < 0 || x >= w || y >= h) return out;
    for (let py = 0; py < TS; py++)
      for (let px = 0; px < TS; px++) {
        const p = (y * TS + py) * W + x * TS + px;
        if (!rimable[p]) continue;
        let best = INF;
        let li = 0;
        dist.forEach((d, j) => {
          if (d[p]! < best) {
            best = d[p]!;
            li = j;
          }
        });
        const c = rimClassSq(best);
        out[py * TS + px] = c < 0 ? ROOMS_VOID : set.looks[looks[li]!]!.rim + c;
      }
    return out;
  };
  /** The arcade's rib pixels of a cell, off the rim (the seed draws them where the rim is not). */
  const ribOf = (x: number, y: number): Uint8Array | undefined => {
    const src = arcade?.rib ?? pil?.body;
    if (!src) return undefined;
    const m = new Uint8Array(TS * TS).fill(NO_RIM);
    let any = false;
    for (let py = 0; py < TS; py++)
      for (let px = 0; px < TS; px++) {
        const p = (y * TS + py) * W + x * TS + px;
        if (!rimable[p] && src[p] !== NO_RIM) {
          m[py * TS + px] = src[p]!;
          any = true;
        }
      }
    return any ? m : undefined;
  };
  /** A pilaster's shade on a face cell, off the rim. */
  const dimOf = (x: number, y: number): Uint8Array | undefined => {
    if (!pil) return undefined;
    const m = new Uint8Array(TS * TS);
    let any = false;
    for (let py = 0; py < TS; py++)
      for (let px = 0; px < TS; px++) {
        const p = (y * TS + py) * W + x * TS + px;
        if (!rimable[p] && pil.dim[p]) {
          m[py * TS + px] = 1;
          any = true;
        }
      }
    return any ? m : undefined;
  };
  const shadeOf = (x: number, y: number): Uint8Array | undefined => {
    const m = new Uint8Array(TS * TS);
    let any = false;
    for (let py = 0; py < TS; py++)
      for (let px = 0; px < TS; px++) {
        const p = (y * TS + py) * W + x * TS + px;
        if (floorpx[p] && near[p]! <= 4 && !noshade[p]) {
          m[py * TS + px] = 1;
          any = true;
        }
      }
    return any ? m : undefined;
  };
  const floorArt = (x: number, y: number): RoomCellArt => {
    const i = y * w + x;
    if (doors.has(i)) return { base: "doorway", overlays: [] };
    if (steps.has(i)) return { base: "step", overlays: [] };
    const inf = info(x, y);
    if (inf.room?.floor) {
      const [sx, sy] = floorSource(x, y);
      return {
        base: "",
        cover: { key: coveringKey(inf.room.floor), sx, sy },
        overlays: [],
      };
    }
    const look = set.looks[inf.look]!;
    const n = set.blocks.length;
    if (look.floorMix === "cover") {
      const [sx, sy] = floorSource(x, y);
      return {
        base: "",
        cover: { key: pieceKey(set.prefix, look.floor), sx, sy },
        overlays: [],
      };
    }
    if (look.floorMix === "knight") {
      const blocks = look.blocks ?? set.blocks;
      const b =
        blocks[(Math.floor(x / 3) + 2 * Math.floor(y / 3)) % blocks.length];
      return {
        base: `${look.floor}-${b}-${(y % 3) * 3 + (x % 3)}`,
        overlays: [],
      };
    }
    if (look.floorMix === "stagger") {
      const by = Math.floor(y / 3);
      const hh =
        (Math.imul(Math.floor(x / 3), 73856093) ^ Math.imul(by, 19349663)) &
        0xffff;
      const sx = x + by * (look.floorStagger ?? 0) + (hh % 3);
      return {
        base: `${look.floor}-${set.blocks[hh % n]}-${(y % 3) * 3 + (sx % 3)}`,
        overlays: [],
      };
    }
    if (look.floorMix === "distinct") {
      const by = Math.floor(y / 3);
      const sx = x + (by % 3) * (look.floorBond ?? 0);
      return {
        base: `${look.floor}-${set.blocks[distinctPick(set, Math.floor(sx / 3), by)]}-${(y % 3) * 3 + (sx % 3)}`,
        overlays: [],
      };
    }
    if (look.floorMix === "weighted") {
      // the elf key frame's block per 3 by 3 group (`keyframe_healer.shell`), no flip
      const bx = Math.floor(x / 3);
      const by = Math.floor(y / 3);
      const hh =
        (Math.imul(bx, 73856093) ^
          Math.imul(by, 19349663) ^
          Math.imul(bx * by, 83492791)) &
        0xffff;
      const ws = look.weights ?? set.blocks;
      return {
        base: `${look.floor}-${ws[hh % ws.length]}-${(y % 3) * 3 + (x % 3)}`,
        overlays: [],
      };
    }
    if (look.floorMix === "cell") {
      // the quarry grout repeats every tile, so any ninth of any block joins any other
      const hh = cellHash(x, y);
      return {
        base: `${look.floor}-${set.blocks[hh % n]}-${(hh >>> 8) % 9}`,
        overlays: [],
      };
    }
    // planks: a block per 3 by 3 group, flipped across on a hash bit (the edge columns
    // of every block are equal, so a flipped block still joins)
    const hh = cellHash(Math.floor(x / 3), Math.floor(y / 3));
    const flip = ((hh >>> 8) & 1) === 1;
    const col = x % 3;
    return {
      base: `${look.floor}-${set.blocks[hh % n]}-${(y % 3) * 3 + (flip ? 2 - col : col)}`,
      flipX: flip || undefined,
      overlays: [],
    };
  };
  const sig = () => (named ? signatures(set) : new Map<string, Uint8Array>());
  const matchNamed = (cls: Uint8Array) => {
    for (const [name, s] of sig())
      if (s.every((v, j) => v === cls[j])) return name;
    return undefined;
  };
  const cache = new Map<number, RoomCellArt | null>();
  const pickCell = (x: number, y: number): RoomCellArt | null => {
    const c = cellAt(x, y);
    // a blank map cell beside a room is margin, drawn by the rule like a wall (else a black notch)
    if (c === "." && !nearRoom(g, x, y)) return null;
    const i = y * w + x;
    const cls = classes(x, y);
    const hasRim = cls.some((v) => v !== NO_RIM);
    let art: RoomCellArt;
    if (c === "F") {
      art = floorArt(x, y);
      if (!doors.has(i) && !steps.has(i)) {
        const s = shadeOf(x, y);
        if (s) art.shade = s;
      }
    } else if (k[i]! >= 0) {
      const kk = k[i]!;
      const fy = y + 3 - kk;
      const inf = info(x, fy);
      const look = set.looks[inf.look]!;
      const kind =
        plan.strips[inf.look]?.[String(x)] ?? (x % 2 ? "plain-0" : "plain-1");
      const paper = inf.room?.wallpaper;
      art = {
        base: "",
        face: {
          strip: paper ? coveringKey(paper) : `${look.face}-${kind}`,
          cover: !!paper,
          row: kk,
          drops: drops.get(i),
        },
        overlays: [],
      };
      if (look.arcade) {
        art.face!.shift = look.arcade.shift;
        if (arcade?.cells.get(fy * w + x)?.flat) art.face!.noTrim = true;
        const rib = ribOf(x, y);
        if (rib) art.rib = rib;
      }
      if (look.pilasters) {
        const rib = ribOf(x, y);
        if (rib) art.rib = rib;
        const dim = dimOf(x, y);
        if (dim) art.dim = dim;
      }
    } else {
      if (cls.every((v) => v === ROOMS_VOID))
        return { base: "void", overlays: [] };
      const name = matchNamed(cls);
      return name
        ? { base: name, overlays: [] }
        : { base: "void", rule: cls, overlays: [] };
    }
    if (hasRim) {
      const name = matchNamed(cls);
      if (name) art.overlays.push(name);
      else art.rule = cls;
    }
    return art;
  };
  return {
    grid: g,
    pilasters: pil?.cols ?? [],
    classes,
    pick(x, y) {
      const i = y * w + x;
      if (!cache.has(i)) cache.set(i, pickCell(x, y));
      return cache.get(i)!;
    },
  };
}

/**
 * The rows a vaulted face cell shows: per column, runs of (dst row, strip row, length) in the 48 px
 * strip. `shift` rows move down by the drop; `noTrim` shows rows 14 to 18 in the trim rows 8 to 12
 * (the elf arcade's shelf runs, the seed's `no_trim`).
 */
export function vaultRuns(
  row: number,
  drop: number,
  shift = SHIFT,
  noTrim = false,
): [number, number, number][] {
  const runs: [number, number, number][] = [];
  let cur: [number, number, number] | null = null;
  for (let r = 0; r < TS; r++) {
    const R = row * TS + r;
    let src = R < drop ? -1 : R < drop + shift ? R - drop : R;
    if (noTrim && src >= 8 && src <= 12) src += 6;
    if (src < 0) {
      cur = null;
      continue;
    }
    if (cur && cur[1] + cur[2] === src && src >> 4 === cur[1] >> 4) cur[2]++;
    else {
      cur = [r, src, 1];
      runs.push(cur);
    }
  }
  return runs;
}

/** The room plan and set of a map drawn by this picker, or undefined (`interior-rooms.json`). */
export function roomsOf(
  mapId: string,
): { plan: RoomsPlan; set: RoomSetDef } | undefined {
  const maps = roomData.maps as unknown as Record<string, RoomsPlan>;
  const plan = maps[mapId];
  if (!plan) return undefined;
  const sets = roomData.sets as unknown as Record<string, RoomSetDef>;
  return { plan, set: sets[plan.set]! };
}

/** Rows of art above a map's top edge (`RoomsPlan.over`), 0 for most maps. */
export const rowsOver = (mapId: string): number =>
  roomsOf(mapId)?.plan.over ?? 0;

/** A window built-in of a plan: its picture name, tile x, foot row and lift in px (note 136 W3). */
export interface WindowBuiltin {
  name: string;
  x: number;
  foot: number;
  lift: number;
  flip: boolean;
  /** Rows its day patch lies lower than the wall foot. */
  down?: number;
}

/** The plan's window built-ins: names holding `window`, not the window seats or benches. */
export function windowBuiltins(plan: RoomsPlan): WindowBuiltin[] {
  return plan.builtins
    .filter(
      ([name]) =>
        name.includes("window") &&
        !name.includes("seat") &&
        !name.includes("bench"),
    )
    .map(([name, x, foot, lift, flip, down]) => ({
      name,
      x,
      foot,
      lift: lift ?? 0,
      flip: flip === 1,
      ...(down && { down }),
    }));
}

/**
 * Where a window's day patch lies, in px: the window's width, two tiles deep, from the wall foot
 * row's lower edge, or `down` rows under it (as the farm house's window pieces, `farm-draw.ts`).
 */
export function windowPatchRect(
  w: WindowBuiltin,
  picWidth: number,
  ts: number,
): { x: number; y: number; width: number; height: number } {
  const y = (w.foot + 1 + (w.down ?? 0)) * ts;
  return { x: w.x * ts, y, width: picWidth, height: 2 * ts };
}

/** A lamp built-in of a plan: its picture, tile x, foot row, lift in px, flip, and its light radius in tiles. */
export interface LampBuiltin extends WindowBuiltin {
  radius: number;
  /** The tile the light pool is centred on (from the set's `pools`, else where the picture hangs). */
  light: { x: number; y: number };
}

/** Radius of a lamp whose furniture piece has no `light` (the placed oil lamp's). */
const DEFAULT_LAMP_RADIUS = 3;

/**
 * The plan's lamp built-ins: those whose picture is in the set's `lamps` data (picture name to
 * furniture id, so the radius is the matching placed lamp's) or in its `pools`. A new set joins by data only.
 */
export function lampBuiltins(
  plan: RoomsPlan,
  set: RoomSetDef,
  radiusOf: (furnitureId: string) => number | undefined,
): LampBuiltin[] {
  const lamps = set.lamps ?? {};
  const pools = set.pools ?? {};
  return plan.builtins
    .filter(([name]) => name in lamps || name in pools)
    .map(([name, x, foot, lift = 0, flip]) => {
      const pool = pools[name];
      return {
        name,
        x,
        foot,
        lift,
        flip: flip === 1,
        radius:
          pool?.radius ?? radiusOf(lamps[name] ?? "") ?? DEFAULT_LAMP_RADIUS,
        light: {
          x: x + (pool?.dx ?? 0),
          y: foot - lift / 16 + (pool?.dy ?? 0),
        },
      };
    });
}
