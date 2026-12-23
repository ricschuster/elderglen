import voiceData from "../content/spouse-voices.json";

/**
 * What a sweetheart or spouse says, in their own voice (note 12, note 145). Every person has their
 * own lines in `src/content/spouse-voices.json`; a field somebody lacks falls back to the shared
 * one. Pure lookups with no game state, so courtship, spouse life and children can all read it.
 */

interface HeartLines {
  from: number;
  lines: string[];
}

export interface Voice {
  /** Daily lines, from a heart level up. */
  lines: HeartLines[];
  /** Daily lines on a wet day, instead. */
  rain: string[];
  /** Daily lines that join the others in winter. */
  winter: string[];
  kiss: string;
  jealousy: string;
  perk: string;
  bouquet: string;
  token: string;
  vow: string;
  after: string;
  ask: string;
  yes: string;
  notNow: string;
}

/** The fields that are one line each. */
export type Moment = Exclude<keyof Voice, "lines" | "rain" | "winter">;

const SHARED: Voice = voiceData.shared;
const PEOPLE = voiceData.people as Record<string, Partial<Voice>>;

/** Everything this person says: their own lines over the shared ones. */
export const voiceOf = (id: string): Voice => ({ ...SHARED, ...PEOPLE[id] });

/** One line for a moment, with their name filled in. */
export const momentLine = (id: string, moment: Moment, name: string): string =>
  voiceOf(id)[moment].replaceAll("{name}", name);

/** The daily line by hearts, weather and season. The same all day, and the next one tomorrow. */
export function dailyLine(
  id: string,
  hearts: number,
  day: number,
  when: { rain: boolean; winter: boolean },
): string {
  const v = voiceOf(id);
  const tier = v.lines.filter((t) => hearts >= t.from).at(-1) ?? v.lines[0]!;
  const pool = when.rain
    ? v.rain
    : when.winter
      ? [...tier.lines, ...v.winter]
      : tier.lines;
  return pool[day % pool.length]!;
}
