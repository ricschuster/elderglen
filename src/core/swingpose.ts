/**
 * The farmer's tool use poses (note 146 G2): one table of hand spots, tool angles and times, and
 * the pure function that picks the pose. Free of Phaser; `src/scenes/toolswing.ts` draws it.
 *
 * The rule acts on the press. A sweep, a pour and a cast show at once; a chop first shows the tool
 * up and on its way down for `CHOP_MS.wind`, too short to feel late, so one press reads as a blow and
 * not a poke. After a short rest the tool goes back up only while Use is held.
 *
 * Spots are in the 16 by 36 body cell: x from its left edge, y from the shirt's top row, so every
 * body fits. Angles are degrees on screen, clockwise, 0 pointing right. The left side is the right
 * side mirrored by the drawer (`flip`).
 */
import type { BodyDir } from "./body";
import { swingArc } from "./swingfx";
import type { WeaponFamily } from "./combat";

export type SwingKind = "chop" | "sweep" | "club" | "pour" | "rod" | "sling";
type Side = Exclude<BodyDir, "left">;

export interface SwingPose {
  /** The hand's spot: cell x, and y from the shirt's top row. */
  hand: readonly [number, number];
  /** Where the tool points. */
  angle: number;
  /** The upper body sinks one pixel (the hit). */
  dip: boolean;
  /** Drawn mirrored (the left side). */
  flip: boolean;
  /** The tool is behind the body (facing away). */
  behind: boolean;
}

type Key = readonly [x: number, y: number, angle: number];

/** Hoe, axe and pickaxe. `rest` follows the strike; `mid` and `up` lead to the next one. */
export const CHOP: Record<Side, Record<"hit" | "rest" | "mid" | "up", Key>> = {
  right: {
    hit: [13, 4, 30],
    rest: [13, 5, 30],
    mid: [14, -1, -45],
    up: [13, -6, -105],
  },
  down: {
    hit: [5, 5, 90],
    rest: [5, 6, 90],
    mid: [2, -1, -105],
    up: [1, -7, -90],
  },
  up: {
    hit: [14, 2, -35],
    rest: [14, 3, -35],
    mid: [14, -3, -65],
    up: [14, -7, -90],
  },
};
/** End of each chop phase in ms. Raise and hit show even while walking. */
export const CHOP_MS = { up: 35, wind: 70, hit: 200, rest: 320, mid: 380 };

/** A pour or cast still shows this long when the farmer walks off. */
const WALK_MS = 120;

/** The watering can: tilted while it pours, then level. */
export const POUR: Record<Side, Record<"pour" | "level", Key>> = {
  right: { pour: [12, 3, 35], level: [12, 4, 0] },
  down: { pour: [4, 4, 35], level: [4, 4, 0] },
  up: { pour: [13, 2, 20], level: [13, 3, 0] },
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
  dip,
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
    const k = CHOP[side];
    if (ms < CHOP_MS.wind) return pose(ms < CHOP_MS.up ? k.up : k.mid, facing);
    if (ms < CHOP_MS.hit) return pose(k.hit, facing, true);
    if (moving) return undefined;
    if (ms < CHOP_MS.rest) return pose(k.rest, facing);
    if (!again) return undefined;
    return pose(ms < CHOP_MS.mid ? k.mid : k.up, facing);
  }
  if (kind === "pour") {
    const k = POUR[side];
    if (ms < (moving ? WALK_MS : POUR_MS.pour))
      return pose(k.pour, facing, ms < WALK_MS);
    return !moving && ms < POUR_MS.level ? pose(k.level, facing) : undefined;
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
