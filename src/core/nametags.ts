/**
 * Which place name tags show, and where (note 119 step 12.5; owner, 2026-12-02: drop
 * object tags, keep exits). Plain rules, so the scene stays thin and a test can check
 * them.
 *
 * Where the new glimpse art draws (a farm map in spring, glimpse art on), the art names
 * the objects drawn in it, so their tags (the bin, the mailbox, the cottage door, the
 * greenhouse, the cave mouth) are hidden; placeholder objects keep theirs. Exit tags (an exit at the map's edge, the
 * festival's way in and out) stay, fading in only while the player is near, an edge
 * exit's tag on its path in the middle of the exit, clear of art. An interior drawn in its
 * art set follows the same rule with its own list (note 142 F1): the pieces drawn there hide
 * their tags, and the way out fades in near the player. On every other map out of doors all tags
 * fade in near the player (note 147 R2): they covered the people and stalls they name. Elsewhere
 * (rooms without art, the farm in other seasons, "Glimpse art off") every tag shows as before.
 */

/** A tag shows while the player's feet are this many tiles or fewer from the object. */
export const TAG_NEAR = 3;
/** The same for a counter, a board or another service out of doors, which people stand in front of (note 147 R2). */
export const SERVICE_NEAR = 4;
/** How long a full fade in or out takes, in milliseconds. */
export const TAG_FADE_MS = 200;

/** A rectangle in tiles: a service is its one tile, an exit its trigger area. */
export interface TileRect {
  x: number;
  y: number;
  w: number;
  h: number;
}

/**
 * How far a point (in tiles, fractional) is from a rectangle of tiles: the larger
 * of the gaps across and down (0 inside), so the near zone is a square ring.
 */
export function tileGap(p: { x: number; y: number }, r: TileRect): number {
  const dx = Math.max(r.x - p.x, 0, p.x - (r.x + r.w));
  const dy = Math.max(r.y - p.y, 0, p.y - (r.y + r.h));
  return Math.max(dx, dy);
}

/** Whether an exit's area touches the map's border (a path off the map). */
export function isEdgeExit(r: TileRect, mapW: number, mapH: number): boolean {
  return r.x <= 0 || r.y <= 0 || r.x + r.w >= mapW || r.y + r.h >= mapH;
}

/** Services that are a way somewhere rather than an object: exit tags, not object tags. */
const WAY_SERVICES = new Set([
  "festival",
  "festival-leave",
  "hedge-cart",
  // The dark arch behind the trainer was not read as the way down (note 148, player 28).
  "stairs",
]);

export const isWayService = (kind: string): boolean => WAY_SERVICES.has(kind);

/**
 * The objects drawn with the new glimpse art, whose tags hide under it: doors by exit
 * id, counters by service kind. A later step that draws new art for an object adds it
 * here in one line. Not listed, so still placeholders with their tags: the furnace,
 * the cart. Guest cabin doors hide their tags under the pictures
 * by the cabin id (FarmScene), the cabin mailbox tag stays.
 */
const GLIMPSE_ART = new Set([
  "exit:house", // the cottage (step 7)
  "exit:greenhouse", // the greenhouse ruin and repair (step 11.1)
  "exit:cave", // the cave mouth in the cliff (step 11.2)
  "exit:coop", // the coop pictures (note 137 F6b)
  "exit:barn", // the barn pictures (note 137 F6b)
  "service:bin", // the shipping bin (step 11.4)
  "service:mailbox", // the post box (step 11.8a)
  "service:shrine", // the ancestors' shrine (note 146 G27)
]);

/**
 * The objects drawn in the art of a furnished interior (a map with a room plan, the barn and
 * coop), whose tags hide there. The farm house and the hall keep theirs.
 */
const INTERIOR_ART = new Set([
  "exit:loft", // the fisher's ladder (note 142 N1e)
  "exit:rooms", // the Outpost's inner door (note 136 V6)
  "service:fisher-shop",
  "service:barn-bench", // the troughs (note 142 N2f)
  "service:coop-bench",
  "service:shop",
  "service:smithy",
  "service:smith", // the forge (note 142 N3b)
  "service:hermit", // the tower (note 142 N4b)
  "service:pin-stall", // the beach cottage (note 142 N5a)
  "service:mushroom-box", // the farm cave (note 142 N7a)
  "service:cave-dehydrator",
  "service:carpenter",
  "service:keeper",
  "service:counter-hatter",
  "service:counter-healer",
  "service:counter-inn",
  "service:counter-library",
  "service:counter-outpost",
  "service:sewing-machine",
  "service:dye-pots",
  "service:furn-stand-human",
  "service:pack-stand",
  "service:furn-stand-elf",
  "service:furn-stand-dwarf",
  "service:furn-stand-wizard",
  "exit:room", // the mine hall (note 142 N3d): the side doorway to Maren's room
  "service:lift",
  "service:stairs",
  "service:ore-bin",
  "service:trainer",
  "service:dummy",
  "service:wall-list",
  "service:lantern-box", // the cabinet in the inn (note 157): it glows, and the prompt names it
  "service:cart-box", // the second cabinet (note 171), the same way
]);

/** Whether a door (`exit`, by id) or counter (`service`, by kind) is drawn in a furnished interior. */
export const hasInteriorArt = (
  what: "exit" | "service",
  key: string,
): boolean => INTERIOR_ART.has(`${what}:${key}`);

/** The way out of a building, by its exit id: an exit tag, though its doorway lies off the map's edge. */
export const isWayOut = (exitId: string): boolean => exitId === "door";

/**
 * Interior fixtures whose picture draws on every map that holds them, whatever the
 * glimpse art: their tags hide everywhere so the picture shows (owner, 2026-12-13).
 */
const ALWAYS_DRAWN = new Set(["weather-glass"]);

/** Whether a service's picture always draws, so its tag never shows. */
export const isAlwaysDrawn = (kind: string): boolean => ALWAYS_DRAWN.has(kind);

/** Whether a door (`exit`, by id) or counter (`service`, by kind) has glimpse art. */
export const hasGlimpseArt = (what: "exit" | "service", key: string): boolean =>
  GLIMPSE_ART.has(`${what}:${key}`);

/** How a tag shows: always on, faded in near the player, or hidden. */
export type TagMode = "always" | "near" | "hidden";

/**
 * The rule: under the glimpse art an exit tag shows when near and the tag of an object
 * drawn in the new art hides; a placeholder object keeps its tag, as everywhere else.
 */
export const tagMode = (
  glimpse: boolean,
  exitTag: boolean,
  drawn: boolean,
): TagMode =>
  !glimpse ? "always" : exitTag ? "near" : drawn ? "hidden" : "always";

/**
 * Where an edge exit's tag goes, as its bottom centre in tiles: the middle of the
 * exit's area, so on the path at the map's edge, with the tag's height (in tiles)
 * centred on it.
 */
export function edgeTagAnchor(
  r: TileRect,
  tagH: number,
): { x: number; y: number } {
  return { x: r.x + r.w / 2, y: r.y + r.h / 2 + tagH / 2 };
}

/** Whether a tag should be showing, its mode and the feet's gap (tiles) to its object. */
export const tagWanted = (
  mode: TagMode,
  gap: number,
  near = TAG_NEAR,
): boolean => mode === "always" || (mode === "near" && gap <= near);

/** One frame of a fade: alpha moves toward 1 (wanted) or 0 by `dtMs` of the fade. */
export function fadeAlpha(
  alpha: number,
  wanted: boolean,
  dtMs: number,
): number {
  const step = Math.max(0, dtMs) / TAG_FADE_MS;
  return wanted ? Math.min(1, alpha + step) : Math.max(0, alpha - step);
}
