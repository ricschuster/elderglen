import { describe, expect, it } from "vitest";
import {
  CROWN,
  crownStill,
  rippleAt,
  rippleSteps,
  WindField,
} from "../src/core/ambient";
import {
  bendBands,
  MAX_OFFSET,
  splitRow,
  TouchTracker,
  WOBBLES,
  Wobbles,
  wobbleOffset,
  wobblePixels,
  type TouchKind,
} from "../src/core/touchmotion";

const KINDS: TouchKind[] = ["rustle", "bush", "tree"];

describe("wobbleOffset", () => {
  it("starts at rest, moves, and ends at its length", () => {
    for (const kind of KINDS) {
      const { ms } = WOBBLES[kind];
      expect(wobbleOffset(kind, 0)).toBe(0);
      expect(Math.abs(wobbleOffset(kind, ms * 0.2)!)).toBeGreaterThan(0.1);
      expect(wobbleOffset(kind, ms)).toBeUndefined();
      expect(wobbleOffset(kind, ms + 1)).toBeUndefined();
      expect(wobbleOffset(kind, -1)).toBeUndefined();
    }
  });

  it("decays: never past its envelope, and near 0 at the end", () => {
    for (const kind of KINDS) {
      const { ms, amp } = WOBBLES[kind];
      for (let t = 0; t < ms; t += 5) {
        const envelope = amp * (1 - t / ms) ** 1.5;
        expect(Math.abs(wobbleOffset(kind, t)!)).toBeLessThanOrEqual(
          envelope + 1e-9,
        );
      }
      expect(Math.abs(wobbleOffset(kind, ms - 1)!)).toBeLessThan(amp * 0.01);
    }
  });

  it("leans first towards the walk direction", () => {
    expect(wobbleOffset("rustle", 30, 1)!).toBeGreaterThan(0);
    expect(wobbleOffset("rustle", 30, -1)!).toBeLessThan(0);
  });

  it("moves whole pixels, a few at most, and the tree shake lasts longer", () => {
    for (const kind of KINDS)
      for (let t = 0; t < WOBBLES[kind].ms; t += 7) {
        const px = wobblePixels(kind, t, 1);
        expect(Number.isInteger(px)).toBe(true);
        expect(Math.abs(px)).toBeLessThanOrEqual(2);
      }
    expect(wobblePixels("tree", WOBBLES.tree.ms)).toBe(0);
    expect(WOBBLES.tree.ms).toBeGreaterThan(WOBBLES.rustle.ms);
  });
});

describe("splitRow", () => {
  it("keeps a tree's trunk base in the part that stays put", () => {
    // An 80 px tree with its trunk base on row 79 (the sheet's anchor).
    const row = splitRow("tree", 80);
    expect(row).toBe(48);
    expect(79).toBeGreaterThanOrEqual(row);
  });

  it("counts from the first painted row", () => {
    // A 28 px weed frame painted from row 19: rows 19 to 23 move, 24 to 27 stay.
    expect(splitRow("rustle", 28, 19)).toBe(24);
    expect(splitRow("rustle", 28, 27)).toBe(27);
  });

  it("leaves at least one row in each part", () => {
    for (const kind of KINDS)
      for (const h of [2, 3, 16, 80]) {
        const row = splitRow(kind, h);
        expect(row).toBeGreaterThanOrEqual(1);
        expect(row).toBeLessThanOrEqual(h - 1);
      }
  });
});

describe("TouchTracker", () => {
  it("fires on entry only, not every frame standing", () => {
    const t = new TouchTracker();
    expect(t.enter(["w:1,1"])).toEqual(["w:1,1"]);
    expect(t.enter(["w:1,1"])).toEqual([]);
    expect(t.enter(["w:1,1"])).toEqual([]);
    expect(t.enter(["w:1,1", "wood:a"])).toEqual(["wood:a"]);
  });

  it("fires again after stepping off and back on", () => {
    const t = new TouchTracker();
    t.enter(["w:1,1"]);
    expect(t.enter(["w:2,1"])).toEqual(["w:2,1"]);
    expect(t.enter(["w:1,1"])).toEqual(["w:1,1"]);
    expect(t.enter([])).toEqual([]);
    expect(t.enter(["w:1,1"])).toEqual(["w:1,1"]);
  });
});

describe("Wobbles", () => {
  it("steps live wobbles, ends them once, then costs nothing", () => {
    const w = new Wobbles();
    w.start("w:1,1", "rustle", 1000, 1);
    w.start("t:4,4", "tree", 1000, -1);
    let s = w.step(1100);
    expect(s.moving.map(([k]) => k).sort()).toEqual(["t:4,4", "w:1,1"]);
    expect(s.ended).toEqual([]);
    s = w.step(1000 + WOBBLES.rustle.ms);
    expect(s.ended).toEqual(["w:1,1"]);
    expect(s.moving.map(([k]) => k)).toEqual(["t:4,4"]);
    s = w.step(1000 + WOBBLES.tree.ms);
    expect(s.ended).toEqual(["t:4,4"]);
    expect(w.size).toBe(0);
    expect(w.step(5000)).toEqual({ moving: [], ended: [] });
  });

  it("restarts a wobble touched again", () => {
    const w = new Wobbles();
    w.start("w:1,1", "rustle", 0);
    w.start("w:1,1", "rustle", 300);
    const s = w.step(400);
    expect(s.ended).toEqual([]);
    expect(w.has("w:1,1")).toBe(true);
  });

  it("drops a wobble whose sprite is gone", () => {
    const w = new Wobbles();
    w.start("b:2,2", "bush", 0);
    w.drop("b:2,2");
    expect(w.size).toBe(0);
  });
});

describe("bendBands (note 119 step 12.19)", () => {
  it("covers every row once, top to bottom", () => {
    for (const off of [-3, -2, -1, 0, 1, 2, 3]) {
      const bands = bendBands(10, 58, off);
      expect(bands[0]!.from).toBe(10);
      expect(bands[bands.length - 1]!.to).toBe(58);
      for (let i = 1; i < bands.length; i++)
        expect(bands[i]!.from).toBe(bands[i - 1]!.to);
    }
  });

  it("moves the top row the full offset and keeps the bottom row still", () => {
    for (let off = -MAX_OFFSET; off <= MAX_OFFSET; off++) {
      const bands = bendBands(0, 40, off);
      expect(bands[0]!.dx).toBe(off);
      expect(bands[bands.length - 1]!.dx).toBe(0);
    }
  });

  it("bends in whole pixel steps of one, never more, towards the base", () => {
    const bands = bendBands(4, 52, 3);
    expect(bands.map((b) => b.dx)).toEqual([3, 2, 1, 0]);
    const left = bendBands(4, 52, -2);
    expect(left.map((b) => b.dx)).toEqual([-2, -1, 0]);
  });

  it("is one still band at rest", () => {
    expect(bendBands(0, 30, 0)).toEqual([{ from: 0, to: 30, dx: 0 }]);
  });

  it("moves most of a canopy: the still base is its lowest part", () => {
    const [top, still] = [bendBands(0, 50, 1)[0]!, bendBands(0, 50, 1)[1]!];
    expect(top.to - top.from).toBeGreaterThan(still.to - still.from);
  });

  it("gives nothing for no rows", () => {
    expect(bendBands(5, 5, 2)).toEqual([]);
  });
});

describe("the crown's lean (note 146 G9)", () => {
  const wind = new WindField(7, 1200, 800);
  const feet = [
    [100, 100],
    [116, 100],
    [400, 300],
    [900, 640],
  ] as const;
  const series = (x: number, y: number, weather: string) =>
    Array.from({ length: 6000 }, (_, i) => wind.crown(i * 100, x, y, weather));

  it("is deterministic from the seed and the tree", () => {
    const again = new WindField(7, 1200, 800);
    for (const [x, y] of feet)
      expect(series(x, y, "stormy")).toEqual(
        Array.from({ length: 6000 }, (_, i) =>
          again.crown(i * 100, x, y, "stormy"),
        ),
      );
  });

  it("gives each tree its own time, and more motion in rain and storm", () => {
    const calm = feet.map(([x, y]) => series(x, y, "sunny"));
    expect(calm[0]).not.toEqual(calm[1]);
    const moving = (w: string) =>
      feet.reduce(
        (n, [x, y]) => n + series(x, y, w).filter((l) => l).length,
        0,
      );
    expect(moving("sunny")).toBeGreaterThan(0);
    expect(moving("sunny")).toBeLessThan(moving("rainy"));
    expect(moving("rainy")).toBeLessThan(moving("stormy"));
  });

  it("stands a bare winter crown still, not the needle trees", () => {
    expect(crownStill("tree-oak-grown-winter")).toBe(true);
    expect(crownStill("tree-fruit-apple-grown-winter")).toBe(true);
    expect(crownStill("tree-pine-grown-winter")).toBe(false);
    expect(crownStill("tree-oak-grown-spring")).toBe(false);
  });
});

describe("the ripple down a crown (note 163)", () => {
  // Saplings to big trees: the rows from the top of the paint to the trunk.
  const spans = [4, 7, 12, 22, 40, 64];
  const cases = spans.flatMap((span) =>
    Array.from({ length: 60 }, (_, seed) => {
      const lean = {
        start: 0,
        ms: 3000 + 30 * seed,
        dir: seed % 2 ? (1 as const) : (-1 as const),
        full: seed % 3 !== 0,
      };
      return { span, lean, steps: rippleSteps(5, 5 + span, lean, seed) };
    }),
  );
  const rowsOf = (bands: { from: number; to: number; dx: number }[]) =>
    bands.flatMap((b) => Array<number>(b.to - b.from).fill(b.dx));

  it("never tears: whole rows, neighbours at most 1 px apart", () => {
    for (const { span, lean, steps } of cases)
      for (const { bands } of steps) {
        const rows = rowsOf(bands);
        expect(rows).toHaveLength(span);
        expect(bands[0]!.from).toBe(5);
        rows.forEach((dx, i) => {
          expect([0, lean.dir]).toContain(dx);
          expect(Math.abs(dx - (rows[i - 1] ?? dx))).toBeLessThanOrEqual(1);
        });
      }
  });

  it("starts at the top row and returns to rest within the lean's time", () => {
    for (const { lean, steps } of cases) {
      expect(steps[0]!.at).toBe(0);
      expect(steps[0]!.bands[0]).toMatchObject({ from: 5, dx: lean.dir });
      const end = steps[steps.length - 1]!;
      expect(end.bands.every((b) => b.dx === 0)).toBe(true);
      expect(end.at).toBeLessThanOrEqual(lean.ms);
      expect(rippleAt(steps, end.at)).toBeUndefined();
    }
  });

  it("keeps the lowest rows still and stops some leans part way", () => {
    for (const { span, lean, steps } of cases) {
      const share = lean.full ? CROWN.stillFrom : CROWN.topShare;
      const reach = Math.max(1, Math.round(span * share));
      const moved = new Set(
        steps.flatMap((s) =>
          rowsOf(s.bands).flatMap((dx, i) => (dx ? [i] : [])),
        ),
      );
      expect(Math.max(...moved)).toBe(reach - 1);
      expect(reach).toBeLessThan(span);
    }
  });

  it("runs down and back in about a second, with a short hold between", () => {
    for (const { span, lean, steps } of cases) {
      if (!lean.full || span < 12) continue;
      const moved = steps.map((s) => rowsOf(s.bands).filter((d) => d).length);
      const most = Math.max(...moved);
      const there = moved.indexOf(most);
      const hold = steps[there + 1]!.at - steps[there]!.at;
      expect(steps[there]!.at).toBeGreaterThan(500);
      expect(steps[there]!.at).toBeLessThan(1100);
      expect(hold).toBeGreaterThanOrEqual(500);
      expect(hold).toBeLessThanOrEqual(1500);
    }
  });

  it("is uneven, in clumps, not a straight sweep, and in few pieces", () => {
    const big = cases.filter((c) => c.span === 40 && c.lean.full);
    // A ragged edge: some step has a still clump above a moved one.
    expect(big.some((c) => c.steps.some((s) => s.bands.length > 3))).toBe(true);
    for (const c of cases)
      for (const s of c.steps) expect(s.bands.length).toBeLessThanOrEqual(5);
    const sizes = new Set(
      big.flatMap((c) =>
        c.steps.slice(1).map((s, i) => {
          const before = rowsOf(c.steps[i]!.bands);
          return rowsOf(s.bands).filter((dx, r) => dx !== before[r]).length;
        }),
      ),
    );
    expect(sizes.size).toBeGreaterThan(2);
  });

  it("is deterministic from its seed", () => {
    const lean = { start: 0, ms: 3200, dir: 1 as const, full: true };
    expect(rippleSteps(0, 40, lean, 3)).toEqual(rippleSteps(0, 40, lean, 3));
    expect(rippleSteps(0, 40, lean, 3)).not.toEqual(
      rippleSteps(0, 40, lean, 4),
    );
  });

  it("stands a crown of one row still", () => {
    const lean = { start: 0, ms: 3200, dir: 1 as const, full: true };
    expect(rippleAt(rippleSteps(0, 1, lean, 1), 500)).toBeUndefined();
  });
});
