import { dateOf, dateText, WEEKDAYS } from "./calendar";
import { festivalToday } from "./festivals";
import { isBirthday } from "./friendship";
import { shownName, VILLAGERS } from "./villagers";
import type { Weather } from "./weather";

/** Pure parts of the clock panel and the energy and health bars (note 102). */

export type WeatherIcon = "sun" | "rain" | "storm" | "snow" | "wind";
export type EventIcon = "festival" | "birthday";

/** The picture for today's weather. */
export function weatherIcon(w: Weather): WeatherIcon {
  switch (w) {
    case "rainy":
      return "rain";
    case "stormy":
      return "storm";
    case "snowy":
      return "snow";
    case "windy":
      return "wind";
    default:
      return "sun";
  }
}

/** A festival beats a birthday; nothing on an ordinary day. */
export function eventIcon(day: number): EventIcon | undefined {
  if (festivalToday(day)) return "festival";
  if (VILLAGERS.some((v) => isBirthday(v.id, day))) return "birthday";
  return undefined;
}

/** The date and time lines of the panel. */
export function clockLines(
  day: number,
  time: string,
): { date: string; time: string } {
  return { date: dateText(day), time };
}

/** The date for the panel's date box, such as "Wed. 17": the season shows as an icon. */
export function shortDate(day: number): string {
  return `${WEEKDAYS[(day - 1) % WEEKDAYS.length]}. ${dateOf(day).dayOfSeason}`;
}

/** Gold with a unit, for its own box. */
export const goldText = (n: number): string => `${Math.floor(n)}g`;

/** How full a bar is, from 0 to 1. A zero or bad maximum reads as empty. */
export function barFraction(current: number, max: number): number {
  if (!(max > 0)) return 0;
  return Math.min(1, Math.max(0, current / max));
}

/** Green when full, fading through amber to red when empty, as 0xRRGGBB. */
export function barColour(fraction: number): number {
  const f = Math.min(1, Math.max(0, fraction));
  const green = 0x4cc04c;
  const amber = 0xe0c040;
  const red = 0xd04040;
  const [from, to, t] =
    f >= 0.5 ? [amber, green, (f - 0.5) * 2] : [red, amber, f * 2];
  let out = 0;
  for (const shift of [16, 8, 0]) {
    const a = (from >> shift) & 0xff;
    const b = (to >> shift) & 0xff;
    out |= Math.round(a + (b - a) * t) << shift;
  }
  return out;
}

/** Health shows where it can be lost, or while it is below full. */
export const healthBarShown = (
  canBeHurt: boolean,
  current: number,
  max: number,
): boolean => canBeHurt || current < max;

/** Exact text for a hover or a tap. */
export const barLabel = (name: string, current: number, max: number): string =>
  `${name} ${Math.ceil(current)}/${max}`;

/** Game time left on an effect, such as "5:40". */
export const timeLeftText = (minutes: number): string =>
  `${Math.floor(minutes / 60)}:${String(Math.floor(minutes % 60)).padStart(2, "0")}`;

/** The words of an effect's badge, on hover or a tap. */
export function effectWords(
  dish: string,
  effect: string,
  minutes: number,
): string {
  const h = Math.floor(minutes / 60);
  const m = Math.floor(minutes % 60);
  const left = [h ? `${h} h` : "", m ? `${m} min` : ""].filter(Boolean);
  return `${dish}: ${effect}\n${left.join(" ")} left.`;
}

/**
 * Where the bars sit. Normally flush right at the bottom; with the stick
 * scheme the use and action buttons own the right end, so the bars step left
 * of them.
 */
export function barsInset(stick: boolean, buttonRadius: number): number {
  return stick ? buttonRadius * 2 + 16 : 0;
}

const WEATHER_WORDS: Record<WeatherIcon, string> = {
  sun: "Clear sky",
  rain: "Rain",
  storm: "Storm",
  snow: "Snow",
  wind: "Windy",
};

/** The pictures on the clock panel. */
export type PanelIcon = "weather" | "season" | "event";

/** What a picture on the clock panel says it is, on hover or a tap (note 148). */
export function iconWords(icon: PanelIcon, day: number, w: Weather): string {
  if (icon === "weather") return WEATHER_WORDS[weatherIcon(w)];
  if (icon === "season") {
    const s = dateOf(day).season;
    return s[0]!.toUpperCase() + s.slice(1);
  }
  const festival = festivalToday(day);
  if (festival) return festival.name;
  const who = VILLAGERS.filter((v) => isBirthday(v.id, day)).map(shownName);
  return who.length ? `Birthday: ${who.join(", ")}` : "";
}
