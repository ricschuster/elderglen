/**
 * Touch motion (note 119 step 11.7, part A): weeds, tall grass and bushes rustle when the
 * player walks through or into them, and a tree shakes when the player walks under it or
 * chops it. Look only: pure rules for the motion curve and the trigger, free of Phaser and
 * the DOM.
 *
 * The motion is a sideways offset in whole pixels of a sprite's top part (a tree's
 * canopy, a weed's tips) over its bottom part, which stays put, so a tree's trunk base
 * never moves. It is not a turn: turned pixel art samples badly, and a turned sprite drew
 * with holes in the depth sorted world (Phaser 4.2.1, the step 11.7a fix). A later idle
 * wind sway can add its own offset to the same hook.
 */

/** What is touched: a weed or tall grass, a bush (young tree, tea bush), or a grown tree. */
export type TouchKind = "rustle" | "bush" | "tree";

/**
 * One damped wobble: how long it lasts, its first swing in pixels, its swings a second,
 * and where the moving top part ends, as a share of the sprite's height from its top.
 */
export interface WobbleSpec {
  ms: number;
  amp: number;
  hz: number;
  split: number;
}

/**
 * Placeholder numbers (note 119 step 11.7a): 2 px swings, rounded to whole pixels; a
 * tree's canopy (its top 60%) over its trunk, a weed's or bush's top 60% (of its painted
 * rows) over its foot.
 */
export const WOBBLES: Readonly<Record<TouchKind, WobbleSpec>> = {
  rustle: { ms: 350, amp: 2, hz: 5, split: 0.6 },
  bush: { ms: 350, amp: 2, hz: 5, split: 0.6 },
  tree: { ms: 500, amp: 2, hz: 4, split: 0.6 },
};

/**
 * The top part's offset in pixels `t` ms after a touch, swinging first towards `dir` (+1
 * right, -1 left), or undefined once the wobble is over (and before it starts). A sine
 * under an envelope that falls to 0 at the end, so the last frame meets the rest pose.
 */
export function wobbleOffset(
  kind: TouchKind,
  t: number,
  dir: 1 | -1 = 1,
): number | undefined {
  const { ms, amp, hz } = WOBBLES[kind];
  if (!(t >= 0) || t >= ms) return undefined;
  const envelope = (1 - t / ms) ** 1.5;
  return dir * amp * envelope * Math.sin((2 * Math.PI * hz * t) / 1000);
}

/** `wobbleOffset` in whole pixels, as the sprite draws it (0 when over). */
export function wobblePixels(kind: TouchKind, t: number, dir: 1 | -1 = 1) {
  return Math.round(wobbleOffset(kind, t, dir) ?? 0);
}

/**
 * The first row of a `height` px sprite that stays put: rows above it move. `top` is the
 * picture's first row with paint (a weed's frame is mostly empty air above it), so the
 * share counts from there. At least one painted row moves and the bottom row stays.
 */
export function splitRow(kind: TouchKind, height: number, top = 0): number {
  const from = Math.min(Math.max(top, 0), height - 1);
  return Math.min(
    Math.max(
      from + Math.round((height - from) * WOBBLES[kind].split),
      from + 1,
    ),
    height - 1,
  );
}

/**
 * The touch trigger: fed every frame with the keys the player touches now (the weed under
 * the feet, the bush pushed against, the canopy stood under), it gives the keys just
 * entered. Standing still on a key does not fire it again; stepping off and back on does.
 */
export class TouchTracker {
  private inside = new Set<string>();

  enter(now: Iterable<string>): string[] {
    const next = new Set(now);
    const fresh = [...next].filter((k) => !this.inside.has(k));
    this.inside = next;
    return fresh;
  }
}

interface Wobble {
  kind: TouchKind;
  start: number;
  dir: 1 | -1;
}

/** The wobbles playing now, by key. Only these cost anything a frame. */
export class Wobbles {
  private live = new Map<string, Wobble>();

  /** Start (or restart) the wobble of `key` at time `now` (ms). */
  start(key: string, kind: TouchKind, now: number, dir: 1 | -1 = 1): void {
    this.live.set(key, { kind, start: now, dir });
  }

  get size(): number {
    return this.live.size;
  }

  has(key: string): boolean {
    return this.live.has(key);
  }

  /**
   * The top part's offset (whole pixels) of every live wobble at `now`, and the keys
   * whose wobble just ended (to set back to rest). Ended wobbles are dropped.
   */
  step(now: number): { moving: [string, number][]; ended: string[] } {
    const moving: [string, number][] = [];
    const ended: string[] = [];
    for (const [key, w] of this.live) {
      const t = now - w.start;
      if (wobbleOffset(w.kind, t, w.dir) === undefined) {
        this.live.delete(key);
        ended.push(key);
      } else moving.push([key, wobblePixels(w.kind, t, w.dir)]);
    }
    return { moving, ended };
  }

  /** Drop the wobble of `key` without a last step (its sprite is gone). */
  drop(key: string): void {
    this.live.delete(key);
  }
}

/** A touch wobble plus the wind's sway (step 11.7b) never moves a top part further. */
export const MAX_OFFSET = 3;

/**
 * The top part's offset with the wind's sway added to the touch wobble, in whole pixels,
 * at most `MAX_OFFSET` either way: the two add rather than one replacing the other.
 */
export function combinedOffset(wobble: number, sway: number): number {
  const v = Math.max(-MAX_OFFSET, Math.min(MAX_OFFSET, wobble + sway));
  return v === 0 ? 0 : v;
}

/** What the wind sways a touch kind as: a tree's canopy, or a weed, tuft or bush. */
export function swayKindOf(kind: TouchKind): "tree" | "grass" {
  return kind === "tree" ? "tree" : "grass";
}

/** One run of rows that moves by the same whole pixels: rows `from` to `to - 1`. */
export interface Band {
  from: number;
  to: number;
  dx: number;
}

/**
 * How the bend spreads up a top part (note 119 step 12.19): a row's share of the full
 * offset is its height share above the base to this power. Under 1 the bend bows out,
 * so most of a canopy moves and only its lowest rows stay with the trunk.
 */
export const BEND_POWER = 0.7;

/**
 * A top part bent by `offset` whole pixels instead of slid as one block (note 119 step
 * 12.19): rows `top` to `bottom - 1` in runs of equal offset, the top row moving the
 * full `offset`, the bottom row (where it meets the trunk or the foot) 0, each row in
 * between its share (`BEND_POWER`) rounded. Adjacent runs differ by one pixel, so the
 * outline steps rather than tears. Empty when there are no rows.
 */
export function bendBands(top: number, bottom: number, offset: number): Band[] {
  const bands: Band[] = [];
  if (bottom <= top) return bands;
  const span = Math.max(1, bottom - 1 - top);
  const mag = Math.abs(offset);
  const sign = offset < 0 ? -1 : 1;
  for (let y = top; y < bottom; y++) {
    const share = (bottom - 1 - y) / span;
    const v = Math.round(mag * share ** BEND_POWER);
    const dx = v === 0 ? 0 : sign * v;
    const last = bands[bands.length - 1];
    if (last && last.dx === dx) last.to = y + 1;
    else bands.push({ from: y, to: y + 1, dx });
  }
  return bands;
}

/** The side of one square of `SpotGrid`, in map pixels. */
export const SPOT_CELL = 128;

/**
 * Keys by where they stand, in squares of the map, so a frame visits only the ones near
 * the screen and not every tree of a forest (note 163).
 */
export class SpotGrid {
  private cells = new Map<number, Set<string>>();
  private at = new Map<string, number>();

  private cell(cx: number, cy: number): number {
    return cy * 4096 + cx;
  }

  set(key: string, x: number, y: number): void {
    const id = this.cell(Math.floor(x / SPOT_CELL), Math.floor(y / SPOT_CELL));
    if (this.at.get(key) === id) return;
    this.delete(key);
    let cell = this.cells.get(id);
    if (!cell) this.cells.set(id, (cell = new Set()));
    cell.add(key);
    this.at.set(key, id);
  }

  delete(key: string): void {
    const id = this.at.get(key);
    if (id === undefined) return;
    this.cells.get(id)!.delete(key);
    this.at.delete(key);
  }

  /** Call `visit` for every key in a square that touches the rectangle. */
  visit(
    left: number,
    top: number,
    right: number,
    bottom: number,
    visit: (key: string) => void,
  ): void {
    const x1 = Math.floor(right / SPOT_CELL);
    const y1 = Math.floor(bottom / SPOT_CELL);
    for (let cy = Math.floor(top / SPOT_CELL); cy <= y1; cy++)
      for (let cx = Math.floor(left / SPOT_CELL); cx <= x1; cx++) {
        const cell = this.cells.get(this.cell(cx, cy));
        if (cell) for (const key of cell) visit(key);
      }
  }
}
