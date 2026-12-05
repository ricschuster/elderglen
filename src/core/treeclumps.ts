/**
 * Tree clumps (note 125 step 6 T3, K5): the farm's free standing trees gather in groups of
 * 2 to 4, trunks 1 to 2 tiles apart so the crowns overlap, with open grass between groups.
 * Each tree moves as little as it can; counts per kind never change (only places do).
 * Pure: no Phaser, no DOM. `scripts/art/clump_trees.mjs` applies it to the farm map.
 */

import { seeded } from "./rng";

export interface ClumpTree {
  x: number;
  y: number;
  kind: string;
}

/** What the placer knows about a map, one byte per tile in reading order. */
export interface ClumpGrid {
  width: number;
  height: number;
  /** 1 where a tree may stand. */
  allowed: Uint8Array;
  /** 1 on ground a person can walk (a chopping tile may be one of these). */
  open: Uint8Array;
}

export const CLUMP_SIZE_MIN = 2;
export const CLUMP_SIZE_MAX = 4;
/** Trunks of one clump are within this many tiles (Chebyshev) of a neighbour in it. */
export const CLUMP_LINK = 2;
/** Trunks of different clumps are at least this many tiles apart (Chebyshev). */
export const CLUMP_GAP_TREES = 3;
/** How far, in tiles, a tree looks for clump mates. */
const REACH = 9;
/** Added to a mate's distance when its kind differs (like with like first). */
const KIND_COST = 2.5;
/** A single may walk this far to join a clump. */
const JOIN_REACH = 14;

const cheb = (a: { x: number; y: number }, b: { x: number; y: number }) =>
  Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y));
const dist = (a: { x: number; y: number }, b: { x: number; y: number }) =>
  Math.hypot(a.x - b.x, a.y - b.y);

/** The clumps of a tree list: links of at most `CLUMP_LINK` tiles, as index lists. */
export function clumpGroups(
  trees: readonly { x: number; y: number }[],
): number[][] {
  const seen = new Set<number>();
  const out: number[][] = [];
  for (let i = 0; i < trees.length; i++) {
    if (seen.has(i)) continue;
    seen.add(i);
    const g = [i];
    for (let k = 0; k < g.length; k++)
      for (let j = 0; j < trees.length; j++)
        if (
          !seen.has(j) &&
          cheb(trees[g[k] as number] as ClumpTree, trees[j] as ClumpTree) <=
            CLUMP_LINK
        ) {
          seen.add(j);
          g.push(j);
        }
    out.push(g);
  }
  return out;
}

/** The new places of `trees`, in the same order. */
export function clumpTrees(
  grid: ClumpGrid,
  trees: readonly ClumpTree[],
  seed: number,
): ClumpTree[] {
  const rand = seeded(seed);
  const { width: w, height: h } = grid;
  const pos = trees.map((t) => ({ x: t.x, y: t.y }));
  const taken = new Map<number, number>();
  pos.forEach((p, i) => taken.set(p.y * w + p.x, i));
  const group: number[] = trees.map(() => -1);
  const members: number[][] = [];

  const inside = (x: number, y: number) => x >= 0 && y >= 0 && x < w && y < h;
  const ORTHO = [
    [1, 0],
    [-1, 0],
    [0, 1],
    [0, -1],
  ] as const;
  /** Free walkable neighbours of a tile, not counting `ignore` as a tree. */
  const freeNeighbours = (x: number, y: number, extra?: number) => {
    let n = 0;
    for (const [dx, dy] of ORTHO) {
      const nx = x + dx;
      const ny = y + dy;
      const k = ny * w + nx;
      if (inside(nx, ny) && grid.open[k] && !taken.has(k) && k !== extra) n++;
    }
    return n;
  };
  /** Whether a tree may stand on (x, y) as member `i` of group `g` (not yet there). */
  const canStand = (i: number, g: number, x: number, y: number) => {
    if (!inside(x, y) || !grid.allowed[y * w + x]) return false;
    const holder = taken.get(y * w + x);
    if (holder !== undefined && holder !== i) return false;
    for (let j = 0; j < pos.length; j++) {
      if (j === i || group[j] === g) continue;
      // Placed groups keep their gap; trees not yet placed only block their own tile.
      if (
        group[j] !== -1 &&
        cheb(pos[j] as ClumpTree, { x, y }) < CLUMP_GAP_TREES
      )
        return false;
    }
    const was = pos[i] as ClumpTree;
    taken.delete(was.y * w + was.x);
    taken.set(y * w + x, i);
    let ok = freeNeighbours(x, y) >= 2;
    if (ok)
      for (const [dx, dy] of ORTHO) {
        const j = taken.get((y + dy) * w + x + dx);
        if (
          j !== undefined &&
          j !== i &&
          freeNeighbours((pos[j] as ClumpTree).x, (pos[j] as ClumpTree).y) < 2
        )
          ok = false;
      }
    taken.delete(y * w + x);
    taken.set(was.y * w + was.x, i);
    return ok;
  };
  const put = (i: number, g: number, x: number, y: number) => {
    const was = pos[i] as ClumpTree;
    taken.delete(was.y * w + was.x);
    pos[i] = { x, y };
    taken.set(y * w + x, i);
    group[i] = g;
    (members[g] ??= []).push(i);
  };

  /** The best tile for tree `i` in group `g` near the group's placed trees. */
  const spot = (i: number, g: number, near: ClumpTree[], anyDist: boolean) => {
    const want = pos[i] as ClumpTree;
    let best: { x: number; y: number } | undefined;
    let bestCost = Infinity;
    const seen = new Set<number>();
    for (const m of near)
      for (let dy = -CLUMP_LINK; dy <= CLUMP_LINK; dy++)
        for (let dx = -CLUMP_LINK; dx <= CLUMP_LINK; dx++) {
          const x = m.x + dx;
          const y = m.y + dy;
          const k = y * w + x;
          if (!inside(x, y) || seen.has(k)) continue;
          seen.add(k);
          const c = Math.min(...near.map((n) => cheb(n, { x, y })));
          if (c < 1 || c > CLUMP_LINK) continue;
          if (!canStand(i, g, x, y)) continue;
          // Trunks one tile apart are allowed, two read looser; a little jitter varies it.
          const cost =
            dist(want, { x, y }) + (c === 1 ? 0.8 : 0) + rand() * 0.6;
          if (cost < bestCost) {
            bestCost = cost;
            best = { x, y };
          }
        }
    if (!best && anyDist) return undefined;
    return best;
  };

  /** The nearest legal tile for a tree to stand alone or to anchor a clump. */
  const nearestStand = (i: number, g: number) => {
    const p = pos[i] as ClumpTree;
    if (canStand(i, g, p.x, p.y)) return { x: p.x, y: p.y };
    for (let r = 1; r < 30; r++) {
      let best: { x: number; y: number } | undefined;
      let bc = Infinity;
      for (let dy = -r; dy <= r; dy++)
        for (let dx = -r; dx <= r; dx++) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
          const x = p.x + dx;
          const y = p.y + dy;
          const d = Math.hypot(dx, dy) + rand() * 0.3;
          if (d < bc && canStand(i, g, x, y)) {
            bc = d;
            best = { x, y };
          }
        }
      if (best) return best;
    }
    return undefined;
  };

  // Density first: trees with the most neighbours start clumps, so loose stands pull in.
  const density = pos.map((p) => pos.filter((q) => cheb(p, q) <= 6).length);
  const order = pos
    .map((_, i) => i)
    .sort((a, b) => density[b]! - density[a]! + (rand() - 0.5) * 0.5);
  const singles: number[] = [];
  for (const a of order) {
    if (group[a] !== -1) continue;
    const size = CLUMP_SIZE_MIN + Math.floor(rand() * 3);
    const mates = order
      .filter((j) => j !== a && group[j] === -1)
      .map((j) => ({
        j,
        c:
          dist(pos[a] as ClumpTree, pos[j] as ClumpTree) +
          (trees[j]!.kind !== trees[a]!.kind ? KIND_COST : 0),
      }))
      .filter((m) => dist(pos[a] as ClumpTree, pos[m.j] as ClumpTree) <= REACH)
      .sort((x, y) => x.c - y.c)
      .slice(0, size - 1)
      .map((m) => m.j);
    if (mates.length === 0) {
      singles.push(a);
      continue;
    }
    const all = [a, ...mates];
    // The anchor is the member nearest the others, so most stay close to home.
    const anchor = all.reduce((best, i) =>
      all.reduce(
        (s, j) => s + dist(pos[i] as ClumpTree, pos[j] as ClumpTree),
        0,
      ) <
      all.reduce(
        (s, j) => s + dist(pos[best] as ClumpTree, pos[j] as ClumpTree),
        0,
      )
        ? i
        : best,
    );
    const g = members.length;
    members.push([]);
    const at = nearestStand(anchor, g);
    if (!at) {
      singles.push(...all);
      continue;
    }
    put(anchor, g, at.x, at.y);
    const rest = all
      .filter((i) => i !== anchor)
      .sort(
        (p, q) => dist(pos[p] as ClumpTree, at) - dist(pos[q] as ClumpTree, at),
      );
    for (const i of rest) {
      const s = spot(
        i,
        g,
        members[g]!.map((m) => pos[m] as ClumpTree),
        true,
      );
      if (s) put(i, g, s.x, s.y);
      else singles.push(i);
    }
    if (members[g]!.length === 1) {
      const only = members[g]![0]!;
      group[only] = -1;
      members[g] = [];
      singles.push(only);
    }
  }

  // Leftovers join the nearest clump with room, else pair up, else stand alone.
  for (const s of singles) {
    if (group[s] !== -1) continue;
    let best: { g: number; x: number; y: number; c: number } | undefined;
    for (let g = 0; g < members.length; g++) {
      const m = members[g]!;
      if (m.length === 0 || m.length >= CLUMP_SIZE_MAX) continue;
      const near = m.map((k) => pos[k] as ClumpTree);
      if (
        Math.min(...near.map((n) => dist(n, pos[s] as ClumpTree))) > JOIN_REACH
      )
        continue;
      const sp = spot(s, g, near, true);
      if (!sp) continue;
      const c = dist(sp, pos[s] as ClumpTree);
      if (!best || c < best.c) best = { g, ...sp, c };
    }
    if (best) {
      put(s, best.g, best.x, best.y);
      continue;
    }
    const mate = singles
      .filter((j) => j !== s && group[j] === -1)
      .sort(
        (p, q) =>
          dist(pos[s] as ClumpTree, pos[p] as ClumpTree) -
          dist(pos[s] as ClumpTree, pos[q] as ClumpTree),
      )[0];
    const g = members.length;
    members.push([]);
    const at = nearestStand(s, g);
    if (!at) {
      members.pop();
      continue;
    }
    put(s, g, at.x, at.y);
    if (mate !== undefined) {
      const sp = spot(mate, g, [pos[s] as ClumpTree], true);
      if (sp) put(mate, g, sp.x, sp.y);
    }
  }
  return pos.map((p, i) => ({ x: p.x, y: p.y, kind: trees[i]!.kind }));
}
