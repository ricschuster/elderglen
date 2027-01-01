/**
 * The heart ribbons (note 143): each is worn as the Parade Ribbon's picture in
 * the ribbon's own colour (note 170), and has its own icon in `art/items/items-ribbons`.
 */
import hats from "../content/hats.json";

/** Only hats: the kelp ribbon is a fish and the faded ribbon an artifact. */
const HAT_IDS: ReadonlySet<string> = new Set(hats.map((h) => h.id));

/** A ribbon given at 10 hearts, not the other hats (the Parade Ribbon is a hat of its own). */
export const isGiftRibbon = (hatId: string) =>
  hatId.endsWith("-ribbon") && hatId !== "parade-ribbon" && HAT_IDS.has(hatId);
