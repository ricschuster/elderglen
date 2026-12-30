import effectData from "../content/meal-effects.json";
import type { Combat } from "./combat";
import { dishById } from "./dishes";
import type { Equipment } from "./equipment";
import { isObject } from "./guards";
import { splitQuality } from "./quality";
import type { Skills } from "./skills";

/**
 * Food and drink effects (`docs/design/24_processing_and_cooking.md`, "Buffs and eating"). A player
 * has one food effect and one drink effect at a time, each for 6 game hours of the day it began.
 * A dish names its effect in `src/content/dishes.json`; the effects and their numbers are in
 * `src/content/meal-effects.json`. Pure rules.
 */
export type MealSlot = "food" | "drink";

export type MealStat =
  | "tools"
  | "walk"
  | "crops"
  | "forage"
  | "fish"
  | "ore"
  | "hit"
  | "defense"
  | "health"
  | "luck";

export interface MealEffect {
  id: string;
  slot: MealSlot;
  stat: MealStat;
  value: number;
  /** Plain words for the player. */
  text: string;
}

export const MEAL_EFFECTS = effectData as MealEffect[];
export const MEAL_SLOTS: readonly MealSlot[] = ["food", "drink"];

/** How long an effect lasts, in game minutes. */
export const MEAL_MINUTES = 6 * 60;

/** An effect at work: the dish that gave it, and when it ends on the day it began. */
export interface Meal {
  dish: string;
  day: number;
  until: number;
}

/** One player's effects. Saved as it is. */
export type Meals = Partial<Record<MealSlot, Meal>>;

/** The game day and minutes since midnight (the day's clock). */
export interface MealTime {
  day: number;
  minutes: number;
}

/** The effect a food item gives, if any. */
export function effectOf(item: string): MealEffect | undefined {
  const id = dishById(splitQuality(item).base)?.effect;
  return id ? MEAL_EFFECTS.find((e) => e.id === id) : undefined;
}

/** What an item's effect says, with how long it lasts, or undefined. */
export function effectText(item: string): string | undefined {
  const e = effectOf(item);
  return e && `${e.text} Lasts ${MEAL_MINUTES / 60} hours.`;
}

/** Game minutes left in a slot, 0 when nothing is at work there. */
export function minutesLeft(
  meals: Meals,
  slot: MealSlot,
  now: MealTime,
): number {
  const m = meals[slot];
  return m && m.day === now.day ? Math.max(0, m.until - now.minutes) : 0;
}

/** True when eating this would start an effect or give one its full time back. */
export function wouldStart(meals: Meals, item: string, now: MealTime): boolean {
  const e = effectOf(item);
  if (!e) return false;
  return (
    meals[e.slot]?.dish !== splitQuality(item).base ||
    minutesLeft(meals, e.slot, now) < MEAL_MINUTES
  );
}

/** Start the item's effect, replacing what was in its slot. A food without one changes nothing. */
export function startMeal(meals: Meals, item: string, now: MealTime): void {
  const e = effectOf(item);
  if (!e) return;
  meals[e.slot] = {
    dish: splitQuality(item).base,
    day: now.day,
    until: now.minutes + MEAL_MINUTES,
  };
}

/** The values of one stat now, from the food and the drink. */
function values(meals: Meals, stat: MealStat, now: MealTime): number[] {
  return MEAL_SLOTS.flatMap((slot) => {
    if (minutesLeft(meals, slot, now) <= 0) return [];
    const e = effectOf(meals[slot]!.dish);
    return e?.stat === stat ? [e.value] : [];
  });
}

/** The sum of a stat's values: food and drink add up. 0 with neither. */
export function mealBonus(meals: Meals, stat: MealStat, now: MealTime): number {
  return values(meals, stat, now).reduce((a, b) => a + b, 0);
}

/** Walk speed, or damage, with the effects on it: each share multiplies. */
export function mealFactor(
  meals: Meals,
  stat: "walk" | "hit",
  now: MealTime,
): number {
  return values(meals, stat, now).reduce((a, v) => a * (1 + v), 1);
}

/** Energy a tool takes, with the effects on it: each share comes off what is left. */
export function toolEnergy(meals: Meals, cost: number, now: MealTime): number {
  return values(meals, "tools", now).reduce((a, v) => a * (1 - v), cost);
}

/** Bring a player's health ceiling in line with their effects. Never heals. */
export function syncMealHealth(
  p: {
    meals: Meals;
    combat: Combat;
    skills: Skills;
    equipment: Equipment;
  },
  now: MealTime,
): void {
  p.combat.healthBonus = mealBonus(p.meals, "health", now);
  p.combat.sync(p.skills, p.equipment.graceBonus());
}

/** The health a saved effect may be worth, for loading health before the clock is known. */
export function savedHealthBonus(meals: Meals): number {
  const e = meals.food && effectOf(meals.food.dish);
  return e?.stat === "health" ? e.value : 0;
}

/** Read saved effects. Anything malformed, and any older save, gives none. */
export function loadMeals(raw: unknown): Meals {
  const out: Meals = {};
  if (!isObject(raw)) return out;
  for (const slot of MEAL_SLOTS) {
    const m = raw[slot];
    if (
      isObject(m) &&
      typeof m.dish === "string" &&
      effectOf(m.dish)?.slot === slot &&
      Number.isInteger(m.day) &&
      Number.isInteger(m.until)
    )
      out[slot] = {
        dish: m.dish,
        day: m.day as number,
        until: m.until as number,
      };
  }
  return out;
}

/** A copy for saving, or undefined when there is nothing to save. */
export function saveMeals(meals: Meals): Meals | undefined {
  return meals.food || meals.drink ? structuredClone(meals) : undefined;
}
