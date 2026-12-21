import type { Season } from "./calendar";
import { MAX_FRUIT } from "./fruittrees";
import type { TouchKind } from "./touchmotion";

/**
 * The drawn fruit trees and tea bush (note 115 PT1, FT1 to FT7 and TB1; package TS1). Which
 * sheet key draws each, and where each fruit hangs on the 48 by 80 tree picture. Pure: no
 * Phaser here. Sheets: `art/trees/fruit-trees-spring` and `art/objects/fruit-tea-spring`.
 */

/** Where each species' fruits hang: the top left of the fruit in the grown picture, in order. */
export const FRUIT_SPOTS: Record<
  string,
  readonly (readonly [number, number])[]
> = {
  apple: [
    [31, 18],
    [7, 20],
    [19, 35],
  ],
  apricot: [
    [32, 26],
    [4, 26],
    [14, 7],
  ],
  cherry: [
    [30, 26],
    [19, 8],
    [19, 39],
  ],
  orange: [
    [16, 9],
    [33, 22],
    [10, 26],
  ],
  peach: [
    [24, 15],
    [5, 27],
    [36, 36],
  ],
  pomegranate: [
    [18, 21],
    [32, 45],
    [9, 42],
  ],
};

/** The top left spots of the first `fruit` fruits (at most MAX_FRUIT) of a species. */
export function fruitSpots(
  id: string,
  fruit: number,
): readonly (readonly [number, number])[] {
  return (FRUIT_SPOTS[id] ?? []).slice(0, Math.min(fruit, MAX_FRUIT));
}

/**
 * The sheet key of a grown fruit tree in a season. The orange's summer picture has its
 * blossom baked in, and the fruit view keeps the plain crown (note 115 FT4), so an orange
 * with fruit in summer takes the plain key.
 */
export function fruitTreeGrownKey(
  id: string,
  season: Season,
  fruit: number,
): string {
  if (id === "orange" && season === "summer" && fruit > 0)
    return "tree-fruit-orange-plain-summer";
  return `tree-fruit-${id}-grown-${season}`;
}

/**
 * The sheet key of a young fruit tree at a growth stage 0 to 3 (package YT8). One look all
 * year, so the key follows the season only because every season's sheet holds the picture.
 */
export const fruitTreeYoungKey = (
  id: string,
  stage: number,
  season: Season,
): string =>
  `tree-fruit-${id}-young-${Math.max(0, Math.min(stage, 3))}-${season}`;

/** The sheet key of one fruit hanging on a grown tree. */
export const fruitOnKey = (id: string, season: Season): string =>
  `fruit-on-${id}-${season}`;

/** The sheet key of a tea bush at a growth stage (0 to 2); a grown bush with leaves to pick is `bearing`. */
export function teaBushKey(
  stage: number,
  leaves: number,
  season: Season,
): string {
  const look =
    stage >= 2 && leaves > 0 ? "bearing" : String(Math.min(stage, 2));
  return `tea-bush-${look}-${season}`;
}

/**
 * The lowest row of leaves of each species' grown tree picture (summer art): the bend of
 * the wind's sway runs down to it, and it and the trunk under it stay put.
 */
export const FRUIT_SWAY_ROW: Readonly<Record<string, number>> = {
  apple: 46,
  apricot: 44,
  cherry: 51,
  orange: 46,
  peach: 53,
  pomegranate: 65,
};

/** How a drawn fruit tree sways in a gust. */
export interface FruitSway {
  kind: TouchKind;
  /** The bend's still bottom row; without it the kind's own share of the picture. */
  row?: number;
}

/**
 * The sway of a species at a growth stage (0 to 4), as the wild trees' (note 119 steps
 * 11.7b and 12.9): a young tree from the sprout on as a bush, a grown tree as a tree,
 * bent over its cut row. A species without a cut row stays still when grown.
 */
export function fruitSway(id: string, stage: number): FruitSway | undefined {
  if (stage < 4) return { kind: "bush" };
  const row = FRUIT_SWAY_ROW[id];
  return row === undefined ? undefined : { kind: "tree", row };
}
