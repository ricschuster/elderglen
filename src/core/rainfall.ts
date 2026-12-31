import { hash01 } from "./ambient";
import { isRaining, type Weather } from "./weather";

/**
 * Falling rain over the outdoor view (note 161): where each drop of a fixed pool is at a time. Drops are fixed in the
 * world and wrapped round the view, so the rain does not slide with the camera. Look only and pure: no Phaser here,
 * no rule reads it. All placeholders.
 */
export const RAIN = {
  /**
   * `density` is drops per 100 by 100 world px of the region they land in, `speed` px a second, `slant` px sideways
   * per px of fall, `length` the streak's height in px.
   */
  kinds: {
    rain: { density: 11, speed: 230, slant: 0.25, length: 10 },
    storm: { density: 18, speed: 320, slant: 0.5, length: 12 },
  },
  /** How high over its landing spot a drop first shows, in px. */
  height: 90,
  /** How far one drop's speed may differ from its kind's, as a share. */
  spread: 0.12,
  splashMs: 180,
  splashFrames: 3,
  /** The share of landings that show a splash. */
  splashShare: 0.7,
  /** A short gap after a splash before the drop falls again. */
  restMs: 40,
  /** Drops land this far past the view's edges too, for a camera that moves. */
  margin: 16,
  /** The most drops the pool ever holds, however large the view. */
  maxDrops: 900,
} as const;

export type RainKind = keyof typeof RAIN.kinds;

/** What falls in this weather, if anything. */
export function rainKind(weather: Weather): RainKind | undefined {
  if (!isRaining(weather)) return undefined;
  return weather === "stormy" ? "storm" : "rain";
}

export interface RainView {
  x: number;
  y: number;
  width: number;
  height: number;
}

/** The size of the region drops land in: the view, and as far past it as a falling drop can still be seen from. */
function region(view: RainView, kind: RainKind): { w: number; h: number } {
  const lean = RAIN.kinds[kind].slant * RAIN.height;
  return {
    w: Math.ceil(view.width + lean + 2 * RAIN.margin),
    h: Math.ceil(view.height + RAIN.height + 2 * RAIN.margin),
  };
}

/** How many drops a view of this size needs. */
export function dropCount(view: RainView, kind: RainKind): number {
  const { w, h } = region(view, kind);
  const n = Math.round((RAIN.kinds[kind].density * w * h) / 10_000);
  return Math.min(RAIN.maxDrops, n);
}

export interface Drop {
  /** Where it is now, in whole world px: the lower end of a falling streak, or the landing spot. */
  x: number;
  y: number;
  /** Where it lands, or landed. */
  landX: number;
  landY: number;
  phase: "fall" | "splash" | "gone";
  /** The splash picture, 0 first. */
  frame: number;
}

export const newDrop = (): Drop => ({
  x: 0,
  y: 0,
  landX: 0,
  landY: 0,
  phase: "gone",
  frame: 0,
});

const mod = (a: number, n: number): number => ((a % n) + n) % n;

/** Drop `i` at `t` ms, written into `out` so that a frame makes nothing. */
export function dropAt(
  i: number,
  t: number,
  view: RainView,
  kind: RainKind,
  out: Drop = newDrop(),
  seed = 7,
): Drop {
  const { speed, slant } = RAIN.kinds[kind];
  const own = 1 + (hash01(seed, i, 0, 61) * 2 - 1) * RAIN.spread;
  const fall = (RAIN.height / (speed * own)) * 1000;
  const period = fall + RAIN.splashMs + RAIN.restMs;
  const time = t + hash01(seed, i, 1, 62) * period;
  const cycle = Math.floor(time / period);
  const into = time - cycle * period;

  // A new spot each cycle, fixed in the world while the wrap holds it.
  const { w, h } = region(view, kind);
  const left = Math.floor(view.x) - RAIN.margin;
  const top = Math.floor(view.y) - RAIN.margin;
  const baseX = Math.floor(hash01(seed, i, cycle, 63) * 1_000_000);
  const baseY = Math.floor(hash01(seed, i, cycle, 64) * 1_000_000);
  out.landX = left + mod(baseX - left, w);
  out.landY = top + mod(baseY - top, h);

  const rest = into < fall ? RAIN.height * (1 - into / fall) : 0;
  out.x = Math.round(out.landX - slant * rest);
  out.y = Math.round(out.landY - rest);
  out.frame = 0;
  if (into < fall) out.phase = "fall";
  else if (
    into < fall + RAIN.splashMs &&
    hash01(seed, i, cycle, 65) < RAIN.splashShare
  ) {
    out.phase = "splash";
    out.frame = Math.min(
      RAIN.splashFrames - 1,
      Math.floor(((into - fall) / RAIN.splashMs) * RAIN.splashFrames),
    );
  } else out.phase = "gone";
  return out;
}
