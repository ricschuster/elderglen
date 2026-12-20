// Farm animals and the pet block the player (note 140 ruling 11). This is the push rule, pure: the
// scene tells it each frame which creature the walk ran into, and it answers which ones the player
// may walk through. A short push asks the creature to step aside; if it cannot, the player passes.

import type { Vec } from "./movement";

/** Ask-aside answers: it is stepping now, it has nowhere to go, or it was told to step. */
export type Aside = "ok" | "moving" | "stuck";

/** How long the player pushes before the creature is asked to step aside (ms). */
export const PUSH_MS = 300;
/** The longest a push waits in all before the player passes anyway (ms). */
export const WAIT_MS = 1000;
/** A creature let through that the player never entered is forgotten after this (ms). */
const PASS_GRACE_MS = 1500;

/**
 * Where a creature at `at` steps when pushed from `from`, best first: to either side of the push
 * (the farther from the player first), then straight ahead, never back at the player. Ahead is last,
 * or the player would only herd it along in front of them.
 */
export function asideTiles(at: Vec, from: Vec): Vec[] {
  const dx = at.x - from.x;
  const dy = at.y - from.y;
  const far = (t: Vec): number =>
    Math.abs(t.x - from.x) + Math.abs(t.y - from.y);
  const across = Math.abs(dx) >= Math.abs(dy);
  const sides = across
    ? [
        { x: at.x, y: at.y + 1 },
        { x: at.x, y: at.y - 1 },
      ]
    : [
        { x: at.x + 1, y: at.y },
        { x: at.x - 1, y: at.y },
      ];
  sides.sort((a, b) => far(b) - far(a));
  const ahead = across
    ? { x: at.x + (Math.sign(dx) || 1), y: at.y }
    : { x: at.x, y: at.y + Math.sign(dy) };
  return [...sides, ahead];
}

interface Passing {
  entered: boolean;
  ms: number;
}

export class CreaturePush {
  private id: number | undefined;
  private ms = 0;
  private told = false;
  /** How long the player has stood still against creatures, whichever they were (ms). */
  private still = 0;
  private readonly pass = new Map<number, Passing>();

  /** True while a push is under way and not yet let through (for the tap walker's patience). */
  get waiting(): boolean {
    return this.id !== undefined && !this.pass.has(this.id);
  }

  /** Ids the player may walk through now. */
  passing(): ReadonlySet<number> {
    return new Set(this.pass.keys());
  }

  /**
   * One frame. `inWay` is the creature that refused the player's move this frame (undefined when
   * nothing did, or the player is not trying to move); `overlapping` the creatures whose tiles the
   * player's body overlaps after the move; `ask` steps one aside; `moved` is true when the player got
   * on all the same (sliding past). The longest wait counts across creatures, so two neighbours in
   * turn cannot hold the player longer than one. Returns the ids to pass.
   */
  tick(
    dtMs: number,
    inWay: number | undefined,
    overlapping: ReadonlySet<number>,
    ask: (id: number) => Aside,
    moved = false,
  ): ReadonlySet<number> {
    for (const [id, p] of this.pass) {
      if (overlapping.has(id)) p.entered = true;
      else if (p.entered) this.pass.delete(id);
      else if ((p.ms += dtMs) > PASS_GRACE_MS) this.pass.delete(id);
    }
    this.still = inWay === undefined || moved ? 0 : this.still + dtMs;
    if (inWay === undefined || this.pass.has(inWay)) {
      this.id = undefined;
      this.ms = 0;
      this.told = false;
      return this.passing();
    }
    if (inWay !== this.id) {
      this.id = inWay;
      this.ms = 0;
      this.told = false;
    }
    this.ms += dtMs;
    const waited = Math.max(this.ms, this.still);
    if (this.ms < PUSH_MS && waited < WAIT_MS) return this.passing();
    let r: Aside = "ok";
    if (!this.told && waited < WAIT_MS) {
      r = ask(inWay);
      if (r === "ok") this.told = true;
    }
    if (r === "stuck" || waited >= WAIT_MS) {
      this.pass.set(inWay, { entered: false, ms: 0 });
      this.id = undefined;
      this.ms = 0;
      this.told = false;
    }
    return this.passing();
  }
}

/** True if a feet box (middle of the bottom edge `pos`, half width `hw`, height `h`) overlaps a tile. */
export function boxOverlaps(
  pos: { x: number; y: number },
  body: { hw: number; h: number },
  tileSize: number,
  x: number,
  y: number,
): boolean {
  const x0 = Math.floor((pos.x - body.hw) / tileSize);
  const x1 = Math.floor((pos.x + body.hw - 0.001) / tileSize);
  const y0 = Math.floor((pos.y - body.h) / tileSize);
  const y1 = Math.floor((pos.y - 0.001) / tileSize);
  return x >= x0 && x <= x1 && y >= y0 && y <= y1;
}
