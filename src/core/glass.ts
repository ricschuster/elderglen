import data from "../content/glass.json";
import { dateOf, weekOf, type Season } from "./calendar";
import { glassFlag, known } from "./crafting";
import { dayLuck } from "./dayluck";
import { dishById, type Dish } from "./dishes";
import type { GameState } from "./save";
import { shownNameOf } from "./villagers";
import { setFlag } from "./worldflags";

/**
 * The weather glass's tips and weekly recipe (note 146 G25, note 135). Tips come two days a week;
 * a villager's recipe shows on Sunday and once more on the Wednesday after. Both follow from the day
 * alone. The words and lists are data in `src/content/glass.json`.
 */
export const GLASS_VOICE = data.voice;

/** The words for today's luck. */
export const luckWords = (day: number) => data.luck[dayLuck(day) + 2]!;
export const GLASS_TIPS = data.tips as { text: string; seasons: Season[] }[];
export const GLASS_RECIPES = data.recipes;

/** Places in the week, Monday as 0. */
export const TIP_WEEKDAYS: readonly number[] = [1, 4];
export const RECIPE_WEEKDAY = 6;
export const REPEAT_WEEKDAY = 2;

const weekdayOf = (day: number) => (day - 1) % 7;

/** Today's tip, or undefined on a day without one. */
export function tipFor(day: number): string | undefined {
  const slot = TIP_WEEKDAYS.indexOf(weekdayOf(day));
  if (slot < 0) return undefined;
  const { season } = dateOf(day);
  const fit = GLASS_TIPS.filter((t) => t.seasons.includes(season));
  return fit[(weekOf(day) * TIP_WEEKDAYS.length + slot) % fit.length]?.text;
}

export interface Airing {
  dish: Dish;
  /** The villager's shown name. */
  teller: string;
  /** True on the midweek repeat of Sunday's recipe. */
  repeat: boolean;
}

/** The recipe in the glass today, if any. The list starts over once it ends. */
export function airingFor(day: number): Airing | undefined {
  const wd = weekdayOf(day);
  const repeat = wd === REPEAT_WEEKDAY;
  if (!repeat && wd !== RECIPE_WEEKDAY) return undefined;
  const week = weekOf(day) - (repeat ? 1 : 0);
  if (week < 0) return undefined;
  const entry = GLASS_RECIPES[week % GLASS_RECIPES.length]!;
  const dish = dishById(entry.dish);
  if (!dish) return undefined;
  return { dish, teller: shownNameOf(entry.villager) ?? "A neighbour", repeat };
}

/** True when reading the glass today would teach something new. */
export function glassTeaches(g: GameState): boolean {
  const a = airingFor(g.day.clock.day);
  return a !== undefined && !known(g, a.dish);
}

/** Read today's recipe: the dish is learned for good. Returns why not, or undefined on success. */
export function readGlassRecipe(g: GameState): string | undefined {
  const a = airingFor(g.day.clock.day);
  if (!a) return "no recipe today";
  if (known(g, a.dish)) return "recipe already known";
  setFlag(g, glassFlag(a.dish.id));
  return undefined;
}
