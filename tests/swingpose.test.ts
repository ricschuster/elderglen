import { describe, expect, it } from "vitest";
import { swingArc } from "../src/core/swingfx";
import {
  CHOP_MS,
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
  it("raises the tool for a blink, then strikes with the dip, on every side", () => {
    for (const d of DIRS) {
      const up = swingPose("chop", d, 0)!;
      expect(up.dip).toBe(false);
      const p = swingPose("chop", d, CHOP_MS.wind)!;
      expect(up.hand[1]).toBeLessThan(p.hand[1]);
      expect(p.dip).toBe(true);
      expect(p.flip).toBe(d === "left");
      expect(p.behind).toBe(d === "up");
      expect(swingPose("chop", d, CHOP_MS.hit)!.dip).toBe(false);
    }
  });

  it("raises the tool again only while Use is held, and waits up for the next hit", () => {
    expect(swingPose("chop", "right", CHOP_MS.rest)).toBeUndefined();
    const mid = swingPose("chop", "right", CHOP_MS.rest, true)!;
    const up = swingPose("chop", "right", 400, true)!;
    const hit = swingPose("chop", "right", CHOP_MS.wind)!;
    expect(up.angle).toBeLessThan(mid.angle);
    expect(mid.angle).toBeLessThan(hit.angle);
    expect(swingPose("chop", "right", 450, true)).toEqual(up);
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
