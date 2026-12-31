import { describe, expect, it } from "vitest";
import {
  CANS,
  canView,
  type ChopTool,
  HEADS,
  metalRamp,
  toolView,
} from "../src/core/swingart";
import { swingArc } from "../src/core/swingfx";
import {
  CHOP_MS,
  POUR,
  POUR_MS,
  pourDrops,
  ROD_MS,
  rodPose,
  swingPose,
  SWEEP_STEPS,
  weaponSwing,
} from "../src/core/swingpose";

const DIRS = ["down", "right", "up", "left"] as const;

describe("swingPose", () => {
  it("waits with the tool up, comes over and lands with the body bent, on every side", () => {
    for (const d of DIRS) {
      const up = swingPose("chop", d, 0)!;
      expect(up).toEqual(swingPose("chop", d, CHOP_MS.up - 1));
      expect(up.dip).toBe(0);
      const p = swingPose("chop", d, CHOP_MS.over)!;
      expect(up.hand[1]).toBeLessThan(p.hand[1]);
      expect(p.dip).toBe(2);
      expect(p.flip).toBe(d === "left");
      expect(p.behind).toBe(d === "up");
      expect(up.behind).toBe(false);
      expect(swingPose("chop", d, CHOP_MS.hit)!.dip).toBe(1);
    }
  });

  it("keeps both hands on the hoe, axe and pickaxe, and one on the rest", () => {
    for (const d of DIRS) {
      for (let t = 0; t < 400; t += 5)
        expect(swingPose("chop", d, t, true)!.two).toBe(true);
      expect(swingPose("sweep", d, 0)!.two).toBe(false);
      // The can takes both hands only when seen from the front or back.
      expect(swingPose("pour", d, 0)!.two).toBe(d === "down" || d === "up");
    }
  });

  it("raises the tool again only while Use is held, and waits up for the next hit", () => {
    expect(swingPose("chop", "right", CHOP_MS.rest)).toBeUndefined();
    const back = swingPose("chop", "right", CHOP_MS.rest, true)!;
    const up = swingPose("chop", "right", 399, true)!;
    const hit = swingPose("chop", "right", CHOP_MS.over)!;
    expect(up.angle).toBeLessThan(back.angle);
    expect(back.angle).toBeLessThan(hit.angle);
    // The next blow starts from the same pose.
    expect(swingPose("chop", "right", 0)).toEqual(up);
  });

  it("ends after the hit when the farmer walks off", () => {
    expect(swingPose("chop", "down", 60, true, true)).toBeDefined();
    expect(swingPose("chop", "down", CHOP_MS.hit, true, true)).toBeUndefined();
    expect(swingPose("pour", "down", 120, false, true)).toBeUndefined();
  });

  it("sweeps with the weapon's arc and for as long", () => {
    for (const d of DIRS) {
      const arc = swingArc("blade", d)!;
      const deg = (r: number) => Math.round((r * 180) / Math.PI);
      const seen = (a: number) => (d === "left" ? 180 - a : a);
      expect(seen(swingPose("sweep", d, 0)!.angle)).toBe(deg(arc.from));
      expect(seen(swingPose("sweep", d, arc.ms - 1)!.angle)).toBe(deg(arc.to));
      expect(swingPose("sweep", d, arc.ms)).toBeUndefined();
      const steps = new Set<number>();
      for (let t = 0; t < arc.ms; t++)
        steps.add(swingPose("sweep", d, t)!.angle);
      expect(steps.size).toBe(SWEEP_STEPS);
    }
  });

  it("maps weapon families, holds the rod, and lets drops fall only while pouring", () => {
    expect(weaponSwing("sling")).toBe("sling");
    expect(weaponSwing("blade")).toBe("sweep");
    expect(rodPose("right", true).angle).not.toBe(
      rodPose("right", false).angle,
    );
    expect(swingPose("rod", "right", 0)).toEqual(rodPose("right", true));
    expect(swingPose("rod", "right", ROD_MS)).toBeUndefined();
    expect(pourDrops(0).length).toBeGreaterThan(0);
    expect(pourDrops(POUR_MS.pour)).toEqual([]);
  });
});

describe("hoe, axe and pickaxe seen along the swing", () => {
  const TOOLS: ChopTool[] = ["hoe", "axe", "pickaxe"];
  const times = [0, CHOP_MS.up, CHOP_MS.over, CHOP_MS.hit];

  it("gives every phase a view facing down and up, and none from the side", () => {
    for (const t of times) {
      for (const d of ["down", "up"] as const) {
        const p = swingPose("chop", d, t)!;
        expect(p.view).toBeDefined();
        expect(p.reach).toBeGreaterThan(0);
      }
      for (const d of ["left", "right"] as const) {
        const p = swingPose("chop", d, t)!;
        expect(p.view).toBeUndefined();
        expect(p.reach).toBeUndefined();
      }
    }
  });

  it("draws heads of even rows, so they sit centred on the handle", () => {
    for (const t of TOOLS)
      for (const rows of Object.values(HEADS[t]))
        for (const row of rows) {
          expect(row.length).toBe(rows[0]!.length);
          expect(row.length % 2).toBe(0);
          expect(row).toMatch(/^[.oabcde]+$/);
          // As far in from the left as from the right.
          expect(row.search(/[^.]/)).toBe(
            [...row].reverse().join("").search(/[^.]/),
          );
        }
  });

  it("reaches as far as the pose says, up or down", () => {
    const ramp = ["0", "1", "2", "3", "4", "5"];
    for (const t of TOOLS) {
      const up = toolView(t, "raised", -90, 14, ramp).map((c) => c.y);
      expect(Math.min(...up)).toBe(-14);
      const down = toolView(t, "struck", 90, 14, ramp).map((c) => c.y);
      expect(Math.max(...down)).toBe(13);
    }
  });

  it("takes a tier's tones from the same spots on its icon", () => {
    const plain = ["#000000", "", "#222222", "#222222", "#9e4120", "#eeeeee"];
    const tier = ["#110000", "", "#330000", "#330000", "#9e4120", "#ff0000"];
    expect(metalRamp(plain, tier)).toEqual(["#110000", "#330000", "#ff0000"]);
  });
});

describe("the watering can facing down or up", () => {
  const ramp = ["0", "1", "2", "3", "4"];

  it("pours, then levels, with both hands round the middle", () => {
    for (const d of ["down", "up"] as const) {
      const pour = swingPose("pour", d, 0)!;
      const level = swingPose("pour", d, POUR_MS.pour)!;
      expect([pour.can, level.can]).toEqual(["pour", "level"]);
      expect(pour.hand[0]).toBe(7);
      expect(pour.grip).toBeGreaterThan(0);
      expect(pour.behind).toBe(d === "up");
      expect(swingPose("pour", d, POUR_MS.level)).toBeUndefined();
    }
  });

  it("leaves the side view as it was", () => {
    for (const d of ["left", "right"] as const)
      for (const [ms, key] of [
        [0, "pour"],
        [POUR_MS.pour, "level"],
      ] as const) {
        const p = swingPose("pour", d, ms)!;
        expect([...p.hand, p.angle]).toEqual(POUR.right[key]);
        expect(p.can).toBeUndefined();
        expect(p.grip).toBeUndefined();
        expect(p.two).toBe(false);
      }
  });

  it("draws rows of one width in the five tones, with the water leaving the can", () => {
    for (const d of ["down", "up"] as const)
      for (const v of ["pour", "level"] as const) {
        const { rows, left, top, rose } = CANS[d][v];
        for (const row of rows) {
          expect(row.length).toBe(rows[0]!.length);
          expect(row).toMatch(/^[.oabcd]+$/);
        }
        const px = canView(d, v, ramp);
        expect(Math.min(...px.map((c) => c.x))).toBeGreaterThanOrEqual(left);
        expect(Math.min(...px.map((c) => c.y))).toBe(top);
        expect(px.some((c) => c.x === rose.x && c.y === rose.y)).toBe(true);
      }
  });

  it("pours from below the hands towards the viewer, and from above them facing away", () => {
    expect(CANS.down.pour.rose.y).toBeGreaterThan(0);
    expect(CANS.up.pour.rose.y).toBeLessThan(0);
  });
});

describe("facing away, every tool stays on the middle line", () => {
  it("holds the swung tools and the can straight, in both hands", () => {
    for (let t = 0; t < 400; t += 5) {
      for (const p of [
        swingPose("chop", "up", t, true),
        swingPose("pour", "up", t),
      ]) {
        if (!p) continue;
        expect([p.hand[0], p.angle, p.two]).toEqual([7, -90, true]);
        // The elbows mirror each other round the body's middle.
        expect(p.elbows[0]![0] + p.elbows[1]![0]).toBe(14);
        expect(p.elbows[0]![1]).toBe(p.elbows[1]![1]);
      }
    }
  });

  it("lands lower than it was raised", () => {
    const far = (ms: number) => {
      const p = swingPose("chop", "up", ms)!;
      return p.hand[1] + p.dip - p.reach!;
    };
    expect(far(CHOP_MS.over)).toBeGreaterThan(far(CHOP_MS.up));
    expect(far(CHOP_MS.up)).toBeGreaterThan(far(0));
  });

  it("draws the can's spout and rose the same on both sides", () => {
    for (const v of ["pour", "level"] as const)
      for (const row of CANS.up[v].rows) {
        const shape = row.replace(/[^.]/g, "#");
        expect(shape).toBe([...shape].reverse().join(""));
      }
  });
});
