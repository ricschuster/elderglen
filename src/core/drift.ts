import { hash01, windDir } from "./ambient";
import type { Season } from "./calendar";
import { fallRegion, poolCount, wrapSpot, type RainView } from "./rainfall";
import type { Weather } from "./weather";

/**
 * Petals and leaves on a windy day (note 166): where each piece of a fixed pool is at a time. They live in the world
 * and wrap round the view as the rain does (`rainfall.ts`), and fly the day's way (`windDir`). Look only and pure: no
 * Phaser here, no rule reads it. All placeholders.
 */
export const DRIFT = {
  /** Pieces per 100 by 100 world px of the region they cross: a scatter, never a curtain. */
  density: 3.4,
  /** Downwind, in px a second. */
  speed: [42, 70],
  /** One flight from coming into sight to landing or fading, in ms. */
  flightMs: [2600, 4600],
  /** How high over its spot a piece starts, in px. */
  height: [14, 60],
  /** The share that come down to the ground and lie a moment; the rest fade in the air. */
  landShare: 0.3,
  lieMs: 1400,
  /** A dip and a lift: the most px, and the time of one, in ms. */
  bob: 6,
  bobMs: [1100, 2100],
  /** One picture of a turn, in ms. */
  turnMs: [120, 240],
  /** The most px a gust pushes a piece on, and lifts it. */
  push: 14,
  lift: 6,
  appearMs: 350,
  fadeMs: 500,
  restMs: 40,
  margin: 16,
  maxPieces: 240,
  /** Colors and turning pictures of each kind. */
  colors: 3,
  frames: 4,
} as const;

export type DriftKind = "petal" | "leaf";

/** What flies in this weather and season, if anything: nothing in summer (debug only) or winter. */
export function driftKind(
  weather: Weather,
  season: Season,
): DriftKind | undefined {
  if (weather !== "windy") return undefined;
  if (season === "spring") return "petal";
  return season === "fall" ? "leaf" : undefined;
}

const [, TOP_SPEED] = DRIFT.speed;
/** The farthest a piece gets downwind in a flight. */
const REACH = Math.ceil((TOP_SPEED * DRIFT.flightMs[1]) / 1000);
const HIGH = DRIFT.height[1];

/** The region the flights end in: the view, and downwind of it as far as one flies. */
function region(view: RainView, dir: 1 | -1) {
  const size = fallRegion(view, REACH, HIGH, DRIFT.margin);
  return {
    ...size,
    view: dir === 1 ? view : { ...view, x: view.x - REACH },
  };
}

/** How many pieces a view of this size needs. */
export function pieceCount(view: RainView): number {
  const { w, h } = region(view, 1);
  return poolCount(DRIFT.density, w, h, DRIFT.maxPieces);
}

export interface Piece {
  /** Where it is now, in whole world px. */
  x: number;
  y: number;
  /** Where its flight ends. */
  landX: number;
  landY: number;
  /** The same for piece `i` every time. */
  color: number;
  /** The picture of its turn; it keeps one while it lies. */
  frame: number;
  /** 0 unseen to 1 full. */
  alpha: number;
  phase: "fly" | "lie" | "gone";
}

export const newPiece = (): Piece => ({
  x: 0,
  y: 0,
  landX: 0,
  landY: 0,
  color: 0,
  frame: 0,
  alpha: 0,
  phase: "gone",
});

const between = (r: readonly [number, number], roll: number): number =>
  r[0] + (r[1] - r[0]) * roll;

/** The color of piece `i`. */
export const pieceColor = (i: number, seed = 13): number =>
  Math.floor(hash01(seed, i, 0, 80) * DRIFT.colors);

/**
 * Piece `i` at `t` ms on `day`, written into `out` so that a frame makes nothing. `gust` is the wind's strength at a
 * spot (`WindField.strength`, signed by its way): it pushes the piece on and lifts it.
 */
export function pieceAt(
  i: number,
  t: number,
  view: RainView,
  day: number,
  gust?: (t: number, x: number, y: number) => number,
  out: Piece = newPiece(),
  seed = 13,
): Piece {
  const dir = windDir(day);
  const flight = between(DRIFT.flightMs, hash01(seed, i, 0, 81));
  const speed = between(DRIFT.speed, hash01(seed, i, 0, 82));
  const lands = hash01(seed, i, 0, 83) < DRIFT.landShare;
  const after = lands ? DRIFT.lieMs + DRIFT.fadeMs : 0;
  const period = flight + after + DRIFT.restMs;
  const time = t + hash01(seed, i, 1, 84) * period;
  const cycle = Math.floor(time / period);
  const into = time - cycle * period;

  // A new path each cycle, fixed in the world while the wrap holds it.
  const r = region(view, dir);
  wrapSpot(
    out,
    r.view,
    DRIFT.margin,
    r.w,
    r.h,
    hash01(seed, i, cycle, 85),
    hash01(seed, i, cycle, 86),
  );

  const flying = into < flight;
  const u = flying ? into / flight : 1;
  const left = 1 - u;
  // Comes down late, so that it lands softly; one that stays up keeps some height.
  const high = between(DRIFT.height, hash01(seed, i, cycle, 87));
  const floor = lands ? 0 : high * 0.5;
  const bobMs = between(DRIFT.bobMs, hash01(seed, i, 2, 88));
  const bob =
    DRIFT.bob *
    Math.sin((into / bobMs + hash01(seed, i, 3, 89)) * Math.PI * 2) *
    (lands ? Math.min(1, left * 3) : 1);
  let x = out.landX - dir * speed * ((flight * left) / 1000);
  let y = out.landY - floor - (high - floor) * (1 - u * u) + bob;
  if (flying && gust) {
    const s = gust(t, x, y);
    // A piece about to land settles out of the gust.
    const hold = lands ? Math.min(1, left * 3) : 1;
    x += s * DRIFT.push * hold;
    y -= Math.abs(s) * DRIFT.lift * hold;
  }
  out.x = Math.round(x);
  out.y = Math.round(y);
  out.color = pieceColor(i, seed);

  const turn = between(DRIFT.turnMs, hash01(seed, i, 4, 90));
  out.frame = Math.floor(Math.min(into, flight) / turn) % DRIFT.frames;
  const appear = Math.min(1, into / DRIFT.appearMs);
  if (flying) {
    out.phase = "fly";
    out.alpha = lands
      ? appear
      : Math.min(appear, (flight - into) / DRIFT.fadeMs);
  } else if (lands && into < flight + after) {
    out.phase = "lie";
    out.frame = 0;
    out.alpha = Math.min(1, (flight + after - into) / DRIFT.fadeMs);
  } else {
    out.phase = "gone";
    out.alpha = 0;
  }
  return out;
}
