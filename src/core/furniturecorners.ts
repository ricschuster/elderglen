import type { FurnitureStyle } from "./furniture";
import type { ShopStock } from "./shopoffers";

/**
 * The furniture corners (note 132 S2): one stand a seller, in the room of the people
 * whose catalogue it sells. The service kind names the stock; Action on the stand opens
 * the furniture shop, and the counter keeps its own service.
 */
export const FURN_STAND_STOCK: Record<string, ShopStock> = {
  "furn-stand-human": "furn-human",
  "furn-stand-elf": "furn-elf",
  "furn-stand-dwarf": "furn-dwarf",
  "furn-stand-wizard": "furn-wizard",
};

/** The stock a stand service kind opens, if it is a furniture stand. */
export const furnStandStock = (kind: string): ShopStock | undefined =>
  FURN_STAND_STOCK[kind];

/** Every furniture stand kind. */
export const FURN_STAND_KINDS: readonly string[] =
  Object.keys(FURN_STAND_STOCK);

/** The map each people's corner is on (the hours key is in shophours.ts). */
export const FURN_CORNER_MAP: Record<FurnitureStyle, string> = {
  brimmer: "sawmill",
  human: "general-store",
  elf: "healer",
  dwarf: "library",
  wizard: "hermit-tower",
};
