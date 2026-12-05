import { describe, expect, it } from "vitest";
import {
  WOODS_FLOOR,
  woodPixels,
  woodsFloor,
  type FloorTree,
} from "../src/core/woodsfloor";

const TS = 16;
// A wood band 4 cells wide down the west side of a 20 by 30 cell map, trees along it.
const W = 20;
const H = 30;
const wood = woodPixels(W, H, TS, (x) => x < 4);
const trees: FloorTree[] = Array.from({ length: 10 }, (_, k) => ({
  x: 2 * TS + (k % 2) * 20,
  y: k * 3 * TS + 20,
  crown: 44,
}));
const floor = (seed: number) => woodsFloor(W * TS, H * TS, wood, trees, seed);
const edge = 4 * TS;

/** Per pixel row: how far into the field the last shaded pixel lies. */
function reach(f: Float32Array): number[] {
  const w = W * TS;
  const out: number[] = [];
  for (let y = 0; y < H * TS; y++) {
    let far = 0;
    for (let x = edge; x < w; x++) if (f[y * w + x]! > 0) far = x - edge + 1;
    out.push(far);
  }
  return out;
}

describe("woodsFloor", () => {
  it("is stable per seed and differs between seeds", () => {
    expect(floor(7)).toEqual(floor(7));
    expect(floor(7)).not.toEqual(floor(8));
  });

  it("keeps the fringe 1 to 3 tiles into the field on every row", () => {
    for (const seed of [1, 2, 3, 99]) {
      const r = reach(floor(seed));
      expect(Math.min(...r)).toBeGreaterThanOrEqual(TS);
      expect(Math.max(...r)).toBeLessThanOrEqual(3 * TS);
    }
  });

  it("has no straight run over four tiles along the boundary", () => {
    for (const seed of [1, 2, 3, 99]) {
      const r = reach(floor(seed));
      // A straight run: rows whose reach stays within a pixel of the run's first row.
      let start = 0;
      let longest = 1;
      for (let i = 1; i < r.length; i++) {
        if (Math.abs(r[i]! - r[start]!) > 1) start = i;
        longest = Math.max(longest, i - start + 1);
      }
      expect(longest).toBeLessThanOrEqual(4 * TS);
    }
  });

  it("is deeper in the pools than the woods around them, never a flat fill", () => {
    const f = floor(5);
    const w = W * TS;
    const values = new Set<number>();
    for (let y = 0; y < H * TS; y++)
      for (let x = 0; x < edge; x++) values.add(f[y * w + x]!);
    expect(values.size).toBeGreaterThanOrEqual(4);
    const at = (t: FloorTree) => f[(t.y + 1) * w + Math.floor(t.x)]!;
    const poolMean = trees.reduce((s, t) => s + at(t), 0) / trees.length;
    let sum = 0;
    let n = 0;
    for (let y = 0; y < H * TS; y++)
      for (let x = 0; x < edge; x++) {
        sum += f[y * w + x]!;
        n++;
      }
    expect(poolMean).toBeGreaterThan(sum / n);
  });

  it("steps in whole steps and stays within 0 to 1", () => {
    for (const v of floor(3)) {
      expect(v).toBeGreaterThanOrEqual(0);
      expect(v).toBeLessThanOrEqual(1);
      expect(
        Math.abs(v * WOODS_FLOOR.steps - Math.round(v * WOODS_FLOOR.steps)),
      ).toBeLessThan(1e-6);
    }
  });
});

describe("field clump pools (step 6 T3)", () => {
  const FW = 30 * TS;
  const FH = 20 * TS;
  const nothing = woodPixels(30, 20, TS, () => false);
  const clump: FloorTree[] = [
    { x: 8 * TS, y: 8 * TS, crown: 36 },
    { x: 10 * TS, y: 9 * TS, crown: 48 },
    { x: 11 * TS, y: 7 * TS, crown: 36 },
    { x: 9 * TS, y: 11 * TS, crown: 36 },
  ];

  function regions(f: Float32Array): number {
    const seen = new Uint8Array(f.length);
    let n = 0;
    for (let s = 0; s < f.length; s++) {
      if (!f[s] || seen[s]) continue;
      n++;
      const q = [s];
      seen[s] = 1;
      for (let k = 0; k < q.length; k++) {
        const i = q[k]!;
        const x = i % FW;
        for (const j of [i - 1, i + 1, i - FW, i + FW]) {
          if (j < 0 || j >= f.length || seen[j] || !f[j]) continue;
          if ((j === i - 1 && x === 0) || (j === i + 1 && x === FW - 1))
            continue;
          seen[j] = 1;
          q.push(j);
        }
      }
    }
    return n;
  }

  it("is one connected shade patch with no wood anywhere near", () => {
    const f = woodsFloor(FW, FH, nothing, [], 5, [clump]);
    expect(regions(f)).toBe(1);
    expect(f[8 * TS * FW + 8 * TS]).toBeGreaterThan(0.4);
  });

  it("joins members that stand apart, where plain ovals would not touch", () => {
    const far: FloorTree[] = [
      { x: 8 * TS, y: 8 * TS, crown: 36 },
      { x: 11 * TS, y: 8 * TS, crown: 36 },
    ];
    expect(regions(woodsFloor(FW, FH, nothing, [], 5, [far]))).toBe(1);
    expect(regions(woodsFloor(FW, FH, nothing, far, 5))).toBe(0);
  });

  it("gives separate clumps separate patches and a lone tree a smaller one", () => {
    const other = clump.map((t) => ({ ...t, x: t.x + 14 * TS }));
    expect(regions(woodsFloor(FW, FH, nothing, [], 5, [clump, other]))).toBe(2);
    const lone = woodsFloor(FW, FH, nothing, [], 5, [[clump[0]!]]);
    const one = woodsFloor(FW, FH, nothing, [], 5, [[clump[0]!, clump[1]!]]);
    const size = (f: Float32Array) => f.filter((v) => v > 0).length;
    expect(size(lone)).toBeLessThan(size(one));
  });

  it("leaves the floor under the woods as it was", () => {
    expect(woodsFloor(W * TS, H * TS, wood, trees, 7, [])).toEqual(floor(7));
  });
});
