import { describe, expect, it } from "vitest";
import {
  poolBoxes,
  poolClumps,
  standingSites,
  type PoolSite,
} from "../src/core/treeshade";
import { MATURE_STAGE, Trees } from "../src/core/trees";
import {
  clumpSteps,
  WOODS_FLOOR,
  woodPixels,
  woodsFloor,
} from "../src/core/woodsfloor";

const TS = 16;
const W = 24;
const H = 16;
const SEED = 7;
const site = (x: number, y: number, fixed = false): PoolSite => ({
  x,
  y,
  tree: { x: (x + 0.5) * TS, y: (y + 1) * TS - 0.5, crown: 40 },
  fixed,
});
// A group of three, a tree at the woods' edge and one alone.
const sites = [site(10, 6), site(12, 7), site(14, 6), site(4, 5), site(20, 12)];
const wood = woodPixels(W, H, TS, (x) => x < 3);
const all = sites.map(() => true);

/** The floor's steps with these clumps, as the painter keeps them, and without any. */
function floor(clumps = poolClumps(sites, all)) {
  const under = new Uint8Array(W * TS * H * TS);
  const field = woodsFloor(W * TS, H * TS, wood, [], SEED, clumps, under);
  const steps = Uint8Array.from(field, (v) =>
    Math.round(v * WOODS_FLOOR.steps),
  );
  return { steps, under };
}

describe("tree shade follows the trees (note 164)", () => {
  it("lays the same floor box by box as in one piece, for any set of trees", () => {
    for (const stands of [all, [true, false, true, true, false]]) {
      const clumps = poolClumps(sites, stands);
      const { steps, under } = floor(clumps);
      for (const { box } of poolBoxes(sites, W * TS, H * TS)) {
        const pool = clumpSteps(box, clumps, SEED);
        for (let y = 0; y < box.h; y++)
          for (let x = 0; x < box.w; x++) {
            const i = (box.y + y) * W * TS + box.x + x;
            expect(Math.max(under[i]!, pool[y * box.w + x]!)).toBe(steps[i]);
          }
      }
    }
  });

  it("changes nothing outside the boxes", () => {
    const { steps, under } = floor();
    const boxed = new Uint8Array(steps.length);
    for (const { box } of poolBoxes(sites, W * TS, H * TS))
      for (let y = 0; y < box.h; y++)
        boxed.fill(
          1,
          (box.y + y) * W * TS + box.x,
          (box.y + y) * W * TS + box.x + box.w,
        );
    expect(steps.every((s, i) => boxed[i] === 1 || s === under[i])).toBe(true);
  });

  it("gives a pool to a full grown tree of the map's, not to a stump, young or planted one", () => {
    const trees = new Trees([]);
    for (const s of sites) trees.add(s.x, s.y, MATURE_STAGE);
    trees.at(10, 6)!.stump = true;
    trees.at(12, 7)!.stage = 3;
    trees.at(14, 6)!.planted = true;
    trees.at(4, 5)!.large = true;
    expect(standingSites(sites, trees)).toEqual([
      false,
      false,
      false,
      false,
      true,
    ]);
    expect(standingSites([site(1, 1, true)], trees)).toEqual([true]);
    // A tree the farm's map places young is painted with a pool, and keeps it.
    expect(standingSites([{ ...site(12, 7), from: 3 }], trees)).toEqual([true]);
  });

  it("shrinks a clump to the trees still standing", () => {
    const whole = poolClumps(sites, all);
    expect(whole.map((c) => c.length).sort()).toEqual([1, 1, 3]);
    const cut = poolClumps(sites, [true, true, false, true, true]);
    expect(cut.map((c) => c.length).sort()).toEqual([1, 1, 2]);
    expect(
      poolClumps(
        sites,
        sites.map(() => false),
      ),
    ).toEqual([]);
  });
});
