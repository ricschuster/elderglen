// Where and how a farm animal wanders (note 140 A4b). Pure choosing, with an injected random, so it
// is unit tested; the scene (`src/scenes/farm-animals.ts`) draws it and nothing here is saved.

export interface Tile {
  x: number;
  y: number;
}

export type Facing = "down" | "right" | "up" | "left";

/** Pixels a second an animal walks: a little slower when young, quicker when it has far to go home. */
export function animalSpeed(young: boolean, far: boolean): number {
  const base = young ? 18 : 22;
  return far ? base * 1.5 : base;
}

/** Milliseconds a walk frame shows, so the feet keep pace with the ground (a stride is about a cell wide). */
export function walkFrameMs(cell: number, speed: number): number {
  const stride = cell >= 32 ? 22 : 12;
  return Math.round((stride / 4 / speed) * 1000);
}

/** The farthest a walk goes, in tiles. Young animals keep closer. */
export function walkReach(young: boolean): { min: number; max: number } {
  return young ? { min: 1, max: 4 } : { min: 2, max: 6 };
}

export interface Rest {
  kind: "stand" | "graze";
  ms: number;
}

/** The chance that another rest or graze follows one, so most of the herd stands at any time. */
export const STAY_CHANCE = 0.5;

/** What it does between walks: a rest or a graze, calm and unhurried (owner, 2026-12-20). */
export function chooseRest(random: () => number): Rest {
  const graze = random() < 0.55;
  return graze
    ? { kind: "graze", ms: 6000 + random() * 12000 }
    : { kind: "stand", ms: 4000 + random() * 6000 };
}

/**
 * A tile `min` to `max` tiles (Chebyshev) from `from` that `ok` accepts, found by random tries.
 * Undefined if none of `tries` did.
 */
export function pickTile(
  from: Tile,
  random: () => number,
  ok: (x: number, y: number) => boolean,
  min: number,
  max: number,
  tries = 10,
): Tile | undefined {
  for (let i = 0; i < tries; i++) {
    const dx = Math.round((random() * 2 - 1) * max);
    const dy = Math.round((random() * 2 - 1) * max);
    if (Math.max(Math.abs(dx), Math.abs(dy)) < min) continue;
    const x = from.x + dx;
    const y = from.y + dy;
    if (ok(x, y)) return { x, y };
  }
  return undefined;
}

/**
 * The way off a tile that stopped being open ground (a crop sown under an animal): the shortest
 * steps over `pass` tiles to the first tile that `ok` accepts, at most `limit` tiles looked at.
 * Undefined when there is none.
 */
export function wayOff(
  from: Tile,
  pass: (x: number, y: number) => boolean,
  ok: (x: number, y: number) => boolean,
  limit = 400,
): Tile[] | undefined {
  const seen = new Set<string>([`${from.x},${from.y}`]);
  const queue: { t: Tile; path: Tile[] }[] = [{ t: from, path: [] }];
  for (let i = 0; i < queue.length && i < limit; i++) {
    const c = queue[i]!;
    if (c.path.length > 0 && ok(c.t.x, c.t.y)) return c.path;
    for (const [dx, dy] of [
      [0, 1],
      [1, 0],
      [-1, 0],
      [0, -1],
    ] as const) {
      const t = { x: c.t.x + dx, y: c.t.y + dy };
      const k = `${t.x},${t.y}`;
      if (seen.has(k) || !pass(t.x, t.y)) continue;
      seen.add(k);
      queue.push({ t, path: [...c.path, t] });
    }
  }
  return undefined;
}

/**
 * Spread `count` animals over the open ground reachable from `start` (a flood fill of at most
 * `limit` tiles within `radius`), never two on a tile and not on `start` itself. When the ground
 * is smaller than the herd the rest stand on `start`.
 */
export function spreadTiles(
  start: Tile,
  count: number,
  random: () => number,
  open: (x: number, y: number) => boolean,
  radius = 9,
  limit = 500,
): Tile[] {
  const seen = new Set<number>([start.y * 65536 + start.x]);
  const queue: (Tile & { d: number })[] = [{ ...start, d: 0 }];
  const found: Tile[] = [];
  for (let i = 0; i < queue.length && queue.length < limit; i++) {
    const c = queue[i]!;
    if (c.d >= 2 && c.d <= radius) found.push({ x: c.x, y: c.y });
    if (c.d >= radius) continue;
    for (const [dx, dy] of [
      [0, 1],
      [1, 0],
      [-1, 0],
      [0, -1],
    ] as const) {
      const x = c.x + dx;
      const y = c.y + dy;
      const k = y * 65536 + x;
      if (x < 0 || y < 0 || seen.has(k) || !open(x, y)) continue;
      seen.add(k);
      queue.push({ x, y, d: c.d + 1 });
    }
  }
  const out: Tile[] = [];
  for (let n = 0; n < count; n++) {
    if (found.length === 0) out.push({ ...start });
    else out.push(found.splice(Math.floor(random() * found.length), 1)[0]!);
  }
  return out;
}

/** The facing of a step from (0,0) to (dx, dy). */
export function facingOf(dx: number, dy: number): Facing {
  return Math.abs(dx) > Math.abs(dy)
    ? dx > 0
      ? "right"
      : "left"
    : dy > 0
      ? "down"
      : "up";
}

/** The sheet row and mirror for a facing (left is the right frames mirrored). */
export function facingFrame(f: Facing): {
  row: "down" | "right" | "up";
  flip: boolean;
} {
  return f === "left" ? { row: "right", flip: true } : { row: f, flip: false };
}
