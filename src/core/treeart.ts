import type { Season } from "./calendar";
import type { TreeKind } from "./map";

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

/** Whether feet at (`x`, `y`) are behind the canopy: inside its area, above the trunk base row. */
export const behindCanopy = (r: CanopyRect, x: number, y: number): boolean =>
  x >= r.left && x < r.right && y >= r.top && y < r.bottom;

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
