/**
 * Which place name tags show, and where (note 119 step 12.5; owner, 2026-12-02: drop
 * object tags, keep exits). Plain rules, so the scene stays thin and a test can check
 * them.
 *
 * Where the new glimpse art draws (a farm map in spring, glimpse art on), the art names
 * the objects and buildings, so their tags (the bin, the mailbox, the cottage door,
 * the cave mouth, the shrine) are hidden. Exit tags (an exit at the map's edge, the
 * festival's way in and out) stay, fading in only while the player is near, an edge
 * exit's tag on its path in the middle of the exit, clear of art. Elsewhere (other
 * maps, other seasons, "Glimpse art off") every tag shows as before.
 */

/** A tag shows while the player's feet are this many tiles or fewer from the object. */
export const TAG_NEAR = 3;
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
const WAY_SERVICES = new Set(["festival", "festival-leave"]);

export const isWayService = (kind: string): boolean => WAY_SERVICES.has(kind);

/** How a tag shows: always on, faded in near the player, or hidden. */
export type TagMode = "always" | "near" | "hidden";

/** The rule: under the glimpse art an object tag hides and an exit tag shows when near. */
export const tagMode = (glimpse: boolean, exitTag: boolean): TagMode =>
  !glimpse ? "always" : exitTag ? "near" : "hidden";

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
export const tagWanted = (mode: TagMode, gap: number): boolean =>
  mode === "always" || (mode === "near" && gap <= TAG_NEAR);

/** One frame of a fade: alpha moves toward 1 (wanted) or 0 by `dtMs` of the fade. */
export function fadeAlpha(
  alpha: number,
  wanted: boolean,
  dtMs: number,
): number {
  const step = Math.max(0, dtMs) / TAG_FADE_MS;
  return wanted ? Math.min(1, alpha + step) : Math.max(0, alpha - step);
}
