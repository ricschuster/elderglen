/**
 * The farmer's tool use poses (note 146 G2): one table of hand spots, tool angles and times, and
 * the pure function that picks the pose. Free of Phaser; `src/scenes/toolswing.ts` draws it.
 *
 * The rule acts on the press. A sweep, a pour and a cast show at once. The hoe, axe and pickaxe share
 * one overhead swing (note 150): the tool waits up over the head, comes over in one quick frame and
 * lands on the ground ahead at `CHOP_MS.over`; the scene holds the sound and the changed ground back
 * until then. After a short hold the tool goes back up only while Use is held.
 *
 * Spots are in the 16 by 36 body cell: x from its left edge, y from the shirt's top row, so every
 * body fits. Angles are degrees on screen, clockwise, 0 pointing right. The left side is the right
 * side mirrored by the drawer (`flip`).
 */
import type { BodyDir } from "./body";
import type { CanView, ToolView } from "./swingart";
import { swingArc } from "./swingfx";
import type { WeaponFamily } from "./combat";

export type SwingKind = "chop" | "sweep" | "club" | "pour" | "rod" | "sling";
type Side = Exclude<BodyDir, "left">;

export interface SwingPose {
  /** The hand's spot: cell x, and y from the shirt's top row. */
  hand: readonly [number, number];
  /** Where the tool points. */
  angle: number;
  /** The upper body sinks this many pixels (the hit). */
  dip: number;
  /** The head leans this far forward of the feet, the chest half as far; below 0 is back. */
  lean: number;
  /** The head sinks this much more than the chest. */
  nod: number;
  /** Both hands hold the tool; `elbows` are where the arms bend (the near or left one first). */
  two: boolean;
  elbows: readonly (readonly [number, number])[];
  /** The tool's drawn length, under 1 when it points towards or away from the viewer. */
  length: number;
  /** The hand's y counts from a grown human's shirt, so the tool meets the ground on every body. */
  planted: boolean;
  /** Drawn mirrored (the left side). */
  flip: boolean;
  /** The tool is behind the body (facing away). */
  behind: boolean;
  /**
   * Facing down or up, the hoe, axe and pickaxe are seen along the swing (`swingart.ts`): which
   * view, and how far the head's far end is from the lower hand. From the side, neither is set.
   */
  view?: ToolView;
  reach?: number;
  /**
   * Facing down or up, the watering can has its own picture too (`swingart.ts`), with a hand `grip`
   * pixels to each side of the hand's spot.
   */
  can?: CanView;
  grip?: number;
}

type Key = readonly [x: number, y: number, angle: number];

type ChopPhase = "up" | "over" | "hit" | "rest";
type ChopKey = Partial<Omit<SwingPose, "flip" | "hand" | "angle">> & {
  at: Key;
};

/** Hoe, axe and pickaxe, one swing for all three. `over` also leads back up to the next blow. */
export const CHOP: Record<Side, Record<ChopPhase, ChopKey>> = {
  right: {
    up: { at: [5, -11, -150], lean: -1 },
    over: { at: [15, -5, -50], lean: 1 },
    hit: { at: [13, 6, 45], lean: 2, dip: 2, planted: true },
    rest: { at: [13, 6, 45], lean: 1, dip: 1, planted: true },
  },
  down: {
    up: {
      at: [7, -11, -90],
      view: "raised",
      reach: 14,
      elbows: [
        [-1, -5],
        [15, -5],
      ],
    },
    over: {
      at: [7, -7, -90],
      length: 0.6,
      view: "over",
      reach: 9,
      dip: 1,
      elbows: [
        [-1, -2],
        [15, -2],
      ],
    },
    hit: {
      at: [7, 8, 90],
      view: "struck",
      reach: 14,
      dip: 2,
      nod: 1,
      planted: true,
    },
    rest: {
      at: [7, 8, 90],
      view: "struck",
      reach: 14,
      dip: 1,
      planted: true,
    },
  },
  up: {
    up: {
      at: [7, -11, -90],
      behind: false,
      view: "raised",
      reach: 14,
      elbows: [
        [-1, -5],
        [15, -5],
      ],
    },
    over: {
      at: [7, -10, -90],
      length: 0.7,
      view: "over",
      reach: 12,
      elbows: [
        [0, -4],
        [14, -4],
      ],
    },
    hit: {
      at: [7, -3, -90],
      length: 0.8,
      view: "over",
      reach: 18,
      dip: 2,
      nod: 1,
      elbows: [
        [0, 3],
        [14, 3],
      ],
    },
    rest: {
      at: [7, -3, -90],
      length: 0.8,
      view: "over",
      reach: 18,
      dip: 1,
      elbows: [
        [0, 3],
        [14, 3],
      ],
    },
  },
};
/**
 * End of each chop phase in ms; the blow lands when `over` ends. `lift` ends the way back
 * over while Use is held. Everything up to the hit shows even while walking.
 */
export const CHOP_MS = {
  up: 80,
  over: 110,
  hit: 215,
  rest: 320,
  lift: 355,
};

/** A pour or cast still shows this long when the farmer walks off. */
const WALK_MS = 120;

/** The watering can: tilted while it pours, then level. */
export const POUR: Record<Side, Record<"pour" | "level", Key>> = {
  right: { pour: [12, 3, 35], level: [12, 4, 0] },
  down: { pour: [7, 3, 90], level: [7, 3, 90] },
  up: { pour: [7, -2, -90], level: [7, -1, -90] },
};
/** Both hands on the can facing down or up, and where the elbows bend. */
const CAN_HANDS: Record<"down" | "up", Partial<SwingPose>> = {
  down: {
    two: true,
    grip: 4,
    elbows: [
      [1, 5],
      [13, 5],
    ],
  },
  up: {
    two: true,
    grip: 3,
    elbows: [
      [0, 4],
      [14, 4],
    ],
  },
};
export const POUR_MS = { pour: 240, level: 320 };

/** The rod: back while the cast is charged, forward while the line is out. */
export const ROD: Record<Side, Record<"back" | "out", Key>> = {
  right: { back: [12, -4, -120], out: [13, 3, -20] },
  down: { back: [1, -6, -90], out: [5, 4, 75] },
  up: { back: [14, -6, -75], out: [14, 1, -60] },
};

/** How long the rod still shows once the line is in. */
export const ROD_MS = 280;

/** The sling is held out for the shot. */
export const SLING: Record<Side, Key> = {
  right: [14, 1, 0],
  down: [5, 4, 0],
  up: [13, -2, 0],
};
export const SLING_MS = 160;

/** A sweep steps through this many positions along the weapon's arc. */
export const SWEEP_STEPS = 4;
/** The hand circles this far round the chest. */
export const SWEEP_HAND = { x: 7.5, y: 3, r: 6 };

const pose = (k: Key, facing: BodyDir, dip = false): SwingPose => ({
  hand: [k[0], k[1]],
  angle: k[2],
  dip: dip ? 1 : 0,
  lean: 0,
  nod: 0,
  two: false,
  elbows: [],
  length: 1,
  planted: false,
  flip: facing === "left",
  behind: facing === "up",
});

const sideOf = (f: BodyDir): Side => (f === "left" ? "right" : f);

/** The rod's two held poses (the fishing screen sets them; they have no end time). */
export function rodPose(facing: BodyDir, out: boolean): SwingPose {
  return pose(ROD[sideOf(facing)][out ? "out" : "back"], facing);
}

/** The swing kind of a weapon family. */
export function weaponSwing(family: WeaponFamily): SwingKind {
  return family === "sling" ? "sling" : family === "blade" ? "sweep" : "club";
}

/**
 * The pose `ms` after the hit, or undefined once the swing is over.
 * `again`: Use is held and will hit again. `moving`: the farmer walks, which ends everything after
 * the hit itself.
 */
export function swingPose(
  kind: SwingKind,
  facing: BodyDir,
  ms: number,
  again = false,
  moving = false,
): SwingPose | undefined {
  const side = sideOf(facing);
  if (kind === "chop") {
    const show = (phase: ChopPhase): SwingPose => {
      const { at, ...rest } = CHOP[side][phase];
      return { ...pose(at, facing), two: true, ...rest };
    };
    if (ms < CHOP_MS.over) return show(ms < CHOP_MS.up ? "up" : "over");
    if (ms < CHOP_MS.hit) return show("hit");
    if (moving) return undefined;
    if (ms < CHOP_MS.rest) return show("rest");
    if (!again) return undefined;
    return show(ms < CHOP_MS.lift ? "over" : "up");
  }
  if (kind === "pour") {
    const show = (can: CanView, dip = false): SwingPose => {
      const p = pose(POUR[side][can], facing, dip);
      return side === "right" ? p : { ...p, ...CAN_HANDS[side], can };
    };
    if (ms < (moving ? WALK_MS : POUR_MS.pour))
      return show("pour", ms < WALK_MS);
    return !moving && ms < POUR_MS.level ? show("level") : undefined;
  }
  if (kind === "sling")
    return ms < SLING_MS ? pose(SLING[side], facing) : undefined;
  if (kind === "rod")
    return ms < (moving ? WALK_MS : ROD_MS) ? rodPose(facing, true) : undefined;
  // The same arc the white sweep follows, so tool and effect move as one.
  const arc = swingArc(kind === "club" ? "club" : "blade", facing)!;
  if (ms >= arc.ms) return undefined;
  const step = Math.min(
    SWEEP_STEPS - 1,
    Math.floor((ms / arc.ms) * SWEEP_STEPS),
  );
  const t = step / (SWEEP_STEPS - 1);
  const screen = ((arc.from + (arc.to - arc.from) * t) * 180) / Math.PI;
  // Mirrored later, so the left side is worked out as seen in the mirror.
  const angle = Math.round(facing === "left" ? 180 - screen : screen);
  const a = (angle * Math.PI) / 180;
  const hand: Key = [
    Math.round(SWEEP_HAND.x + Math.cos(a) * SWEEP_HAND.r),
    Math.round(SWEEP_HAND.y + Math.sin(a) * SWEEP_HAND.r),
    angle,
  ];
  return pose(hand, facing, step === 1);
}

/** The can's falling drops `ms` after the hit: offsets from the spout, in pixels. */
export function pourDrops(ms: number): { x: number; y: number }[] {
  if (ms < 0 || ms >= POUR_MS.pour) return [];
  return [0, 1, 2, 3].map((i) => ({
    x: (i % 2) * 2 - 1 + (i > 1 ? 1 : 0),
    y: Math.floor((ms / 24 + i * 3) % 9),
  }));
}
