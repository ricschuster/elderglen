// Two players, one herd (note 140 A4e). Pure: no Phaser, no DOM, no clock of its own.
// One player per map "runs" the herd (wanders it); everyone else on the map draws the rows the
// runner sends. This module holds the runner choice, the row type with its validation, and the
// blend between two snapshots of rows.
import type { PlayerId } from "./players";

/** Rows in one message at most (a barn and a coop hold far fewer). */
export const MAX_HERD_ROWS = 64;
/** Longest wait one ask may name, in ms. */
export const MAX_ASK_WAIT_MS = 15000;
/** Followers draw the rows this far behind the newest, so there are two to blend (rows come every 200 ms). */
export const HERD_DELAY_MS = 260;
/** Between two rows farther apart than this (pixels) there is nothing to blend: the animal appeared or was moved. */
export const HERD_JUMP_PX = 48;

/** An animal as shared: id, x, y (pixels, feet), facing 0..3 (down, right, up, left), mode 0..2 (rest, walk, sleep), graze 0 or 1. */
export type HerdRow = [
  id: number,
  x: number,
  y: number,
  face: number,
  mode: number,
  graze: number,
];

/** What a follower asks of the runner for one animal. */
export type HerdAsk =
  | { kind: "aside"; id: number; x: number; y: number }
  | { kind: "wait"; id: number; ms: number };

/** The player number of an id like "p12", or Infinity for anything else. */
function numOf(id: PlayerId): number {
  const n = /^p(\d+)$/.exec(id);
  return n ? Number(n[1]) : Infinity;
}

/**
 * Who runs the herd of `map`: the host (p1) when they stand there, else the connected player there with the
 * lowest number (p2 before p10). `players` are the connected players and the map each stands on.
 */
export function pickRunner(
  map: string,
  players: readonly { id: PlayerId; map: string }[],
): PlayerId | undefined {
  let best: PlayerId | undefined;
  for (const p of players) {
    if (p.map !== map) continue;
    if (best === undefined || numOf(p.id) < numOf(best)) best = p.id;
  }
  return best;
}

const fin = (v: unknown): v is number =>
  typeof v === "number" && Number.isFinite(v) && Math.abs(v) < 1e6;

/** One row, well formed. */
export function validRow(r: unknown): r is HerdRow {
  return (
    Array.isArray(r) &&
    r.length === 6 &&
    Number.isInteger(r[0]) &&
    fin(r[1]) &&
    fin(r[2]) &&
    Number.isInteger(r[3]) &&
    r[3] >= 0 &&
    r[3] <= 3 &&
    Number.isInteger(r[4]) &&
    r[4] >= 0 &&
    r[4] <= 2 &&
    (r[5] === 0 || r[5] === 1)
  );
}

/** A list of rows, capped, each well formed, ids distinct. */
export function validRows(rows: unknown): rows is HerdRow[] {
  if (!Array.isArray(rows) || rows.length > MAX_HERD_ROWS) return false;
  const ids = new Set<number>();
  for (const r of rows) {
    if (!validRow(r) || ids.has(r[0])) return false;
    ids.add(r[0]);
  }
  return true;
}

/** An ask, well formed. The wait is capped by `clampAsk`, not refused. */
export function validAsk(a: unknown): a is HerdAsk {
  if (typeof a !== "object" || a === null) return false;
  const o = a as Record<string, unknown>;
  if (!Number.isInteger(o.id)) return false;
  if (o.kind === "aside")
    return (
      Number.isInteger(o.x) && Number.isInteger(o.y) && fin(o.x) && fin(o.y)
    );
  return o.kind === "wait" && fin(o.ms);
}

/** The ask with its wait kept between 0 and `MAX_ASK_WAIT_MS`. */
export function clampAsk(a: HerdAsk): HerdAsk {
  return a.kind === "wait"
    ? { ...a, ms: Math.max(0, Math.min(MAX_ASK_WAIT_MS, a.ms)) }
    : a;
}

/** Rows a little way from `a` toward `b`: k 0 is `a`, k 1 is `b`. Facing, mode and graze come from `b`. */
export function blendRows(
  a: readonly HerdRow[],
  b: readonly HerdRow[],
  k: number,
  jump = HERD_JUMP_PX,
): HerdRow[] {
  const from = new Map(a.map((r) => [r[0], r]));
  const t = Math.max(0, Math.min(1, k));
  return b.map((r) => {
    const o = from.get(r[0]);
    if (!o || Math.hypot(r[1] - o[1], r[2] - o[2]) > jump) return [...r];
    return [
      r[0],
      o[1] + (r[1] - o[1]) * t,
      o[2] + (r[2] - o[2]) * t,
      r[3],
      r[4],
      r[5],
    ];
  });
}

interface Snap {
  t: number;
  rows: HerdRow[];
}

/** The latest few snapshots of rows, and the rows to draw at a time a little in the past. */
export class HerdBuffer {
  private snaps: Snap[] = [];

  constructor(private readonly delayMs = HERD_DELAY_MS) {}

  /** Keep a snapshot that arrived at `nowMs`. */
  observe(rows: readonly HerdRow[], nowMs: number): void {
    this.snaps.push({ t: nowMs, rows: rows.map((r) => [...r] as HerdRow) });
    if (this.snaps.length > 6) this.snaps.shift();
  }

  get empty(): boolean {
    return this.snaps.length === 0;
  }

  /** The newest rows as they came. */
  latest(): HerdRow[] {
    return this.snaps[this.snaps.length - 1]?.rows ?? [];
  }

  /** The rows to draw at `nowMs`: blended between the two snapshots around `nowMs - delay`; never ahead of the newest. */
  sample(nowMs: number): HerdRow[] {
    const s = this.snaps;
    if (s.length === 0) return [];
    const at = nowMs - this.delayMs;
    const newest = s[s.length - 1]!;
    if (at >= newest.t || s.length === 1) return newest.rows;
    if (at <= s[0]!.t) return s[0]!.rows;
    let i = s.length - 2;
    while (i > 0 && s[i]!.t > at) i -= 1;
    const a = s[i]!;
    const b = s[i + 1]!;
    return blendRows(a.rows, b.rows, (at - a.t) / (b.t - a.t));
  }
}
