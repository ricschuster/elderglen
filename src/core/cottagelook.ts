import { hash01 } from "./ambient";
import { WINDOWS_LIT_DEPTH } from "./clock";

/**
 * Cottage details (note 119 step 12.15, look only): the chimney's smoke and the lit
 * windows at dusk. Pure rules, free of Phaser and the DOM, seeded and a function of a clock
 * in ms (smoke) or of the dusk's darkness (windows). Every offset is in whole pixels and
 * nothing turns.
 */

const TAU = Math.PI * 2;

/**
 * Placeholder numbers. A puff rises `rise` px over `riseMs`, growing through three
 * pictures and fading out; `puffs` are in the air at once, spread evenly through the
 * cycle. A gust blows a puff `wind` px at most (more the higher it is). The fire is lit
 * at the day's first minute and burns until midnight (`hours`), with `fadeMin` minutes
 * for the smoke to thin in and out.
 */
export const SMOKE = {
  puffs: 5,
  riseMs: 4200,
  rise: 30,
  wind: 7,
  maxAlpha: 0.75,
  hours: [6 * 60, 24 * 60] as const,
  fadeMin: 30,
} as const;

/** One puff, offset from the chimney's top middle (whole px; y goes up as it rises). */
export interface SmokePuff {
  x: number;
  y: number;
  /** The picture: 0 small, 1 medium, 2 large. */
  frame: 0 | 1 | 2;
  /** 0 to `SMOKE.maxAlpha`. */
  alpha: number;
}

/**
 * How much the chimney smokes at clock minute `minutes`: 0 before 06:00 and from midnight,
 * thinning in over the first and out over the last `fadeMin` minutes, so the puffs fade
 * instead of vanishing.
 */
export function smokeAmount(minutes: number): number {
  const [from, to] = SMOKE.hours;
  if (minutes < from || minutes >= to) return 0;
  const edge = Math.min(minutes - from + 1, to - minutes);
  return Math.min(edge / SMOKE.fadeMin, 1);
}

/**
 * Puff `index` at `t` ms. `gust` is the wind's signed strength at the chimney (-1 to 1,
 * `WindField.strength`; 0 in the calm): a puff in a gust drifts the gust's way, further
 * the higher it has climbed. Each puff has its own small wobble, new every cycle.
 */
export function smokePuff(
  seed: number,
  index: number,
  t: number,
  gust = 0,
): SmokePuff {
  const offset = (index * SMOKE.riseMs) / SMOKE.puffs;
  const clock = t + offset;
  const cycle = Math.floor(clock / SMOKE.riseMs);
  const u = (clock - cycle * SMOKE.riseMs) / SMOKE.riseMs;
  const lean = (hash01(seed, index, cycle) - 0.5) * 2;
  const phase = hash01(seed, index, cycle, 1);
  const wobble = Math.sin(TAU * (u * 1.1 + phase)) * 1.5;
  const x = Math.round(lean + wobble + gust * SMOKE.wind * u);
  const y = -Math.round(SMOKE.rise * u);
  const frame = u < 0.3 ? 0 : u < 0.62 ? 1 : 2;
  // In quickly, then a long fade: part see-through the whole way.
  const alpha = SMOKE.maxAlpha * Math.min(u / 0.12, 1) * (1 - u);
  return { x: x === 0 ? 0 : x, y: y === 0 ? 0 : y, frame, alpha };
}

/** Where a window's lit panes are, and the glow's steps, in the cottage picture's pixels. */
export const WINDOW_GLOW = {
  /** Night depth (`WINDOWS_LIT_DEPTH` in `clock.ts`) at which the panes start to glow. */
  from: WINDOWS_LIT_DEPTH.from,
  /** Night depth at which they glow fully. */
  full: WINDOWS_LIT_DEPTH.full,
  /** The glow is set in steps of 1 over this many, so a frame sets it only when it moves. */
  steps: 16,
} as const;

/**
 * How lit the cottage windows are for the outdoor darkness (0 day to 1 night): 0 in
 * daylight, rising from `from` to `full`, in whole steps of 1/`steps`.
 */
export function windowGlow(dark: number): number {
  const g = (dark - WINDOW_GLOW.from) / (WINDOW_GLOW.full - WINDOW_GLOW.from);
  const clamped = Math.min(Math.max(g, 0), 1);
  return Math.round(clamped * WINDOW_GLOW.steps) / WINDOW_GLOW.steps;
}
