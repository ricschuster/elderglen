import { creatureById, type CreatureState } from "./creatures";

/**
 * Which picture a creature shows (note 141 C5). Pure: the scene keeps one `PoseMemory` per
 * creature beside its sprite (a guest's creature objects are replaced by every message).
 * Walkers turn four ways from the drawn movement (left is right mirrored); the rest play one
 * loop, mirrored to the player's side.
 */

/** The kinds that walk on legs and have `down`, `up` and `right` frames. */
export const WALKERS: ReadonlySet<string> = new Set([
  "pebbleback",
  "rock-crab",
  "mossbeetle",
  "frostnibbler",
  "icicle-hopper",
  "nabbler",
  "cinder-pup",
  "old-digger",
  "burrmouse",
  "glimmer-nibbler",
]);

export type Facing4 = "down" | "up" | "left" | "right";

export interface PoseMemory {
  x: number;
  y: number;
  dir: Facing4;
  /** Looper mirroring. */
  mirrored: boolean;
  /** Pixels walked since it last set off. */
  walked: number;
  /** When it last set off, and when it last moved, in ms. */
  startedAt: number;
  movedAt: number;
}

export interface PoseInput {
  kind: string;
  state: CreatureState;
  x: number;
  y: number;
  /** Radians toward the player. */
  face: number;
}

export interface Pose {
  /** The frame's name after `creature-<kind>-`. */
  pose: string;
  flip: boolean;
  memory: PoseMemory;
}

/** Without a move for this long it stands (longer than the gap between a guest's messages). */
const STILL_MS = 150;
/** Pixels walked a frame. */
const STRIDE = 4;
/** Seconds of one hop, as in `stepCreature`. */
const HOP_SECONDS = 0.3;
/** How much the other axis must lead before a walker turns, so diagonals do not flicker. */
const TURN_BIAS = 1.2;
/** Looper mirroring: the player must be this far to a side (cosine of `face`). */
const SIDE = 0.15;
const HOP_FRAME_MS = 75;
const WING_MS = 160;
const WING_FAST_MS = 90;

const facingFromMove = (dir: Facing4, dx: number, dy: number): Facing4 => {
  const ax = Math.abs(dx);
  const ay = Math.abs(dy);
  const sideways = dir === "left" || dir === "right";
  const horizontal = sideways ? ay <= ax * TURN_BIAS : ax > ay * TURN_BIAS;
  if (horizontal) return dx < 0 ? "left" : "right";
  return dy < 0 ? "up" : "down";
};

const facingFromAngle = (face: number): Facing4 => {
  const x = Math.cos(face);
  const y = Math.sin(face);
  if (Math.abs(x) > Math.abs(y)) return x < 0 ? "left" : "right";
  return y < 0 ? "up" : "down";
};

export function creaturePose(
  c: PoseInput,
  last: PoseMemory | undefined,
  now: number,
): Pose {
  const def = creatureById(c.kind);
  const memory: PoseMemory = last
    ? { ...last }
    : {
        x: c.x,
        y: c.y,
        dir: "down",
        mirrored: false,
        walked: 0,
        startedAt: now,
        movedAt: -Infinity,
      };
  const dx = c.x - memory.x;
  const dy = c.y - memory.y;
  const step = Math.hypot(dx, dy);
  memory.x = c.x;
  memory.y = c.y;
  if (step > 0.01) {
    if (now - memory.movedAt > STILL_MS) {
      memory.walked = 0;
      memory.startedAt = now;
    }
    memory.walked += step;
    memory.movedAt = now;
  }
  const moving = now - memory.movedAt <= STILL_MS;
  const asleep = def?.sleeper === true && c.state === "wander";

  if (!WALKERS.has(c.kind)) {
    const side = Math.cos(c.face);
    if (Math.abs(side) > SIDE) memory.mirrored = side < 0;
    let frame: number;
    if (def?.behaviour === "hopper")
      frame = moving
        ? Math.floor((now - memory.startedAt) / HOP_FRAME_MS) % 4
        : 0;
    else {
      const fast = c.state === "chase" || c.state === "dash";
      frame = Math.floor(now / (fast ? WING_FAST_MS : WING_MS)) % 4;
    }
    return { pose: `loop-${frame}`, flip: memory.mirrored, memory };
  }

  if (asleep) return { pose: "sleep-0", flip: false, memory };
  // The step back after a hit, and a daze, keep the facing.
  if (c.state === "windup") memory.dir = facingFromAngle(c.face);
  else if (step > 0.01 && c.state !== "recover" && c.state !== "stagger")
    memory.dir = facingFromMove(memory.dir, dx, dy);
  // A hopper runs its four frames over each hop.
  const stride =
    def?.behaviour === "hopper" ? (def.speed * HOP_SECONDS) / 4 : STRIDE;
  const frame =
    moving && c.state !== "windup" ? Math.floor(memory.walked / stride) % 4 : 0;
  const flip = memory.dir === "left";
  return {
    pose: `${flip ? "right" : memory.dir}-${frame}`,
    flip,
    memory,
  };
}
