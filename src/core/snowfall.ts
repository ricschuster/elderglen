import { hash01 } from "./ambient";
import { fallRegion, poolCount, wrapSpot, type RainView } from "./rainfall";
import type { Weather } from "./weather";

/**
 * Falling snow over the outdoor view (note 162): where each flake of a fixed pool is at a time. It lives in the world
 * and wraps round the view as the rain does (`rainfall.ts`). Look only and pure: no Phaser here, no rule reads it.
 * All placeholders.
 */
export const SNOW = {
  /** Flakes per 100 by 100 world px of the region they land in. */
  density: 21,
  /**
   * The flakes by size in world px: `share` of the pool, `speed` of fall in px a second, `sway` the most px to each
   * side of the middle line.
   */
  sizes: [
    { size: 1, share: 0.2, speed: 14, sway: 2 },
    { size: 2, share: 0.45, speed: 19, sway: 3 },
    { size: 3, share: 0.35, speed: 25, sway: 4 },
  ],
  /** How high over its landing spot a flake first shows, in px. */
  height: 70,
  /** How far one flake's speed may differ from its size's, as a share. */
  spread: 0.2,
  /** One sway to and fro takes between these, in ms. */
  swayMs: [2200, 4200],
  /** A new flake comes into sight over this long. */
  appearMs: 400,
  /** A landed flake fades out where it lies over this long. */
  fadeMs: 700,
  /** A short gap before the flake falls again. */
  restMs: 40,
  /** Flakes land this far past the view's edges too, for their sway and a camera that moves. */
  margin: 16,
  /** The most flakes the pool ever holds, however large the view. */
  maxFlakes: 1260,
} as const;

export const snows = (weather: Weather): boolean => weather === "snowy";

const region = (view: RainView) =>
  fallRegion(view, 0, SNOW.height, SNOW.margin);

/** How many flakes a view of this size needs. */
export function flakeCount(view: RainView): number {
  const { w, h } = region(view);
  return poolCount(SNOW.density, w, h, SNOW.maxFlakes);
}

export interface Flake {
  /** Where it is now, in whole world px: its middle. */
  x: number;
  y: number;
  /** Where it lands, or landed. */
  landX: number;
  landY: number;
  /** Its size in world px, the same for flake `i` every time. */
  size: number;
  /** 0 unseen to 1 full. */
  alpha: number;
  phase: "fall" | "fade" | "gone";
}

export const newFlake = (): Flake => ({
  x: 0,
  y: 0,
  landX: 0,
  landY: 0,
  size: 1,
  alpha: 0,
  phase: "gone",
});

function sizeOf(roll: number): (typeof SNOW.sizes)[number] {
  let upTo = 0;
  for (const s of SNOW.sizes) {
    upTo += s.share;
    if (roll < upTo) return s;
  }
  return SNOW.sizes[SNOW.sizes.length - 1]!;
}

/** Flake `i` at `t` ms, written into `out` so that a frame makes nothing. */
export function flakeAt(
  i: number,
  t: number,
  view: RainView,
  out: Flake = newFlake(),
  seed = 11,
): Flake {
  const kind = sizeOf(hash01(seed, i, 0, 70));
  const own = 1 + (hash01(seed, i, 0, 71) * 2 - 1) * SNOW.spread;
  const fall = (SNOW.height / (kind.speed * own)) * 1000;
  const period = fall + SNOW.fadeMs + SNOW.restMs;
  const time = t + hash01(seed, i, 1, 72) * period;
  const cycle = Math.floor(time / period);
  const into = time - cycle * period;

  // A new spot each cycle, fixed in the world while the wrap holds it.
  const { w, h } = region(view);
  wrapSpot(
    out,
    view,
    SNOW.margin,
    w,
    h,
    hash01(seed, i, cycle, 73),
    hash01(seed, i, cycle, 74),
  );

  // The sway is measured from where it ends, so that a flake lands on its spot.
  const [quick, slow] = SNOW.swayMs;
  const swing = quick + hash01(seed, i, 2, 75) * (slow - quick);
  const turn = hash01(seed, i, 3, 76) * Math.PI * 2;
  const at = (ms: number) => Math.sin(turn + (ms / swing) * Math.PI * 2);
  const falling = into < fall;
  const rest = falling ? SNOW.height * (1 - into / fall) : 0;
  out.x = Math.round(
    out.landX + (falling ? kind.sway * (at(into) - at(fall)) : 0),
  );
  out.y = Math.round(out.landY - rest);
  out.size = kind.size;
  if (falling) {
    out.phase = "fall";
    out.alpha = Math.min(1, into / SNOW.appearMs);
  } else if (into < fall + SNOW.fadeMs) {
    out.phase = "fade";
    out.alpha = 1 - (into - fall) / SNOW.fadeMs;
  } else {
    out.phase = "gone";
    out.alpha = 0;
  }
  return out;
}
