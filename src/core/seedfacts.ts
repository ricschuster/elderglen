import { dateOf, DAYS_PER_SEASON, SEASONS, type Season } from "./calendar";
import { cropById, type CropDef } from "./crops";
import { cropOfSeed } from "./items";

/** What a seed or a planted crop will do with the time left (note 148, "Reading the world"). */

const EPSILON = 1e-9;

/** "spring", "summer and fall", "spring, summer and fall". */
export function seasonWords(seasons: readonly Season[]): string {
  if (seasons.length >= SEASONS.length) return "every season";
  if (seasons.length < 2) return seasons.join("");
  return `${seasons.slice(0, -1).join(", ")} and ${seasons.at(-1)}`;
}

/**
 * The nights left, from `day`, that a crop outdoors keeps growing: up to the
 * last day of the last season in a row that it grows in. Infinity indoors, or
 * for a crop of every season; 0 when `day` is not one of its seasons.
 */
export function growingNights(
  def: Pick<CropDef, "seasons">,
  day: number,
  indoors = false,
): number {
  if (indoors) return Infinity;
  const { season, dayOfSeason } = dateOf(day);
  if (!def.seasons.includes(season)) return 0;
  let at = SEASONS.indexOf(season);
  let nights = DAYS_PER_SEASON - dayOfSeason;
  for (let i = 1; i < SEASONS.length; i++) {
    at = (at + 1) % SEASONS.length;
    if (!def.seasons.includes(SEASONS[at] as Season)) return nights;
    nights += DAYS_PER_SEASON;
  }
  return Infinity;
}

/** The season that ends the crop, when it has one: the first from `day` on that it does not grow in. */
export function endingSeason(
  def: Pick<CropDef, "seasons">,
  day: number,
): Season | undefined {
  const at = SEASONS.indexOf(dateOf(day).season);
  for (let i = 1; i <= SEASONS.length; i++) {
    const s = SEASONS[(at + i) % SEASONS.length] as Season;
    if (!def.seasons.includes(s)) return s;
  }
  return undefined;
}

/** Watered days until ripe, at `rate` growth a day. */
export const daysToRipe = (remaining: number, rate = 1): number =>
  Math.max(0, Math.ceil(remaining / rate - EPSILON));

export interface SeedFacts {
  /** The crop's name. */
  name: string;
  seasons: Season[];
  growDays: number;
  regrowDays?: number;
  sellPrice: number;
  /** Planted today outdoors in one of its seasons, it could no longer ripen. */
  tooLate: boolean;
  /** The words, one fact a line. */
  lines: string[];
}

/**
 * The facts of a seed (or of its crop's id) on a given day, undefined for
 * anything else. Without a day nothing is said about being too late.
 */
export function seedFacts(id: string, day?: number): SeedFacts | undefined {
  const def = cropById(cropOfSeed(id) ?? id);
  if (!def) return undefined;
  const season = day === undefined ? undefined : dateOf(day).season;
  const tooLate =
    day !== undefined &&
    def.seasons.includes(season as Season) &&
    def.growDays > growingNights(def, day);
  const lines = [
    `Grows in ${seasonWords(def.seasons)}.`,
    `Takes ${def.growDays} days.`,
    ...(def.regrowDays ? [`Then every ${def.regrowDays} days.`] : []),
    (def.yield ?? 1) > 1
      ? `Sells for ${def.sellPrice}g, ${def.yield} a harvest.`
      : `Sells for ${def.sellPrice}g.`,
    ...(tooLate ? [`Too late to plant this ${season}.`] : []),
  ];
  return {
    name: def.name,
    seasons: def.seasons,
    growDays: def.growDays,
    ...(def.regrowDays ? { regrowDays: def.regrowDays } : {}),
    sellPrice: def.sellPrice,
    tooLate,
    lines,
  };
}
