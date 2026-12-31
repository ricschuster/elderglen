/**
 * Which pools of tree shade lie on the ground today (`docs/design/164_shade_follows_trees.md`):
 * the pool follows the crown. The painter lists every spot a pool may ever lie on (a
 * `PoolSite` for each tree the map places), and the living trees say which of them have a
 * full grown tree now. Pure, no Phaser; `src/scenes/tree-shade.ts` lays the pools.
 */

import { clumpGroups } from "./treeclumps";
import { MATURE_STAGE, type Tree } from "./trees";
import { WOODS_FLOOR, type FloorBox, type FloorTree } from "./woodsfloor";

export interface PoolSite {
  /** The tile the map places the tree on. */
  x: number;
  y: number;
  /** The trunk base and crown width over the floor, in its pixels. */
  tree: FloorTree;
  /** A tree of the scenery: it stands always and is in no list of trees. */
  fixed: boolean;
  /**
   * The stage its tree casts a pool from, full grown when absent. A farm map places some
   * trees young, and those are painted with a pool.
   */
  from?: number;
}

/** Whether a living tree casts a pool: grown enough, standing and not the player's own. */
export function poolStands(t: Tree | undefined, from = MATURE_STAGE): boolean {
  return (
    t !== undefined && !t.stump && !t.large && !t.planted && t.stage >= from
  );
}

/** For each site, whether it has its tree now. */
export function standingSites(
  sites: readonly PoolSite[],
  trees: { at(x: number, y: number): Tree | undefined },
): boolean[] {
  return sites.map((s) => s.fixed || poolStands(trees.at(s.x, s.y), s.from));
}

/** The clumps of the sites that stand: each shares one pool. */
export function poolClumps(
  sites: readonly PoolSite[],
  stands: readonly boolean[],
): FloorTree[][] {
  const on = sites.filter((_, i) => stands[i]);
  return clumpGroups(on).map((g) => g.map((i) => on[i]!.tree));
}

/** The sites that can ever share a pool, and the box no pool of theirs leaves. */
export function poolBoxes(
  sites: readonly PoolSite[],
  w: number,
  h: number,
): { box: FloorBox; sites: number[] }[] {
  const out: { box: FloorBox; sites: number[] }[] = [];
  for (const group of clumpGroups(sites)) {
    let [x0, y0, x1, y1] = [w, h, 0, 0];
    for (const i of group) {
      const t = sites[i]!.tree;
      const rx = Math.max(t.crown * WOODS_FLOOR.poolShare, 6);
      const ry = rx * WOODS_FLOOR.poolFlat;
      x0 = Math.min(x0, Math.floor(t.x - rx));
      y0 = Math.min(y0, Math.floor(t.y + 1 - ry));
      x1 = Math.max(x1, Math.ceil(t.x + rx) + 1);
      y1 = Math.max(y1, Math.ceil(t.y + 1 + ry) + 1);
    }
    const x = Math.max(x0, 0);
    const y = Math.max(y0, 0);
    const box = { x, y, w: Math.min(x1, w) - x, h: Math.min(y1, h) - y };
    if (box.w > 0 && box.h > 0) out.push({ box, sites: group });
  }
  return out;
}
