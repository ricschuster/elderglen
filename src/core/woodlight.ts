import type { Season } from "./calendar";
import { depthMinute, nightDepth, nightTint, outdoorNightTint } from "./clock";
import type { SunShaftName } from "./scenery";

/**
 * The light under the crowns of the Secret Woods (note 147, ruling 7 and M6): a dim green cast by
 * day and a few shafts of sun. Look only and pure: no Phaser here, no rule reads it.
 */
type Rgb = readonly [number, number, number];

/** What the day's picture is multiplied by, red, green and blue, by map and season. */
const DIM: Readonly<Record<string, Readonly<Record<Season, Rgb>>>> = {
  "secret-woods": {
    spring: [0.8, 0.92, 0.84],
    summer: [0.74, 0.89, 0.79],
    fall: [0.86, 0.84, 0.78],
    winter: [0.84, 0.9, 0.97],
  },
};

/**
 * The dark the wood keeps at full night: lighter and greener than elsewhere. Its ground and
 * its crowns are the darkest in the valley, and a player must see themselves and a creature (R6).
 */
export const WOOD_NIGHT: Rgb = [0.4, 0.42, 0.57];

/** The same in rain, whose own cast darkens it once more. */
export const WOOD_NIGHT_RAIN: Rgb = [0.52, 0.54, 0.57];

/** Whether a map lies under the old wood's crowns, with a light of its own. */
const isDeepWood = (mapId: string): boolean => DIM[mapId] !== undefined;

/** The night colour of a map out of doors: the wood's own, else the valley's. */
export const nightTintOn = (
  mapId: string,
  depth: number,
  raining: boolean,
): [number, number, number] =>
  isDeepWood(mapId)
    ? nightTint(depth, raining ? WOOD_NIGHT_RAIN : WOOD_NIGHT)
    : outdoorNightTint(depth, raining);

/** How much of the dim stays on a rainy day, which has a grey cast of its own (note 129). */
const DIM_IN_RAIN = 0.55;

/** A shaft of sun: the tile its pool of light lies on. */
export interface Shaft {
  art: SunShaftName;
  x: number;
  y: number;
}

/** The shafts of each map, in tiles; the middle of the pool of light. */
export const SHAFTS: Readonly<Record<string, readonly Shaft[]>> = {
  "secret-woods": [
    // The spirit's stone.
    { art: "sun-shafts-a", x: 23, y: 14.6 },
    // Before the hollow elder, by the way in.
    { art: "sun-shafts-b", x: 39, y: 11.6 },
    // The fallen giant's roots.
    { art: "sun-shafts-b", x: 12, y: 17 },
    // The arch, and the great oak's floor.
    { art: "sun-shafts-b", x: 38, y: 26.6 },
    { art: "sun-shafts-a", x: 14, y: 32 },
  ],
};

export const SHAFT_TIMES = {
  /** Minutes at which the first light comes through, and how long it takes to come and go. */
  from: 420,
  fade: 60,
  /** Snow is bright already, so winter takes less. */
  winter: 0.45,
} as const;

/** The cast over a map's day, or undefined where there is none: full by day, gone at night. */
export function woodDim(
  mapId: string,
  season: Season,
  minutes: number,
  raining: boolean,
): [number, number, number] | undefined {
  const dim = DIM[mapId]?.[season];
  if (!dim) return undefined;
  // The night has its own colour and must not turn darker here than elsewhere.
  const power = (1 - nightDepth(season, minutes)) * (raining ? DIM_IN_RAIN : 1);
  if (power <= 0) return undefined;
  return dim.map((v) => 1 - (1 - v) * power) as [number, number, number];
}

/** How strong the sun shafts are, 0 to 1: dry days only, gone when the sky starts to darken. */
export function shaftPower(
  season: Season,
  minutes: number,
  dry: boolean,
): number {
  if (!dry) return 0;
  const { from, fade, winter } = SHAFT_TIMES;
  const end = depthMinute(season, 0.001);
  const ramp = Math.min((minutes - from) / fade, (end - minutes) / fade, 1);
  return Math.max(0, ramp) * (season === "winter" ? winter : 1);
}

/** A slow breath of one shaft, as leaves move over it: 0.8 to 1, each in its own time. */
export const shaftBreath = (index: number, ms: number): number =>
  0.9 + 0.1 * Math.sin((ms / (5200 + index * 700)) * Math.PI * 2 + index * 2.1);
