import { describe, expect, it } from "vitest";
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
