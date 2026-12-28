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
/** Tall grass pictures (note 120 W2). */
export const GRASS_LOOKS = ["a", "b", "c"] as const;
/** How many ways each of them stands (note 150): 1 or 2 pixels to a side, up to 2 up, some mirrored. */
export const GRASS_STANCES = 8;
/** Twig pictures (note 119 step 11.8a), in place of the one painted placeholder. */
export const TWIG_LOOKS = ["a", "b", "c", "d"] as const;

/** Pebble cluster pictures (step 12.13), more looks of a small stone. */
export const PEBBLE_LOOKS = ["pebbles-a", "pebbles-b", "pebbles-c"] as const;
/** Fallen branch pictures (step 12.13), more looks of a twig. */
export const BRANCH_LOOKS = ["branch-a", "branch-b", "branch-c"] as const;

/** Share of small stones drawn as a pebble cluster: in the open, and among many stones (in sixtieths). */
export const PEBBLE_SHARE = { open: 12, crowded: 21 } as const;
/** Share of twigs drawn as a fallen branch: in the open, and near trees (in sixtieths). */
export const BRANCH_SHARE = { open: 18, wooded: 27 } as const;

/** Salts, so the picture and the offset of one tile do not follow each other. */
const SALT_PICK = 0x51c7;
const SALT_X = 0x0ff5;
const SALT_Y = 0x7e11;
const SALT_MIX = 0x3a9d;
const SALT_GRASS = 0x62b5;

/** The furthest a picture moves across (either way) and up from its tile's bottom centre, in pixels. */
export const OFFSET_ACROSS = 2;
export const OFFSET_UP = 2;

const pick = <T>(list: readonly T[], x: number, y: number, salt: number): T =>
  list[variantHash(x, y, SALT_PICK + salt) % list.length] as T;

/** Whether a tile's own roll (0 to 59, from its hash) falls inside `share` sixtieths. */
const rolls = (x: number, y: number, share: number, salt: number): boolean =>
  variantHash(x, y, SALT_MIX + salt) % 60 < share;

/**
 * The sheet key of the stone on a tile: a boulder picture where the map marks one, else a
 * small stone, or a pebble cluster on some tiles (step 12.13), more of them where
 * `crowded` (many stones near). The mix has its own roll, so a tile that keeps a stone
 * keeps the stone picture it had.
 */
export function stoneLookKey(
  x: number,
  y: number,
  boulder: boolean,
  season: string,
  crowded = false,
): string {
  if (boulder) return `rock-boulder-${season}-${pick(BOULDER_LOOKS, x, y, 1)}`;
  const share = crowded ? PEBBLE_SHARE.crowded : PEBBLE_SHARE.open;
  return rolls(x, y, share, 1)
    ? `rock-stone-${season}-${pick(PEBBLE_LOOKS, x, y, 5)}`
    : `rock-stone-${season}-${pick(STONE_LOOKS, x, y, 2)}`;
}

/** The sheet key of the weed on a tile. */
export function weedLookKey(x: number, y: number, season: string): string {
  return `weed-${season}-${pick(WEED_LOOKS, x, y, 3)}`;
}

/**
 * The sheet key of the tall grass on a tile: the drawing (same pick as the weed, over three
 * looks) and its stance, which the sheet has baked in, so a patch does not read as a grid.
 */
export function grassLookKey(x: number, y: number, season: string): string {
  const stance = (variantHash(x, y, SALT_GRASS) % GRASS_STANCES) + 1;
  return `grass-${season}-${pick(GRASS_LOOKS, x, y, 3)}${stance}`;
}

/**
 * The sheet key of the twig on a tile (step 11.8a), or a fallen branch on some tiles
 * (step 12.13), more of them where `wooded` (trees near).
 */
export function twigLookKey(
  x: number,
  y: number,
  season: string,
  wooded = false,
): string {
  const share = wooded ? BRANCH_SHARE.wooded : BRANCH_SHARE.open;
  return rolls(x, y, share, 2)
    ? `twig-${season}-${pick(BRANCH_LOOKS, x, y, 6)}`
    : `twig-${season}-${pick(TWIG_LOOKS, x, y, 4)}`;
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
