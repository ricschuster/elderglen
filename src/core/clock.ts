/** Game day clock. Time is whole minutes since midnight; the day runs 06:00 to 26:00 (2am). */
export const DAY_START = 6 * 60;
export const DAY_END = 26 * 60;

export class Clock {
  day = 1;
  minutes = DAY_START;

  /** Advance by n game minutes. Returns true if the day just ended. */
  advance(n: number): boolean {
    this.minutes = Math.min(this.minutes + n, DAY_END);
    return this.minutes >= DAY_END;
  }

  /** Start the next day at the morning time. */
  nextDay(): void {
    this.day += 1;
    this.minutes = DAY_START;
  }

  /** Clock text such as "6:00 am". */
  format(): string {
    return clockText(this.minutes);
  }
}

/** Clock text such as "6:00 am" for minutes since midnight. */
export function clockText(minutes: number): string {
  const h24 = Math.floor(minutes / 60) % 24;
  const m = minutes % 60;
  const suffix = h24 >= 12 ? "pm" : "am";
  const h12 = h24 % 12 === 0 ? 12 : h24 % 12;
  return `${h12}:${String(m).padStart(2, "0")} ${suffix}`;
}

/**
 * Minutes since midnight when night falls, by season: 7 pm, 7 pm, 6 pm, 4 pm (notes 07 and 129).
 * The fade starts an hour before this (18:00, 18:00, 17:00, 15:00), as Stardew's measured curve.
 */
export const NIGHTFALL: Record<string, number> = {
  spring: 19 * 60,
  summer: 19 * 60,
  fall: 18 * 60,
  winter: 16 * 60,
};

/** Night colour at full night: red, green and blue keep this much of day (note 129, ruling 3, F wine lean).
 * The same colour a step lighter since 2026-12-27 (from 0.13, 0.09, 0.3): a player could not find the farmer, the door or
 * the furnace at ten in the evening (note 148). */
export const NIGHT_MULT: readonly [number, number, number] = [0.24, 0.18, 0.44];

/** Night colour at full night while it rains outdoors: a lighter, greyer teal (note 129, ruling 8). Placeholders. */
export const NIGHT_MULT_RAIN: readonly [number, number, number] = [
  0.27, 0.32, 0.44,
];

/** Night colour at full night indoors: a blue violet (note 131, ruling 2), less strong since 2026-12-27
 * (from 0.37, 0.1, 1): the hall and its name tags could not be read (note 148). */
export const NIGHT_MULT_INDOORS: readonly [number, number, number] = [
  0.52, 0.34, 0.88,
];

/**
 * The rainy day cast, outdoors only (note 129, ruling 9): each channel is scaled and offset,
 * out = in * scale + offset, with offset in 0..255 units (Stardew's measured rain day, placeholders).
 */
export const RAIN_CAST = {
  scale: [0.73, 0.79, 0.78],
  offset: [-29, -3, 52],
} as const;

/** The warm yellow at the centre of a light pool, red, green, blue of 255 (note 129, ruling 12, Stardew measured). */
export const POOL_WARM: readonly [number, number, number] = [250, 190, 116];

/** The light in the middle of a soft pool, of 1: a warm cream that stays warm on blue snow. */
export const SOFT_POOL: readonly [number, number, number] = [1, 0.73, 0.54];

/**
 * How strongly a soft pool (note 147 W1, A6c) covers the night's colour, 0 to 1, at a night depth.
 * A pool that is added to the night passes full light at dusk, and where pools overlap: a white or
 * cyan disc on snow. A soft pool is laid over it instead, so that any number of them ends at
 * `SOFT_POOL`. It comes in with the first half of the dusk, so it never darkens a bright room.
 */
export const softPoolAlpha = (depth: number): number =>
  Math.min(1, Math.max(0, depth * 2));

/** How much further a pool's light runs out on snow, which shows every step of it (note 147 W2b). */
export const SNOW_POOL_REACH = 1.3;

/** Minutes from the fade start to full night outdoors (Stardew, measured, note 129 ruling 4). */
export const FULL_DARK_MINUTES = 285;

/** Minutes from the fade start to full night indoors (note 131, ruling 1). */
export const INDOOR_FADE_MINUTES = 120;

/**
 * How deep the night is outdoors, 0 (day) to 1: nothing until an hour before nightfall (the
 * fade start), a smooth rise to 1 over `FULL_DARK_MINUTES`, then flat to the day's end (note 129).
 */
export function nightDepth(season: string, minutes: number): number {
  const fall = NIGHTFALL[season] ?? NIGHTFALL.spring!;
  const t = Math.min(
    Math.max((minutes - (fall - 60)) / FULL_DARK_MINUTES, 0),
    1,
  );
  return t * t * (3 - 2 * t);
}

/** The outdoor night depth from which placed lamps burn (note 129, N3; placeholder): the sky is dim by then. */
export const LAMPS_ON_DEPTH = 0.1;

/** Window patches keep this share of their strength while it rains (placeholder, N3): the day is grey. */
export const WINDOW_RAIN = 0.4;

/** Night depth from which the music turns to its night track (note 129, ruling 10; placeholder). */
export const MUSIC_NIGHT_DEPTH = 0.5;

/** Night depth where the cottage windows start to glow and where they glow fully (ruling 10; placeholders). */
export const WINDOWS_LIT_DEPTH = { from: 0.05, full: 0.3 } as const;

/** Night depth from which the pet goes in for the night (ruling 10; placeholder). */
export const PET_IN_DEPTH = 0.3;

/**
 * The first whole minute at which `nightDepth` reaches `depth` (0 to 1) in a season: the inverse
 * of the smoothstep, for callers that need a clock time (the pet's arrival cut-off).
 */
export function depthMinute(season: string, depth: number): number {
  const fall = NIGHTFALL[season] ?? NIGHTFALL.spring!;
  const d = Math.min(Math.max(depth, 0), 1);
  let lo = 0;
  let hi = 1;
  for (let i = 0; i < 40; i++) {
    const mid = (lo + hi) / 2;
    if (mid * mid * (3 - 2 * mid) < d) lo = mid;
    else hi = mid;
  }
  let m = Math.ceil(fall - 60 + hi * FULL_DARK_MINUTES - 1e-9);
  while (nightDepth(season, m) < d) m++;
  return m;
}

/** True when outdoor lamps burn: the night is `LAMPS_ON_DEPTH` deep. */
export const lampsLit = (season: string, minutes: number): boolean =>
  nightDepth(season, minutes) >= LAMPS_ON_DEPTH;

/**
 * How deep the night is inside a room: 0 until the outdoor fade starts, a straight rise to 1
 * two hours later, then flat (note 131, ruling 1).
 */
export function darknessIndoors(season: string, minutes: number): number {
  const fall = NIGHTFALL[season] ?? NIGHTFALL.spring!;
  return Math.min(
    Math.max((minutes - (fall - 60)) / INDOOR_FADE_MINUTES, 0),
    1,
  );
}

/** How strong a window's day patch on the floor is: full by day, gone at full indoor night (note 131, ruling 4). */
export function windowLight(season: string, minutes: number): number {
  return 1 - darknessIndoors(season, minutes);
}

/** The per-channel multiplier (red, green, blue) for a night depth: `1 - d * (1 - m)`. */
export function nightTint(
  depth: number,
  mult: readonly [number, number, number] = NIGHT_MULT,
): [number, number, number] {
  const d = Math.min(Math.max(depth, 0), 1);
  return [1 - d * (1 - mult[0]), 1 - d * (1 - mult[1]), 1 - d * (1 - mult[2])];
}

/** The night colour multiplier for a depth: rain colour while it rains outdoors, else the clear one. */
export function outdoorNightTint(
  depth: number,
  raining: boolean,
): [number, number, number] {
  return nightTint(depth, raining ? NIGHT_MULT_RAIN : NIGHT_MULT);
}

/**
 * The rain cast as two full-view layers: a multiply colour and an additive colour (0..255 each).
 * Scale and offset are not a plain multiply, so the negative offsets (red, green) are folded into
 * the multiply as if at mid brightness (about 0.6 of full), and only the positive blue offset is added.
 */
export function rainLayers(): {
  mul: [number, number, number];
  add: [number, number, number];
} {
  const mid = 0.6 * 255;
  const mul = RAIN_CAST.scale.map((s, i) => {
    const o = RAIN_CAST.offset[i]!;
    return Math.min(Math.max(s + Math.min(o, 0) / mid, 0), 1);
  }) as [number, number, number];
  const add = RAIN_CAST.offset.map((o) => Math.max(o, 0)) as [
    number,
    number,
    number,
  ];
  return { mul, add };
}
