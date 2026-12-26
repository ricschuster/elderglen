import type { Season } from "./calendar";
import { stumpLookKey } from "./clutterlook";
import type { TreeKind } from "./map";
import type { Tree } from "./trees";

/**
 * Which drawn tree stands for each tree kind (note 118, note 119 step 3). Kind ids
 * and saves do not change: `maple` draws the birch and `mahogany` the yew. Pure:
 * no Phaser here.
 */
export type TreeArt = "oak" | "birch" | "pine" | "yew";

/** The kind a tree with no kind is (the farm's tree, as `Tree.kind` says). */
export const DEFAULT_TREE_KIND: TreeKind = "oak";

const ART_OF: Record<TreeKind, TreeArt> = {
  oak: "oak",
  maple: "birch",
  pine: "pine",
  mahogany: "yew",
};

export const treeArtOf = (kind: TreeKind | undefined): TreeArt =>
  ART_OF[kind ?? DEFAULT_TREE_KIND];

/** The sheet key of a grown tree of this kind in this season, as `art/trees/` names it. */
export const grownTreeKey = (
  kind: TreeKind | undefined,
  season: Season,
): string => grownArtKey(treeArtOf(kind), season);

/** The sheet key of a grown drawn tree in this season (the edge woods pick by drawing, not kind). */
export const grownArtKey = (art: TreeArt, season: Season): string =>
  `tree-${art}-grown-${season}`;

/**
 * The two pictures a grown tree's sheet key is also drawn as (note 119 step 12.19), as
 * `art/trees/trees-parts-spring` names them: its trunk, which stays still, and its
 * crown, which bends over it in a shake or a gust.
 */
export const treePartKeys = (
  key: string,
): { trunk: string; crown: string } => ({
  trunk: `${key}-trunk`,
  crown: `${key}-crown`,
});

/**
 * The four looks of a young tree (note 119 step 12.9), by the rules' stage
 * (`src/core/trees.ts`): stage 1 a seed in the ground, 2 and 3 seedlings (drawn as
 * a sprout and a sapling), 4 a young tree (drawn as a bush).
 */
export const YOUNG_LOOKS = ["seed", "sprout", "sapling", "bush"] as const;
export type YoungLook = (typeof YOUNG_LOOKS)[number];

/** The look of a young tree at a stage, or undefined for a grown tree (5) or a bad stage. */
export const youngLookOf = (stage: number): YoungLook | undefined =>
  YOUNG_LOOKS[stage - 1];

/** The sheet key of a young drawn tree in this season (the wild maps pick by drawing, not kind). */
export const youngArtKey = (
  art: TreeArt,
  look: YoungLook,
  season: Season,
): string => `tree-${art}-${look}-${season}`;

/**
 * The sheet key of a young tree of this kind at this stage in this season, as
 * `art/trees/young-spring` names it; undefined for a grown tree.
 */
export function youngTreeKey(
  kind: TreeKind | undefined,
  stage: number,
  season: Season,
): string | undefined {
  const look = youngLookOf(stage);
  return look ? youngArtKey(treeArtOf(kind), look, season) : undefined;
}

/**
 * The sheet key of the stump a felled tree of this kind leaves (note 119 steps 10.7
 * and 12.9): the oak's is the first drawn stump, `stump-felled-<season>`; the birch,
 * pine and yew have their own.
 */
export function felledStumpKey(
  kind: TreeKind | undefined,
  season: string,
): string {
  const art = treeArtOf(kind);
  return art === "oak"
    ? `stump-felled-${season}`
    : `stump-felled-${art}-${season}`;
}

/**
 * A big tree's canopy area in world pixels: the sprite's box above the trunk base
 * row. `bottom` is the trunk base row, not inside the area.
 */
export interface CanopyRect {
  left: number;
  top: number;
  right: number;
  bottom: number;
}

/**
 * The area of a sprite drawn with origin (0.5, 1) at (`footX`, `footY`): `width`
 * wide, `height` tall, with the trunk base `baseUp` pixels above the sprite's
 * bottom edge.
 */
export const canopyRect = (
  footX: number,
  footY: number,
  width: number,
  height: number,
  baseUp = 0,
): CanopyRect => ({
  left: footX - width / 2,
  top: footY - height,
  right: footX + width / 2,
  bottom: footY - baseUp,
});

/**
 * Whether the canopy covers a figure whose feet are at (`x`, `y`): the feet are above
 * the trunk base row and below the top, and the figure's body, `halfWidth` px either
 * side of the feet, overlaps the area across. With `halfWidth` 0 only the feet count.
 * Every canopy that covers the player fades, all by the same amount (note 119 step 10).
 */
export const behindCanopy = (
  r: CanopyRect,
  x: number,
  y: number,
  halfWidth = 0,
): boolean =>
  x + halfWidth >= r.left &&
  x - halfWidth < r.right &&
  y >= r.top &&
  y < r.bottom;

/** The tiles (`tileSize` px) the area touches, as [x, y] pairs, so a lookup by the feet's tile finds it. */
export function canopyTiles(
  r: CanopyRect,
  tileSize: number,
): [number, number][] {
  const out: [number, number][] = [];
  const x0 = Math.floor(r.left / tileSize);
  const x1 = Math.ceil(r.right / tileSize) - 1;
  const y0 = Math.floor(r.top / tileSize);
  const y1 = Math.ceil(r.bottom / tileSize) - 1;
  for (let y = y0; y <= y1; y++)
    for (let x = x0; x <= x1; x++) out.push([x, y]);
  return out;
}

/** The part of the farmer a building may hide, in pixels from the feet: half the width, and the height. */
export const COVER_BODY = { halfWidth: 5, height: 28 } as const;
/** A building fades once it hides this share of the farmer's body... */
export const COVER_START = 0.35;
/** ...and stays faded until it hides less than this, so one step never makes it flicker. */
export const COVER_END = 0.25;

/**
 * The share (0 to 1) of the farmer's body that a picture's opaque pixels hide (note 146 G11).
 * `opaque` answers for a pixel of the picture; `left`, `top` is where the picture starts on the
 * map and `x`, `y` where the feet are. Transparent corners beside a gable hide nothing.
 */
export function coverShare(
  opaque: (px: number, py: number) => boolean,
  left: number,
  top: number,
  x: number,
  y: number,
): number {
  const x0 = Math.round(x - left) - COVER_BODY.halfWidth;
  const y0 = Math.round(y - top) - COVER_BODY.height;
  let hit = 0;
  for (let dy = 0; dy < COVER_BODY.height; dy++)
    for (let dx = 0; dx < COVER_BODY.halfWidth * 2; dx++)
      if (opaque(x0 + dx, y0 + dy)) hit++;
  return hit / (COVER_BODY.height * COVER_BODY.halfWidth * 2);
}

/** The light leaf green a faded canopy's colours move toward (note 119 step 10). */
export const FADE_TONE: readonly [number, number, number] = [196, 228, 150];
/** How far toward `FADE_TONE` each colour moves, 0 to 1. */
export const FADE_TONE_MIX = 0.4;

/**
 * The colour a canopy pixel takes while the tree is faded (note 119 step 10): moved
 * part way toward a light leaf green, so the see-through tree reads light green over
 * any ground instead of its dark outlines and shade greying the ground under it.
 */
export function fadedTone(
  r: number,
  g: number,
  b: number,
): [number, number, number] {
  const mix = (c: number, t: number) => Math.round(c + (t - c) * FADE_TONE_MIX);
  return [mix(r, FADE_TONE[0]), mix(g, FADE_TONE[1]), mix(b, FADE_TONE[2])];
}

/**
 * The sheet key of a tree as it stands: its stump, its young look or the grown tree. A
 * chopped large stump that has not grown back yet shows nothing.
 */
export function standingTreeKey(
  t: Pick<Tree, "kind" | "stage" | "stump" | "large" | "regrow">,
  season: Season,
): string | undefined {
  if (t.regrow !== undefined) return undefined;
  if (t.large) return stumpLookKey(true, season);
  if (t.stump) return felledStumpKey(t.kind, season);
  return youngTreeKey(t.kind, t.stage, season) ?? grownTreeKey(t.kind, season);
}
