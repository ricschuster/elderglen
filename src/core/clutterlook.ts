import { variantHash } from "./dualgrid";

/**
 * Which picture a field stone or weed draws with in the glimpse art, and where in its
 * tile (note 119 step 10.6). Look only: the rules still see one rock or weed on one
 * whole tile, and both choices come from a stable hash of the tile, so a tile draws the
 * same picture in the same place on every load.
 */

/** Small stone pictures, boulder pictures and weed pictures, as the sheet names them. */
export const STONE_LOOKS = ["a", "b", "c", "d"] as const;
export const BOULDER_LOOKS = ["a", "b"] as const;
export const WEED_LOOKS = ["a", "b", "c", "d"] as const;
/** Twig pictures (note 119 step 11.8a), in place of the one painted placeholder. */
export const TWIG_LOOKS = ["a", "b", "c", "d"] as const;

/** Salts, so the picture and the offset of one tile do not follow each other. */
const SALT_PICK = 0x51c7;
const SALT_X = 0x0ff5;
const SALT_Y = 0x7e11;

/** The furthest a picture moves across (either way) and up from its tile's bottom centre, in pixels. */
export const OFFSET_ACROSS = 2;
export const OFFSET_UP = 2;

const pick = <T>(list: readonly T[], x: number, y: number, salt: number): T =>
  list[variantHash(x, y, SALT_PICK + salt) % list.length] as T;

/** The sheet key of the stone on a tile: a boulder picture where the map marks one. */
export function stoneLookKey(
  x: number,
  y: number,
  boulder: boolean,
  season: string,
): string {
  return boulder
    ? `rock-boulder-${season}-${pick(BOULDER_LOOKS, x, y, 1)}`
    : `rock-stone-${season}-${pick(STONE_LOOKS, x, y, 2)}`;
}

/** The sheet key of the weed on a tile. */
export function weedLookKey(x: number, y: number, season: string): string {
  return `weed-${season}-${pick(WEED_LOOKS, x, y, 3)}`;
}

/** The sheet key of the twig on a tile (step 11.8a). */
export function twigLookKey(x: number, y: number, season: string): string {
  return `twig-${season}-${pick(TWIG_LOOKS, x, y, 4)}`;
}

/** The sheet key of the farm mailbox's picture (step 11.8a), its flag up while mail waits. */
export function mailboxLookKey(flagUp: boolean, season: string): string {
  return flagUp ? `mailbox-${season}-flag` : `mailbox-${season}`;
}

/**
 * A picture's offset inside its tile, in whole pixels: across by up to
 * `OFFSET_ACROSS` either way, up by up to `OFFSET_UP` (never down, so it keeps
 * standing on its own tile).
 */
export function clutterOffset(
  x: number,
  y: number,
): { dx: number; dy: number } {
  const across = 2 * OFFSET_ACROSS + 1;
  return {
    dx: (variantHash(x, y, SALT_X) % across) - OFFSET_ACROSS,
    dy: -(variantHash(x, y, SALT_Y) % (OFFSET_UP + 1)),
  };
}

/**
 * The sheet key of a stump's picture (note 119 step 10.7): the stump a felled tree
 * leaves on its tile, or a large stump over its 2 by 2 block.
 */
export function stumpLookKey(large: boolean, season: string): string {
  return large ? `stump-large-${season}` : `stump-felled-${season}`;
}

/** The sheet key of a farm's hollow log, one picture over its 2 by 2 block. */
export function logLookKey(season: string): string {
  return `log-hollow-${season}`;
}
