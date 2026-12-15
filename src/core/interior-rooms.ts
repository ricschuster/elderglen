import roomData from "../content/interior-rooms.json";
import { floorSource, coveringKey } from "./coverings";
import {
  faceRow,
  gridFromRows,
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
 * (a disk opening of the rooms, `R_ROUND`). Free of Phaser and the DOM; the painter is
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
  /** The face strip family (`tface` gives `tface-<kind>`). */
  face: string;
  /** The floor block family (`plank` gives `plank-a` to `-d`). */
  floor: string;
  /** `block`: a 3 by 3 block per hash, flipped across; `cell`: each cell its own ninth. */
  floorMix: "block" | "cell";
  /** The first rim swatch column of this look's rim (five classes). */
  rim: number;
  /** A barrel vault on the faces of a room (the cap and ribs drop toward its ends). */
  vault?: boolean;
  /** Rounded room corners (a disk opening of the room pixels). */
  round?: boolean;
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
  /** Built-in lamp pictures of the set, each to the furniture id whose `light` radius it casts (note 136 V5). */
  lamps?: Record<string, string>;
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
  rooms: RoomDef[];
  /** Floor cells in no room: the look they carry on. */
  passages: { rect: Rect4; look: string }[];
  /** Cells drawn as the `step` piece (a timber passage meeting a burrow room). */
  steps: [number, number][];
  /** Face strip kind per map column, per look; others alternate `plain-0` and `plain-1`. */
  strips: Record<string, Record<string, string>>;
  /**
   * Built-in pieces: picture, tile x, foot row, optionally px to lift it (wall pieces), and
   * optionally 1 to draw it mirrored left to right within its own footprint (east-facing seats).
   */
  builtins: [string, number, number, number?, number?][];
}

/** A face cell: a 16 by 48 strip, the row of it, and the vault drop per column. */
export interface FaceArt {
  /** A set strip (`bface-plain-0`) or a covering texture key (`int-wallpaper-sprig`). */
  strip: string;
  cover: boolean;
  row: number;
  drops?: Uint8Array;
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
  overlays: string[];
  /** Floor pixels in the contact shade, 1 per pixel. */
  shade?: Uint8Array;
}

export interface RoomsShell {
  grid: ShellGrid;
  /** The rim swatch column per pixel of a cell (NO_RIM off the rim). */
  classes(x: number, y: number): Uint8Array;
  pick(x: number, y: number): RoomCellArt | null;
}

export const dropAt = (e: number): number =>
  Math.round(DROP * Math.max(0, 1 - e / RUN) ** 2);

const INF = 1e20;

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
  doors: ReadonlySet<number> = new Set(),
  named = true,
): RoomsShell {
  const { width: w, height: h } = g;
  const W = w * TS;
  const H = h * TS;
  const N = W * H;
  const looks = Object.keys(set.looks);
  const cellAt = (x: number, y: number) =>
    x < 0 || y < 0 || x >= w || y >= h ? "." : g.cells[y * w + x]!;
  const k = new Int8Array(w * h);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) k[y * w + x] = faceRow(g, x, y);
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
        const dr = new Uint8Array(TS);
        if (set.looks[inf.look]?.vault && inf.span) {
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
    if (c === ".") return null;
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
    classes,
    pick(x, y) {
      const i = y * w + x;
      if (!cache.has(i)) cache.set(i, pickCell(x, y));
      return cache.get(i)!;
    },
  };
}

/** The rows a vaulted face cell shows: per column, runs of (dst row, strip row, length) in the 48 px strip. */
export function vaultRuns(
  row: number,
  drop: number,
): [number, number, number][] {
  const runs: [number, number, number][] = [];
  let cur: [number, number, number] | null = null;
  for (let r = 0; r < TS; r++) {
    const R = row * TS + r;
    const src = R < drop ? -1 : R < drop + SHIFT ? R - drop : R;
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

/** A window built-in of a plan: its picture name, tile x, foot row and lift in px (note 136 W3). */
export interface WindowBuiltin {
  name: string;
  x: number;
  foot: number;
  lift: number;
  flip: boolean;
}

/** The plan's window built-ins: names holding `window`, not the window seats. */
export function windowBuiltins(plan: RoomsPlan): WindowBuiltin[] {
  return plan.builtins
    .filter(([name]) => name.includes("window") && !name.includes("seat"))
    .map(([name, x, foot, lift, flip]) => ({
      name,
      x,
      foot,
      lift: lift ?? 0,
      flip: flip === 1,
    }));
}

/**
 * Where a window's day patch lies, in px: the window's width, two tiles deep, from the wall foot
 * row's lower edge (as the farm house's window pieces, `farm-draw.ts`).
 */
export function windowPatchRect(
  w: WindowBuiltin,
  picWidth: number,
  ts: number,
): { x: number; y: number; width: number; height: number } {
  return { x: w.x * ts, y: (w.foot + 1) * ts, width: picWidth, height: 2 * ts };
}

/** A lamp built-in of a plan: its picture, tile x, foot row, lift in px, flip, and its light radius in tiles. */
export interface LampBuiltin extends WindowBuiltin {
  radius: number;
}

/** Radius of a lamp whose furniture piece has no `light` (the placed oil lamp's). */
const DEFAULT_LAMP_RADIUS = 3;

/**
 * The plan's lamp built-ins: those whose picture is in the set's `lamps` data (picture name to
 * furniture id, so the radius is the matching placed lamp's). A new set joins by data only.
 */
export function lampBuiltins(
  plan: RoomsPlan,
  set: RoomSetDef,
  radiusOf: (furnitureId: string) => number | undefined,
): LampBuiltin[] {
  const lamps = set.lamps ?? {};
  return plan.builtins
    .filter(([name]) => name in lamps)
    .map(([name, x, foot, lift, flip]) => ({
      name,
      x,
      foot,
      lift: lift ?? 0,
      flip: flip === 1,
      radius: radiusOf(lamps[name]!) ?? DEFAULT_LAMP_RADIUS,
    }));
}
