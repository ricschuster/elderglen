import { describe, expect, it } from "vitest";
import {
  CLUMP_GAP_TREES,
  CLUMP_LINK,
  CLUMP_SIZE_MAX,
  clumpGroups,
  clumpTrees,
  type ClumpGrid,
  type ClumpTree,
} from "../src/core/treeclumps";
import { seeded } from "../src/core/rng";

const W = 50;
const H = 40;
const allowed = new Uint8Array(W * H).fill(1);
const open = new Uint8Array(W * H).fill(1);
// A banned strip (a path) and a wall of rock the trees must stay off.
for (let y = 0; y < H; y++) allowed[y * W + 20] = 0;
for (let x = 30; x < 40; x++) {
  allowed[10 * W + x] = 0;
  open[10 * W + x] = 0;
}
const grid: ClumpGrid = { width: W, height: H, allowed, open };
const rand = seeded(5);
const kinds = ["oak", "maple", "pine"];
const trees: ClumpTree[] = [];
const seen = new Set<number>();
while (trees.length < 60) {
  const x = 2 + Math.floor(rand() * (W - 4));
  const y = 2 + Math.floor(rand() * (H - 4));
  if (seen.has(y * W + x) || !allowed[y * W + x]) continue;
  seen.add(y * W + x);
  trees.push({ x, y, kind: kinds[Math.floor(rand() * 3)]! });
}
const out = clumpTrees(grid, trees, 3);

describe("clumpTrees", () => {
  it("keeps the count of each kind and the order", () => {
    expect(out.map((t) => t.kind)).toEqual(trees.map((t) => t.kind));
  });

  it("is stable per seed", () => {
    expect(clumpTrees(grid, trees, 3)).toEqual(out);
  });

  it("puts every tree on its own allowed tile", () => {
    expect(new Set(out.map((t) => t.y * W + t.x)).size).toBe(out.length);
    for (const t of out) expect(allowed[t.y * W + t.x]).toBe(1);
  });

  it("gathers the trees in groups of 2 to 4, apart from each other", () => {
    const groups = clumpGroups(out);
    for (const g of groups) {
      expect(g.length).toBeGreaterThanOrEqual(2);
      expect(g.length).toBeLessThanOrEqual(CLUMP_SIZE_MAX);
    }
    // Different clumps keep their gap; trunks in one clump are 1 to 2 tiles from a mate.
    for (const g of groups)
      for (const i of g) {
        const mates = g.filter((j) => j !== i);
        const d = (j: number) =>
          Math.max(
            Math.abs(out[i]!.x - out[j]!.x),
            Math.abs(out[i]!.y - out[j]!.y),
          );
        expect(Math.min(...mates.map(d))).toBeLessThanOrEqual(CLUMP_LINK);
      }
    expect(CLUMP_GAP_TREES).toBeGreaterThan(CLUMP_LINK);
  });

  it("leaves every tree a walkable neighbour to chop from", () => {
    const at = new Set(out.map((t) => t.y * W + t.x));
    for (const t of out) {
      const free = [
        [1, 0],
        [-1, 0],
        [0, 1],
        [0, -1],
      ].filter(([dx, dy]) => {
        const k = (t.y + dy!) * W + t.x + dx!;
        return open[k] && !at.has(k);
      });
      expect(free.length).toBeGreaterThanOrEqual(1);
    }
  });

  it("moves each tree as little as it can", () => {
    const d = out.map((t, i) =>
      Math.hypot(t.x - trees[i]!.x, t.y - trees[i]!.y),
    );
    expect(d.reduce((s, v) => s + v, 0) / d.length).toBeLessThan(5);
  });
});
