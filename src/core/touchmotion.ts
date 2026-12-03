/**
 * Touch motion (note 119 step 11.7, part A): weeds, tall grass and bushes rustle when the
 * player walks through or into them, and a tree shakes when the player walks under it or
 * chops it. Look only: pure rules for the motion curve and the trigger, free of Phaser and
 * the DOM. The scene turns a sample into a sprite's angle about its base.
 *
 * The motion is an angle in degrees about a pivot (the base of a weed or bush, the trunk
 * base of a tree), so the base stays put and the top moves most. A later idle wind sway
 * can add its own angle to the same hook.
 */

/** What is touched: a weed or tall grass, a bush (young tree, tea bush), or a grown tree. */
export type TouchKind = "rustle" | "bush" | "tree";

/** One damped wobble: how long it lasts, its first swing in degrees, and its swings a second. */
export interface WobbleSpec {
  ms: number;
  amp: number;
  hz: number;
}

/**
 * Placeholder numbers (note 119 step 11.7a). A 16 px weed at 12 degrees moves its tip
 * about 3 px; a bush at 7 degrees about 2 to 3 px; an 80 px tree at 1.6 degrees moves
 * its crown about 2 px.
 */
export const WOBBLES: Readonly<Record<TouchKind, WobbleSpec>> = {
  rustle: { ms: 350, amp: 12, hz: 5 },
  bush: { ms: 350, amp: 7, hz: 5 },
  tree: { ms: 500, amp: 1.6, hz: 4 },
};

/**
 * The angle in degrees `t` ms after a touch, leaning first towards `dir` (+1 right, -1
 * left), or undefined once the wobble is over (and before it starts). A sine under an
 * envelope that falls to 0 at the end, so the last frame meets the rest pose.
 */
export function wobbleAngle(
  kind: TouchKind,
  t: number,
  dir: 1 | -1 = 1,
): number | undefined {
  const { ms, amp, hz } = WOBBLES[kind];
  if (!(t >= 0) || t >= ms) return undefined;
  const envelope = (1 - t / ms) ** 1.5;
  return dir * amp * envelope * Math.sin((2 * Math.PI * hz * t) / 1000);
}

/**
 * How far to move a sprite's origin so that `pivot` (its offset from the origin, in
 * pixels, y down) stays put while the sprite turns by `angle` degrees about its origin.
 * Phaser turns clockwise for a positive angle with y down.
 */
export function pivotShift(
  pivot: { x: number; y: number },
  angle: number,
): { dx: number; dy: number } {
  const r = (angle * Math.PI) / 180;
  const c = Math.cos(r);
  const s = Math.sin(r);
  return {
    dx: pivot.x - (pivot.x * c - pivot.y * s),
    dy: pivot.y - (pivot.x * s + pivot.y * c),
  };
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
   * The angle of every live wobble at `now`, and the keys whose wobble just ended (to
   * set back to rest). Ended wobbles are dropped.
   */
  step(now: number): { moving: [string, number][]; ended: string[] } {
    const moving: [string, number][] = [];
    const ended: string[] = [];
    for (const [key, w] of this.live) {
      const a = wobbleAngle(w.kind, now - w.start, w.dir);
      if (a === undefined) {
        this.live.delete(key);
        ended.push(key);
      } else moving.push([key, a]);
    }
    return { moving, ended };
  }

  /** Drop the wobble of `key` without a last step (its sprite is gone). */
  drop(key: string): void {
    this.live.delete(key);
  }
}
