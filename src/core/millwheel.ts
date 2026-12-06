/**
 * The sawmill's water wheel (note 126, WH1): the loop's timing and keys. Pure, no Phaser.
 * The wheel is eight pictures, one paddle pitch of turn, that loop; the scene shows the one
 * this module names for the time. The sheet is `art/buildings/mill-wheel-<season>`.
 */
import { glimpseKey } from "./artseason";
import type { Season } from "./calendar";

/** The map region the wheel stands in (a 3 by 3 tile box in the river). */
export const WHEEL_REGION = "mill-wheel";
/** Pictures in the loop. */
export const WHEEL_FRAMES = 8;
/** A calm turn: about one paddle a second. */
export const WHEEL_FPS = 7;

/** The loop's frame (0 to 7) at `nowMs`. */
export function wheelFrame(
  nowMs: number,
  frames = WHEEL_FRAMES,
  fps = WHEEL_FPS,
): number {
  const n = Math.floor((Math.max(0, nowMs) / 1000) * fps);
  return n % frames;
}

/** The sheet key of frame `frame` in `season` (winter has its own icicled pictures). */
export function wheelKey(frame: number, season: Season): string {
  return glimpseKey(`mill-wheel-spring-${frame}`, season);
}
