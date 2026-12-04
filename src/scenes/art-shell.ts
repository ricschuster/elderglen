import { roeSpeciesOf } from "../core/pondspecies";
import { PRIZE_MELON } from "../core/showing";

/**
 * Keys for the shellfish, roe and aged roe, and the Blue Ribbon Melon pictures
 * (note 99, "Fish pictures"). The pictures live in `art/items/items-fish` and
 * `items-misc` (note 115); the code painters were deleted in step 2.
 */

/** Every shellfish that has a picture. A test checks it against `pots.json`. */
export const SHELL_IDS: ReadonlySet<string> = new Set([
  "crayfish",
  "river-mussel",
  "ladle-snail",
  "marsh-clam",
  "crab",
  "reef-periwinkle",
  "spiny-shrimp",
  "pearl-lobster",
]);

export { PRIZE_MELON };
export const shellKey = (id: string) => `icon-shell-${id}`;
export const MELON_KEY = "icon-blue-ribbon-melon";
const roeKey = (id: string, aged: boolean) =>
  `icon-${aged ? "aged-roe" : "roe"}-${id}`;

/** The texture key for a roe or aged roe item, or undefined for anything else. */
export function roeIconKey(item: string): string | undefined {
  const sp = roeSpeciesOf(item);
  return sp ? roeKey(sp, item.endsWith("-aged-roe")) : undefined;
}
