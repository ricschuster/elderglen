import { describe, expect, it } from "vitest";
import {
  pivotShift,
  TouchTracker,
  WOBBLES,
  Wobbles,
  wobbleAngle,
  type TouchKind,
} from "../src/core/touchmotion";

const KINDS: TouchKind[] = ["rustle", "bush", "tree"];

describe("wobbleAngle", () => {
  it("starts at rest, moves, and ends at its length", () => {
    for (const kind of KINDS) {
      const { ms } = WOBBLES[kind];
      expect(wobbleAngle(kind, 0)).toBe(0);
      expect(Math.abs(wobbleAngle(kind, ms * 0.2)!)).toBeGreaterThan(0.1);
      expect(wobbleAngle(kind, ms)).toBeUndefined();
      expect(wobbleAngle(kind, ms + 1)).toBeUndefined();
      expect(wobbleAngle(kind, -1)).toBeUndefined();
    }
  });

  it("decays: never past its envelope, and near 0 at the end", () => {
    for (const kind of KINDS) {
      const { ms, amp } = WOBBLES[kind];
      for (let t = 0; t < ms; t += 5) {
        const envelope = amp * (1 - t / ms) ** 1.5;
        expect(Math.abs(wobbleAngle(kind, t)!)).toBeLessThanOrEqual(
          envelope + 1e-9,
        );
      }
      expect(Math.abs(wobbleAngle(kind, ms - 1)!)).toBeLessThan(amp * 0.01);
    }
  });

  it("leans first towards the walk direction", () => {
    expect(wobbleAngle("rustle", 30, 1)!).toBeGreaterThan(0);
    expect(wobbleAngle("rustle", 30, -1)!).toBeLessThan(0);
  });

  it("keeps the numbers small: a few px at the tip, the tree shake longer", () => {
    // A 16 px weed's tip and an 80 px tree's crown move a few pixels at most.
    const tip = (h: number, deg: number) => h * Math.sin((deg * Math.PI) / 180);
    expect(tip(16, WOBBLES.rustle.amp)).toBeLessThan(4);
    expect(tip(80, WOBBLES.tree.amp)).toBeLessThan(3);
    expect(WOBBLES.tree.ms).toBeGreaterThan(WOBBLES.rustle.ms);
  });
});

describe("pivotShift", () => {
  const turn = (p: { x: number; y: number }, deg: number) => {
    const r = (deg * Math.PI) / 180;
    return {
      x: p.x * Math.cos(r) - p.y * Math.sin(r),
      y: p.x * Math.sin(r) + p.y * Math.cos(r),
    };
  };

  it("keeps a tree's trunk base where it was while the picture turns", () => {
    const base = { x: 3, y: -1 }; // the trunk base, off the picture's foot
    for (const deg of [-1.6, 0.7, 1.6, 12]) {
      const { dx, dy } = pivotShift(base, deg);
      const after = turn(base, deg);
      expect(after.x + dx).toBeCloseTo(base.x, 9);
      expect(after.y + dy).toBeCloseTo(base.y, 9);
    }
  });

  it("moves nothing for a pivot at the origin or no turn", () => {
    expect(pivotShift({ x: 0, y: 0 }, 10)).toEqual({ dx: 0, dy: 0 });
    const { dx, dy } = pivotShift({ x: 5, y: -7 }, 0);
    expect(dx).toBeCloseTo(0, 12);
    expect(dy).toBeCloseTo(0, 12);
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
