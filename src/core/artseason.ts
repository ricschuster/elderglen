/**
 * Which seasons the glimpse art draws in (note 119 step 12.11, note 120 package 2): all
 * four, spring on the `home` palette variant and summer, fall and winter as the spring
 * pictures recoloured on `home-summer`, `home-fall` and `home-winter` (ADR 0019, seasons
 * as variants). The sheets' keys carry
 * the season (`ground-grass-spring-full`, `ground-grass-summer-full`), so code that names
 * a spring key maps it to the season's with `glimpseKey`. Pure, no Phaser.
 */
import type { Season } from "./calendar";

/** The seasons that have glimpse art sheets. */
export const GLIMPSE_SEASONS: readonly Season[] = [
  "spring",
  "summer",
  "fall",
  "winter",
];

/** Whether the glimpse art draws in `season` (its sheets exist for it). */
export function hasGlimpseArt(season: Season): boolean {
  return GLIMPSE_SEASONS.includes(season);
}

const cache = new Map<string, string>();

/**
 * A spring sheet key or key prefix as the key of `season`'s sheet: the first `spring`
 * word (between hyphens or at an end) becomes the season. Spring keys come back as they
 * are; a key without the word is unchanged.
 */
export function glimpseKey(springKey: string, season: Season): string {
  if (season === "spring") return springKey;
  const id = season + "|" + springKey;
  let out = cache.get(id);
  if (out === undefined) {
    out = springKey.replace(/(^|-)spring(?=-|$)/, `$1${season}`);
    cache.set(id, out);
  }
  return out;
}

/** `glimpseKey` over a list. */
export function glimpseKeys(keys: readonly string[], season: Season): string[] {
  return keys.map((k) => glimpseKey(k, season));
}

/** `glimpseKey` over the values of a record of keys or key prefixes. */
export function glimpseSheets<T extends Record<string, string>>(
  sheets: T,
  season: Season,
): { [K in keyof T]: string } {
  const out = {} as { [K in keyof T]: string };
  for (const k of Object.keys(sheets) as (keyof T)[])
    out[k] = glimpseKey(sheets[k]!, season);
  return out;
}

/**
 * Whether snow covers all the ground in `season` (note 120 ruling 4, package 31): in
 * winter the path and the untilled field earth lie under the same snow as the lawn, so
 * the ground is laid as grass pieces over them and no path edging or rim is drawn.
 * Tilled soil, drawn live on top, still shows.
 */
export function snowCoversGround(season: Season): boolean {
  return season === "winter";
}
