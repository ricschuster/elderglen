/**
 * How a wild cliff bends (note 147 E5). `wildCliffMass` says which cells are rock; this file turns
 * them into cut up pictures: the foot, the rim and the back edge are curves worked out for every
 * pixel column, and the pieces of `core/wildcliff.ts` are laid along them in strips. A step of up
 * to `STEP_ROWS` rows between two columns is a slanted shoulder; a larger one is a corner. The cells
 * stay the rule for walking: a curve leaves them by a few pixels only (`CLIFF_SPILL`), and where it
 * stays short of the foot row, stones fill the pocket. Look only and pure: no Phaser, no DOM.
 */
import {
  WILD_CLIFF_BLEND,
  WILD_CLIFF_DRESSED,
  WILD_CLIFF_HEIGHTS,
  WILD_CLIFF_PLAIN,
  wildCliffHeight,
  type CellTest,
  type WildCliffHeight,
  type WildCliffRock,
} from "./wildcliff";

/** One picture part or fill of a cliff, in draw order. `x`, `y` is the cell it belongs to. */
export type CliffDraw =
  | {
      kind: "cut";
      piece: string;
      rock: WildCliffRock;
      x: number;
      y: number;
      /** The part of the piece, from its own upper left corner. */
      sx: number;
      sy: number;
      w: number;
      h: number;
      /** Where it goes, in map pixels. */
      dx: number;
      dy: number;
      /** Drawn mirrored, each strip in its place. */
      flip?: boolean;
      /** Part of a face: it may stand over the open ground behind a thin mass. */
      face?: boolean;
    }
  | {
      /** Bare rock top (its pattern repeats every 64 px from the map's corner). */
      kind: "top";
      rock: WildCliffRock;
      x: number;
      y: number;
      dx: number;
      dy: number;
      w: number;
      h: number;
    }
  | {
      /** A soft tone over the rock (`lit`, `dim`, `dark`) or on the ground at its foot. */
      kind: "shade";
      tone: "lit" | "dim" | "dark" | "foot";
      x: number;
      y: number;
      dx: number;
      dy: number;
      w: number;
      h: number;
      face?: boolean;
    };

type CliffCut = Extract<CliffDraw, { kind: "cut" }>;

/** Faces that reach `px` pixels over the open ground behind the mass. */
export interface CliffOver {
  x: number;
  w: number;
  /** The mass's top row in these columns. */
  top: number;
  px: number;
}

export interface CliffPlan {
  draws: CliffDraw[];
  /** The parts that must hide a figure standing north of the mass. */
  over: CliffOver[];
}

/** The rows a foot or a back edge may step and still bend. */
export const STEP_ROWS = 3;
/** The most pixels of rock over an open cell at a foot, and of its lip at a back edge. */
export const CLIFF_SPILL = { foot: 6, back: 8 } as const;

const TS = 16;
/** The most a rim climbs from one pixel column to the next. */
const STEEP = 2;
/** How far the upper half of an outer end stands back from the lower one. */
const SHOULDER = 3;
/** The lip over the row above. */
const LIP = 4;
const SALT = 5200;
const LEDGE_MIN = 44;

interface Seg {
  x: number;
  y0: number;
  y1: number;
  h: WildCliffHeight;
  rock: WildCliffRock;
  /** It has a foot, and a back edge: neither runs off the map. */
  foot: boolean;
  open: boolean;
  calm: boolean;
  /** Bent neighbours at the foot and at the back, west and east. */
  footW?: Seg;
  footE?: Seg;
  backW?: Seg;
  backE?: Seg;
  /** The curves, one number for each of its 16 pixel columns. */
  bottom: number[];
  rim: number[];
  back: number[];
}

const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));
const lattice = (n: number, line: number, salt: number): number => {
  let h =
    (Math.imul(n, 374761393) +
      Math.imul(line, 668265263) +
      Math.imul(salt, 1274126177)) |
    0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h = Math.imul(h ^ (h >>> 16), 1597334677);
  return ((h ^ (h >>> 15)) >>> 0) / 0x100000000;
};
/** Smooth noise from 0 to 1 along a line, a new value every `cell` pixels. */
const wave = (at: number, line: number, cell: number, salt: number): number => {
  const n = Math.floor(at / cell);
  const t = at / cell - n;
  const a = lattice(n, line, SALT + salt);
  return a + (lattice(n + 1, line, SALT + salt) - a) * t * t * (3 - 2 * t);
};
/** How far a round corner of radius `r` lies in from its edge, `d` pixels along. */
const round = (d: number, r: number) =>
  d >= r ? 0 : r - Math.sqrt(r * r - (r - d) * (r - d));

/**
 * Lay the steps of a chain on its pixels: `level` is each segment's true edge, `out` the direction
 * the rock reaches further (1: the foot, down; -1: the back, up). The bend lies almost wholly on
 * the side that reaches further, so little rock stands over open ground. Returns the edge of every
 * pixel column, and calls `step` with each bend's ends.
 */
function bend(
  chain: readonly Seg[],
  level: readonly number[],
  out: 1 | -1,
  rand: (x: number, y: number, salt: number) => number,
  mix?: { from: readonly number[]; to: number[] },
  step?: (i: number, from: number, to: number) => void,
): number[] {
  const n = chain.length * TS;
  const edge = new Array<number>(n);
  for (let i = 0; i < n; i++) edge[i] = level[i >> 4]!;
  const steps: { i: number; d: number; far: 1 | -1 }[] = [];
  for (let c = 1; c < chain.length; c++) {
    const d = level[c]! - level[c - 1]!;
    if (d !== 0) steps.push({ i: c * TS, d, far: d * out > 0 ? 1 : -1 });
  }
  if (mix) for (let i = 0; i < n; i++) mix.to[i] = mix.from[i >> 4]!;
  steps.forEach((s, k) => {
    const seg = chain[s.i >> 4]!;
    const rows = Math.abs(s.d) / TS;
    const next = steps[k + s.far];
    const last = steps[k - s.far];
    const room = next
      ? Math.abs(next.i - s.i) * (next.far === s.far ? 0.9 : 0.55)
      : (s.far > 0 ? n - s.i : s.i) - 5;
    const free = last ? Math.abs(last.i - s.i) * 0.45 : TS;
    const long = Math.min(
      room,
      (9 + 13 * rows) * (0.85 + 0.45 * rand(seg.x, seg.y1, 161)),
    );
    const short = Math.min(free, 5 + long * 0.12);
    const [from, to] =
      s.far > 0 ? [s.i - short, s.i + long] : [s.i - long, s.i + short];
    const [a, b] = [level[(s.i >> 4) - 1]!, level[s.i >> 4]!];
    const lo = Math.max(0, Math.ceil(from));
    const hi = Math.min(n - 1, Math.floor(to));
    for (let i = lo; i <= hi; i++) {
      const t = clamp((i + 0.5 - from) / (to - from), 0, 1);
      const e = t * t * (3 - 2 * t);
      // Two bends may meet on a narrow part: each adds its own share.
      edge[i]! += a + (b - a) * e - (i < s.i ? a : b);
      if (mix) {
        const [p, q] = [mix.from[(s.i >> 4) - 1]!, mix.from[s.i >> 4]!];
        mix.to[i]! += p + (q - p) * e - (i < s.i ? p : q);
      }
    }
    step?.(s.i, from, to);
  });
  return edge;
}

/** Columns by weight; `crack` is rare. */
const COLUMN_WEIGHTS: readonly (readonly [string, number])[] = [
  ...WILD_CLIFF_PLAIN.map((f) => [f, 8] as const),
  ...WILD_CLIFF_DRESSED.map((f) => [f, f === "crack" ? 1 : 3] as const),
];
const MARKS = 0.08;

function pickColumn(r: number, last: string | undefined): string {
  const pool = COLUMN_WEIGHTS.filter(([f]) => f !== last);
  let at = r * pool.reduce((sum, [, w]) => sum + w, 0);
  for (const [f, w] of pool) if ((at -= w) < 0) return f;
  return pool[0]![0];
}

/**
 * Place the pieces over a mass. `rockAt` is asked at a column's foot, `rand` is a stable 0 to 1 by
 * cell and salt. A column with a `built` cell (a picture stands in it) or with a `stream` over its back
 * edge keeps its straight lines. Past the map's edge the mass is taken to run on: no side and no foot there.
 * With `endsAtEdge` it ends at the west and east edges, for a map whose view goes past them.
 */
export function wildCliffs(
  width: number,
  height: number,
  mass: CellTest,
  rockAt: (x: number, y: number) => WildCliffRock,
  rand: (x: number, y: number, salt: number) => number,
  built: CellTest = () => false,
  stream: CellTest = () => false,
  endsAtEdge = false,
): CliffPlan {
  const rocky = new Uint8Array(width * height);
  for (let y = 0; y < height; y++)
    for (let x = 0; x < width; x++) if (mass(x, y)) rocky[y * width + x] = 1;
  const solid: CellTest = (x, y) =>
    !(endsAtEdge && (x < 0 || x >= width)) &&
    rocky[clamp(y, 0, height - 1) * width + clamp(x, 0, width - 1)] === 1;

  // Every column of rock, from its back to its foot.
  const segs: Seg[] = [];
  const at = new Array<Seg | undefined>(width * height);
  const segAt = (x: number, y: number): Seg | undefined =>
    x < 0 || y < 0 || x >= width || y >= height ? undefined : at[y * width + x];
  const columns: Seg[][] = [];
  for (let x = 0; x < width; x++) {
    const column: Seg[] = [];
    for (let y = 0; y < height; y++) {
      if (!solid(x, y)) continue;
      const y0 = y;
      while (y + 1 < height && solid(x, y + 1)) y++;
      const seg: Seg = {
        x,
        y0,
        y1: y,
        h: wildCliffHeight(y - y0 + 1),
        rock: rockAt(x, y),
        foot: y < height - 1,
        open: y0 > 0,
        calm: stream(x, y0),
        bottom: [],
        rim: [],
        back: [],
      };
      for (let q = y0; q <= y; q++) {
        at[q * width + x] = seg;
        if (built(x, q)) seg.calm = true;
      }
      column.push(seg);
      segs.push(seg);
    }
    columns.push(column);
  }

  // Which columns bend into each other.
  const nearest = (
    s: Seg,
    others: readonly Seg[],
    edge: "y0" | "y1",
    has: "open" | "foot",
  ): Seg | undefined => {
    let best: Seg | undefined;
    for (const o of others) {
      if (!o[has] || o.y0 > s.y1 || o.y1 < s.y0) continue;
      const d = Math.abs(o[edge] - s[edge]);
      if (d > STEP_ROWS || (d > 0 && (o.calm || s.calm))) continue;
      if (!best || d < Math.abs(best[edge] - s[edge])) best = o;
    }
    return best;
  };
  for (let x = 1; x < width; x++)
    for (const s of columns[x]!) {
      const west = columns[x - 1]!;
      const f = s.foot ? nearest(s, west, "y1", "foot") : undefined;
      if (f && nearest(f, columns[x]!, "y1", "foot") === s) {
        s.footW = f;
        f.footE = s;
      }
      const b = s.open ? nearest(s, west, "y0", "open") : undefined;
      if (b && nearest(b, columns[x]!, "y0", "open") === s) {
        s.backW = b;
        b.backE = s;
      }
    }
  const chainFrom = (s: Seg, next: "footE" | "backE"): Seg[] => {
    const out = [s];
    for (let n = s[next]; n; n = n[next]) out.push(n);
    return out;
  };

  /** 0 where a chain must keep to its cells, rising to 1 over the next 16 pixels. */
  const freedom = (chain: readonly Seg[], ends: boolean): number[] => {
    const n = chain.length * TS;
    const out = new Array<number>(n);
    const first = endsAtEdge || chain[0]!.x > 0;
    const end = endsAtEdge || chain[chain.length - 1]!.x < width - 1;
    let run = ends && first ? 0 : 99;
    for (let i = 0; i < n; i++)
      out[i] = run = chain[i >> 4]!.calm ? 0 : run + 1;
    run = ends && end ? 0 : 99;
    for (let i = n - 1; i >= 0; i--) {
      run = chain[i >> 4]!.calm ? 0 : run + 1;
      out[i] = clamp((Math.min(run, out[i]!) - 8) / TS, 0, 1);
    }
    return out;
  };

  // The back edges.
  for (const s of segs) {
    if (!s.open) {
      s.back = new Array<number>(TS).fill(0);
      continue;
    }
    if (s.backW) continue;
    const chain = chainFrom(s, "backE");
    // A mass one row deep has the low face standing a row out over the ground behind it.
    const level = chain.map((c) => (c.y0 === c.y1 ? c.y0 - 1 : c.y0) * TS);
    const edge = bend(chain, level, -1, rand);
    const free = freedom(chain, true);
    edge.forEach((v, i) => {
      const x = s.x * TS + i;
      const inward = free[i]! * (3 * wave(x, 0, 44, 1) + 2 * wave(x, 0, 13, 2));
      chain[i >> 4]!.back.push(Math.round(v + inward));
    });
  }

  // The feet and the rims, chain by chain.
  const chains: Seg[][] = [];
  const pockets: { seg: Seg; px: number; size: number }[] = [];
  for (const s of segs) {
    if (!s.foot) {
      s.bottom = new Array<number>(TS).fill((s.y1 + 1) * TS);
      s.rim = s.bottom;
      continue;
    }
    if (s.footW) continue;
    const chain = chainFrom(s, "footE");
    chains.push(chain);
    // One stretch of columns with the same foot row takes the height of its thinnest one.
    for (let i = 0; i < chain.length;) {
      let j = i;
      let deep = Infinity;
      for (; j < chain.length && chain[j]!.y1 === chain[i]!.y1; j++)
        deep = Math.min(deep, chain[j]!.y1 - chain[j]!.y0 + 1);
      for (; i < j; i++) chain[i]!.h = wildCliffHeight(deep);
    }
    const n = chain.length * TS;
    const x0 = s.x * TS;
    const tall: number[] = [];
    const edge = bend(
      chain,
      chain.map((c) => (c.y1 + 1) * TS),
      1,
      rand,
      { from: chain.map((c) => WILD_CLIFF_HEIGHTS[c.h].rows * TS), to: tall },
      (i, from, to) => {
        const far = to - i > i - from ? 1 : -1;
        const px = i + far * (far > 0 ? to - i : i - from) * 0.42;
        const seg = chain[clamp(px >> 4, 0, chain.length - 1)]!;
        pockets.push({
          seg,
          px: x0 + Math.round(px),
          size: Math.abs(to - from),
        });
      },
    );
    const free = freedom(chain, false);
    const [west, east] = [chain[0]!, chain[chain.length - 1]!];
    const endW = !solid(west.x - 1, west.y1);
    const endE = !solid(east.x + 1, east.y1);
    for (let i = 0; i < n; i++) {
      const c = chain[i >> 4]!;
      const x = x0 + i;
      const d = Math.min(endW ? i : 99, endE ? n - 1 - i : 99);
      const up =
        free[i]! * (4 * wave(x, 9, 52, 3) + 2.4 * wave(x, 9, 15, 4)) +
        round(d, 10 + tall[i]! * 0.15) * 0.9;
      const top = edge[i]! - tall[i]! - LIP;
      const back = c.back[i & 15]! - LIP;
      // The rim wanders only where rock lies behind it.
      const slack = c.open ? clamp((top - back) / TS, 0, 1) : 1;
      const down =
        free[i]! * slack * (5 * wave(x, 5, 58, 5) + 3 * wave(x, 5, 17, 6));
      const bottom = Math.round(edge[i]! - up);
      c.bottom.push(bottom);
      c.rim.push(
        Math.round(
          Math.min(
            bottom - 14,
            Math.max(
              top + down + round(d, 18) * (tall[i]! > 40 ? 0.6 : 0.4),
              c.open ? back : -LIP,
            ),
          ),
        ),
      );
    }
    // Where a low bench leans on a tall wall the wall's rim comes down to it over a steep slope.
    let low = -Infinity;
    for (let i = 0; i < n; i++) {
      const { rim } = chain[i >> 4]!;
      low = rim[i & 15] = Math.max(rim[i & 15]!, low - STEEP);
    }
    low = -Infinity;
    for (let i = n - 1; i >= 0; i--) {
      const { rim } = chain[i >> 4]!;
      low = rim[i & 15] = Math.max(rim[i & 15]!, low - STEEP);
    }
  }

  const draws: CliffDraw[] = [];
  const cut = (
    seg: { rock: WildCliffRock },
    piece: string,
    x: number,
    y: number,
    box: readonly [number, number, number, number],
    dx: number,
    dy: number,
    more: Partial<CliffCut> = {},
  ): void => {
    const [sx, sy, w, h] = box;
    if (w <= 0 || h <= 0) return;
    draws.push({
      kind: "cut",
      piece,
      rock: seg.rock,
      x,
      y,
      sx,
      sy,
      w,
      h,
      dx,
      dy,
      ...more,
    });
  };
  const abc = (x: number, y: number) =>
    "abc"[Math.floor(rand(x, y, 151) * 3)] ?? "a";
  /** Call `each` for every stretch of 0 to `n` over which `same` gives one answer. */
  const stretches = (
    n: number,
    same: (i: number) => number,
    each: (from: number, to: number) => void,
  ): void => {
    let from = 0;
    let key = same(0);
    for (let i = 1; i <= n; i++) {
      const k = i < n ? same(i) : NaN;
      if (k === key) continue;
      each(from, i);
      from = i;
      key = k;
    }
  };

  // Rock goes from brown to grey over a piece of two columns, inside one chain.
  const blends = new Map<Seg, boolean>();
  const inner = (chain: readonly Seg[], i: number): boolean =>
    (i > 0 || (chain[i]!.x === 0 && !endsAtEdge)) &&
    (i < chain.length - 1 || (chain[i]!.x === width - 1 && !endsAtEdge));
  for (const chain of chains)
    for (let i = 1; i < chain.length; i++) {
      const [west, east] = [chain[i - 1]!.rock, chain[i]!.rock];
      if (west === east) continue;
      const k = [0, -1, 1, -2, 2, -3, 3]
        .map((d) => i + d)
        .find(
          (q) =>
            q > 0 && q < chain.length && inner(chain, q - 1) && inner(chain, q),
        );
      if (k === undefined) continue;
      for (let q = k; q < i; q++) chain[q]!.rock = east;
      for (let q = i; q < k; q++) chain[q]!.rock = west;
      blends.set(chain[k - 1]!, west === "grey");
      i = Math.max(i, k);
    }

  const covered: CellTest = (x, y) => {
    const c = segAt(x, y);
    return c !== undefined && c.foot && c.y1 - y < WILD_CLIFF_HEIGHTS[c.h].rows;
  };

  // The bare tops of the grey rock; brown keeps the ground's own grass.
  for (const s of segs) {
    if (s.rock !== "grey") continue;
    const from = (i: number) => (s.open ? Math.max(0, s.back[i]!) + 4 : 0);
    const to = (i: number) => (s.foot ? s.rim[i]! + 8 : s.bottom[i]!);
    stretches(
      TS,
      (i) => (i < 4 ? 1e8 : i > 11 ? 2e8 : 0) + from(i) * 1e4 + to(i),
      (a, b) => {
        const [y0, y1] = [from(a), to(a)];
        if (y1 <= y0) return;
        const side = a < 4 ? -1 : a > 11 ? 1 : 0;
        const top = (dy: number, end: number) => {
          if (end > dy)
            draws.push({
              kind: "top",
              rock: "grey",
              x: s.x,
              y: Math.floor(dy / TS),
              dx: s.x * TS + a,
              dy,
              w: b - a,
              h: end - dy,
            });
        };
        if (side === 0) return top(y0, y1);
        // Only beside more rock does the top reach the cell's edge.
        let begin = y0;
        for (let y = s.y0; y <= s.y1; y++)
          if (!solid(s.x + side, y)) {
            top(begin, Math.min(y1, y * TS));
            begin = Math.max(begin, (y + 1) * TS);
          }
        top(begin, y1);
      },
    );
    for (let y = s.y0; y <= s.y1; y++) {
      if (covered(s.x, y)) break;
      for (const [n, dx, dy] of [
        ["l", -1, 0],
        ["r", 1, 0],
        ["u", 0, -1],
        ["d", 0, 1],
      ] as const)
        if (segAt(s.x + dx, y + dy)?.rock === "brown")
          cut(s, `fringe-${n}`, s.x, y, [0, 0, TS, TS], s.x * TS, y * TS);
      const within =
        solid(s.x - 1, y) &&
        solid(s.x + 1, y) &&
        solid(s.x, y - 1) &&
        !covered(s.x, y + 1);
      if (within && rand(s.x, y, 152) < MARKS)
        cut(
          s,
          `mark-${"abcd"[Math.floor(rand(s.x, y, 153) * 4)] ?? "a"}`,
          s.x,
          y,
          [0, 0, TS, TS],
          s.x * TS,
          y * TS,
        );
    }
  }

  // The rims over the tops: the back edge, the sides and their corners.
  const side = (s: Seg, dir: -1 | 1, from: number, to: number): void => {
    // Rock that steps back or forward over a bend has no side there.
    const foot = dir < 0 ? s.footW : s.footE;
    const back = dir < 0 ? s.backW : s.backE;
    const name = dir < 0 ? "west" : "east";
    // The side runs down into the top of the face's outer end, which stands back a little.
    const lean =
      s.foot && !foot && s.h !== "low" && !solid(s.x + dir, s.y1)
        ? SHOULDER
        : 0;
    for (let y = s.y0; y <= s.y1; y++) {
      if (solid(s.x + dir, y)) continue;
      if (foot && y > foot.y1) continue;
      if (back && y < back.y0) continue;
      const [lo, hi] = [Math.max(from, y * TS), Math.min(to, (y + 1) * TS)];
      if (hi <= lo) continue;
      const inward = (i: number) =>
        Math.round(
          3.4 *
            clamp((Math.min(lo + i - from, to - lo - i) - 2) / 12, 0, 1) *
            wave(s.x * TS, lo + i, 21, 7 + dir) +
            lean * clamp((lo + i - to + 14) / 9, 0, 1),
        );
      stretches(hi - lo, inward, (a, b) =>
        cut(
          s,
          `${name}-${abc(s.x, y)}`,
          s.x,
          y,
          [0, lo + a - y * TS, TS, b - a],
          s.x * TS - dir * inward(a),
          lo + a,
        ),
      );
    }
  };
  for (const s of segs) {
    const [x, y] = [s.x, s.y0];
    const shown = (i: number) => s.rim[i]! > s.back[i]! + 2;
    const w = s.open && !solid(x - 1, y) && !s.backW;
    const e = s.open && !solid(x + 1, y) && !s.backE;
    const corner = (w || e) && !covered(x, y);
    if (corner) {
      const box = (a: number, b: number) => [a, 0, b - a, TS] as const;
      if (w) cut(s, "back-l", x, y, box(0, e ? 8 : TS), x * TS, y * TS);
      if (e)
        cut(
          s,
          "back-r",
          x,
          y,
          box(w ? 8 : 0, TS),
          x * TS + (w ? 8 : 0),
          y * TS,
        );
    } else if (s.open) {
      const piece = `back-${abc(x, y)}`;
      stretches(
        TS,
        (i) => (shown(i) ? s.back[i]! : -1e6),
        (a, b) => {
          if (shown(a))
            cut(s, piece, x, y, [a, 0, b - a, TS], x * TS + a, s.back[a]!);
        },
      );
    }
    const top = y * TS;
    side(s, -1, w && corner ? top + TS : top, s.rim[0]! + 7);
    side(s, 1, e && corner ? top + TS : top, s.rim[15]! + 7);
    for (let q = s.y0; q <= s.y1; q++) {
      if (covered(x, q) || !solid(x, q - 1)) continue;
      const nook = (dir: -1 | 1) =>
        solid(x + dir, q) &&
        !solid(x + dir, q - 1) &&
        !((dir < 0 ? s.backW : s.backE)?.y0 === q);
      if (nook(-1)) cut(s, "nook-l", x, q, [0, 0, TS, TS], x * TS, q * TS);
      if (nook(1)) cut(s, "nook-r", x, q, [0, 0, TS, TS], x * TS, q * TS);
    }
  }

  // The faces: a picture for each column, then strips of it along the curves.
  interface Slice {
    seg: Seg;
    piece: string;
    rock: WildCliffRock;
    height: number;
    span: 1 | 2;
    /** 0 for the picture's first column, 1 for its second. */
    part: 0 | 1;
    flip: boolean;
    /** A ledge may cross it. */
    plain: boolean;
    corner?: "end-l" | "end-r" | "in-l" | "in-r" | "both";
    ledge: { px: number; w: number; sx: number; dy: number; piece: string }[];
    tones: { px: number; w: number; tone: "lit" | "dim" | "dark" }[];
  }
  const slices: Slice[] = [];
  const pictureFor = (...of: Seg[]): WildCliffHeight => {
    let need = 0;
    for (const s of of)
      for (let i = 0; i < TS; i++)
        need = Math.max(need, s.bottom[i]! - s.rim[i]!);
    return need <= WILD_CLIFF_HEIGHTS.low.px
      ? "low"
      : need <= WILD_CLIFF_HEIGHTS.short.px
        ? "short"
        : "tall";
  };
  for (const chain of chains) {
    const mine: Slice[] = [];
    let last: string | undefined;
    const add = (
      s: Seg,
      name: string,
      h: WildCliffHeight,
      more: Partial<Slice> = {},
    ): void => {
      mine.push({
        seg: s,
        piece: `${h}-${name}`,
        rock: s.rock,
        height: WILD_CLIFF_HEIGHTS[h].px,
        span: 1,
        part: 0,
        flip: false,
        plain: !s.calm && !more.corner && !/wide-a|blend|crack/.test(name),
        ledge: [],
        tones: [],
        ...more,
      });
    };
    const cornerOf = (s: Seg, dir: -1 | 1): "end" | "in" | undefined =>
      (dir < 0 ? s.footW : s.footE)
        ? undefined
        : !solid(s.x + dir, s.y1)
          ? "end"
          : solid(s.x + dir, s.y1 + 1)
            ? "in"
            : undefined;
    for (let i = 0; i < chain.length; i++) {
      const s = chain[i]!;
      const next = chain[i + 1];
      const flip = blends.get(s);
      if (flip !== undefined && next) {
        // Only the grey family has the piece.
        const h = pictureFor(s, next);
        const both = { span: 2, flip, rock: "grey" } as const;
        add(s, WILD_CLIFF_BLEND, h, both);
        add(next, WILD_CLIFF_BLEND, h, { ...both, part: 1 });
        last = undefined;
        i++;
        continue;
      }
      const [w, e] = [cornerOf(s, -1), cornerOf(s, 1)];
      if (w && e) {
        add(s, `${w}-l`, pictureFor(s), { corner: "both" });
        continue;
      }
      if (w ?? e) {
        const name = w ? (`${w}-l` as const) : (`${e!}-r` as const);
        add(s, name, pictureFor(s), { corner: name });
        continue;
      }
      if (
        next &&
        !cornerOf(next, 1) &&
        next.rock === s.rock &&
        !blends.has(next) &&
        !s.calm &&
        !next.calm
      ) {
        // A rib of rock likes to stand where the cliff turns.
        const r = rand(s.x, s.y1, 154);
        const turn = s.y1 !== next.y1;
        const name =
          r < (turn ? 0.4 : 0.035)
            ? "wide-a"
            : r > (turn ? 0.85 : 0.9)
              ? "wide-b"
              : undefined;
        const h = pictureFor(s, next);
        if (name && name !== last && h !== "low") {
          add(s, name, h, { span: 2 });
          add(next, name, h, { span: 2, part: 1 });
          last = name;
          i++;
          continue;
        }
      }
      last = pickColumn(rand(s.x, s.y1, 155), last);
      add(s, last, pictureFor(s));
    }

    const n = chain.length * TS;
    const x0 = chain[0]!.x * TS;
    const tallness = (i: number) =>
      chain[i >> 4]!.bottom[i & 15]! - chain[i >> 4]!.rim[i & 15]!;
    // Ledges start, stop and slant on their own, and break at ribs, cracks and corners.
    const bare = (i: number): boolean => {
      const c = mine[i >> 4]!;
      return c.plain && tallness(i) >= LEDGE_MIN;
    };
    const y0 = chain[0]!.y1;
    let k = 0;
    for (let i = Math.floor(rand(chain[0]!.x, y0, 171) * 50); i < n; k++) {
      const dice = (salt: number) =>
        rand(chain[0]!.x * 31 + k, y0 * 17 + k, salt);
      const big = tallness(i) > 60;
      const want = Math.round((big ? 40 : 26) + dice(172) * (big ? 80 : 34));
      let w = 0;
      const kind = mine[i >> 4]!.rock;
      while (
        w < want &&
        i + w < n &&
        bare(i + w) &&
        mine[(i + w) >> 4]!.rock === kind
      )
        w++;
      if (w === 0) {
        i += 4;
        continue;
      }
      if (w >= 24 && (big || dice(173) < 0.45)) {
        const share = big ? 0.33 + 0.33 * dice(174) : 0.46 + 0.14 * dice(174);
        const letters = Math.floor(dice(175) * 4);
        const dyAt = (q: number) => {
          const c = chain[q >> 4]!;
          const rim = c.rim[q & 15]!;
          return Math.round(
            rim +
              (c.bottom[q & 15]! - rim) * share -
              8 +
              5 * (wave(x0 + q, y0, 30, 9) - 0.5),
          );
        };
        const pictureAt = (q: number): [string, number] => {
          const d = q - i;
          if (d < TS) return ["ledge-l", d];
          if (d >= w - TS) return ["ledge-r", d - (w - TS)];
          return [`ledge-${"abcd"[((d >> 4) + letters) % 4]!}`, d & 15];
        };
        for (let q = i; q < i + w;) {
          const [piece, sx] = pictureAt(q);
          const dy = dyAt(q);
          let r = q + 1;
          while (r < i + w && (r & 15) !== 0 && dyAt(r) === dy) {
            const [p, s] = pictureAt(r);
            if (p !== piece || s !== sx + r - q) break;
            r++;
          }
          mine[q >> 4]!.ledge.push({ px: q & 15, w: r - q, sx, dy, piece });
          q = r;
        }
      }
      i += w + Math.round((big ? 10 : 40) + dice(176) * (big ? 44 : 90));
    }
    // Rock that turns to the west is lit, rock that turns to the east lies in shade.
    const toneAt = (i: number): 0 | 1 | 2 | 3 => {
      const [a, b] = [Math.max(0, i - 5), Math.min(n - 1, i + 5)];
      const fall =
        (chain[b >> 4]!.bottom[b & 15]! - chain[a >> 4]!.bottom[a & 15]!) /
        (b - a);
      return fall > 0.45 ? 1 : fall < -0.7 ? 3 : fall < -0.35 ? 2 : 0;
    };
    mine.forEach((c, q) => {
      if (c.corner && !c.corner.startsWith("in")) return;
      stretches(
        TS,
        (i) => toneAt(q * TS + i),
        (a, b) => {
          const t = toneAt(q * TS + a);
          if (t)
            c.tones.push({
              px: a,
              w: b - a,
              tone: t === 1 ? "lit" : t === 2 ? "dim" : "dark",
            });
        },
      );
    });
    slices.push(...mine);
  }
  slices.sort((a, b) => a.seg.y1 - b.seg.y1 || a.seg.x - b.seg.x);

  /** A longer column's side beside the face of a neighbour it does not bend into. */
  const beside = (s: Seg): void => {
    for (let y = s.y1; y >= s.y0; y--) {
      if (covered(s.x, y)) continue;
      for (const dir of [-1, 1] as const) {
        const f = segAt(s.x + dir, y);
        if (!f || f.y1 >= s.y1 || !covered(f.x, y)) continue;
        if (f === (dir < 0 ? s.footW : s.footE)) continue;
        const top = f.y1 - y === WILD_CLIFF_HEIGHTS[f.h].rows - 1;
        const piece = top
          ? dir < 0
            ? "turn-r"
            : "turn-l"
          : `${dir < 0 ? "west" : "east"}-${abc(s.x, y)}`;
        cut(s, piece, s.x, y, [0, 0, TS, TS], s.x * TS, y * TS);
      }
    }
  };
  for (const c of slices) {
    const s = c.seg;
    beside(s);
    const { bottom, rim } = s;
    // The picture's upper part hangs from the rim and its lower part stands on the foot, so a
    // lower face leaves out rows between them, and each part changes only with its own line.
    let least = Infinity;
    for (let i = 0; i < TS; i++) least = Math.min(least, bottom[i]! - rim[i]!);
    const upper = Math.min(c.height, Math.max(14, least >> 1));
    const more = { face: true, ...(c.flip ? { flip: true } : {}) };
    const strip = (
      piece: string,
      a: number,
      b: number,
      sy: number,
      h: number,
      dy: number,
      shift = 0,
    ): void => {
      const lead = a === 0 && c.corner === "in-l" ? 3 : 0;
      const tail = b === TS && c.corner === "in-r" ? 3 : 0;
      const w = b - a + lead + tail;
      const first = c.part * TS + a - lead;
      const sx = c.flip ? c.span * TS - first - w : first;
      const box = [sx, sy, w, h] as const;
      cut(
        { rock: c.rock },
        piece,
        s.x,
        s.y1,
        box,
        s.x * TS + a - lead + shift,
        dy,
        more,
      );
    };
    const both = c.corner === "both";
    const half = (i: number) => (both && i > 7 ? 0.5 : 0);
    const named = (a: number) =>
      half(a) ? c.piece.replace(/-l$/, "-r") : c.piece;
    // An outer end narrows towards its top.
    const lean =
      c.height < 40 || !c.corner
        ? 0
        : c.corner === "end-l"
          ? SHOULDER
          : c.corner === "end-r"
            ? -SHOULDER
            : 0;
    const over = (i: number) => rim[i]! + upper - 4;
    stretches(
      TS,
      (i) => over(i) * 1e5 + bottom[i]! + half(i),
      (a, b) => {
        const h = Math.min(c.height, bottom[a]! - over(a));
        strip(named(a), a, b, c.height - h, h, bottom[a]! - h);
      },
    );
    stretches(
      TS,
      (i) => rim[i]! + half(i),
      (a, b) => {
        const [from, to] = [
          Math.max(a, -lean),
          Math.min(b, TS - Math.max(0, lean)),
        ];
        if (to > from) strip(named(a), from, to, 0, upper, rim[a]!, lean);
      },
    );
    for (const l of c.ledge)
      cut(
        { rock: c.rock },
        l.piece,
        s.x,
        s.y1,
        [l.sx, 0, l.w, TS],
        s.x * TS + l.px,
        l.dy,
        { face: true },
      );
    for (const t of c.tones)
      stretches(
        t.w,
        (i) => rim[t.px + i]! * 1e5 + bottom[t.px + i]!,
        (a, b) => {
          const i = t.px + a;
          draws.push({
            kind: "shade",
            tone: t.tone,
            x: s.x,
            y: s.y1,
            dx: s.x * TS + i,
            dy: rim[i]! + 11,
            w: b - a,
            h: bottom[i]! - rim[i]! - 11,
            face: true,
          });
        },
      );
    // The shade on the ground, close under the rock.
    stretches(
      TS,
      (i) => bottom[i]!,
      (a, b) => {
        draws.push({
          kind: "shade",
          tone: "foot",
          x: s.x,
          y: Math.floor((bottom[a]! + 1) / TS),
          dx: s.x * TS + a,
          dy: bottom[a]!,
          w: b - a,
          h: 3,
        });
      },
    );
  }

  // Stones in the pockets of the bends, and here and there along the foot.
  const scree = (s: Seg, px: number, piece: string): void => {
    const i = clamp(px - s.x * TS, 0, 15);
    const base = Math.min((s.y1 + 1) * TS, s.bottom[i]! + 5);
    cut(s, piece, s.x, s.y1, [0, 0, TS, TS], px - 8, base - TS);
  };
  for (const p of pockets) {
    const r = rand(p.px, p.seg.y1, 163);
    if (!p.seg.calm && r < 0.8)
      scree(
        p.seg,
        p.px,
        p.size > 26
          ? r < 0.4
            ? "scree-a"
            : "scree-b"
          : r < 0.3
            ? "scree-b"
            : "scree-c",
      );
  }
  for (const { seg: s, corner } of slices)
    if (corner?.startsWith("end") && !s.calm && rand(s.x, s.y1, 166) < 0.6)
      scree(s, s.x * TS + (corner === "end-l" ? 9 : 7), "scree-c");
  for (const { seg: s, corner } of slices)
    if (!s.calm && !corner?.startsWith("in") && rand(s.x, s.y1, 164) < 0.1)
      scree(
        s,
        s.x * TS + 8,
        rand(s.x, s.y1, 165) < 0.4 ? "scree-b" : "scree-c",
      );

  const over: CliffOver[] = [];
  for (const chain of chains)
    for (const s of chain) {
      if (!s.open) continue;
      const px = s.y0 * TS - Math.min(...s.rim);
      if (px <= 0) continue;
      const prev = over[over.length - 1];
      if (prev && prev.top === s.y0 && prev.x + prev.w === s.x) {
        prev.w++;
        prev.px = Math.max(prev.px, px);
      } else over.push({ x: s.x, w: 1, top: s.y0, px });
    }
  return { draws, over };
}
