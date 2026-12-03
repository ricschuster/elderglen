import { describe, expect, it } from "vitest";
import {
  exitBox,
  exitKeeps,
  REACH_X,
  REACH_Y,
  SOLID,
} from "../src/core/southexit";

const TS = 16;
const AX = 13;
const AY = 3;

function kept(px: number, py: number): boolean {
  return exitKeeps(AX, AY, px, py, TS);
}

describe("south exit ground mask (note 119 step 12.12)", () => {
  it("is solid at the arrival and about it", () => {
    expect(kept(AX * TS + 8, AY * TS + 8)).toBe(true);
    expect(kept((AX + 3) * TS, (AY + 3) * TS)).toBe(true);
  });

  it("is empty at and past the reach", () => {
    expect(kept((AX + REACH_X + 1) * TS, AY * TS)).toBe(false);
    expect(kept(AX * TS, (AY + REACH_Y + 1) * TS)).toBe(false);
  });

  it("fades: some pixels in the band are kept and some not, thinning outwards", () => {
    const share = (r0: number, r1: number) => {
      let on = 0;
      let all = 0;
      for (let py = 0; py < 400; py++)
        for (let px = 0; px < 400; px++) {
          const dx = (px + 0.5) / TS - (AX + 0.5);
          const dy = (py + 0.5) / TS - (AY + 0.5);
          const r = Math.hypot(dx / REACH_X, dy / REACH_Y);
          if (r < r0 || r >= r1) continue;
          all++;
          if (kept(px, py)) on++;
        }
      return on / all;
    };
    const inner = share(SOLID, 0.8);
    const outer = share(0.9, 1);
    expect(inner).toBeGreaterThan(outer);
    expect(inner).toBeGreaterThan(0.5);
    expect(inner).toBeLessThan(1);
    expect(outer).toBeLessThan(0.3);
  });

  it("is stable", () => {
    expect(kept(150, 90)).toBe(kept(150, 90));
  });

  it("boxes the patch inside the map", () => {
    const b = exitBox(AX, AY, 100, 70);
    expect(b.x0).toBe(AX - REACH_X - 1);
    expect(b.y0).toBe(0);
    expect(b.x1).toBe(AX + REACH_X + 1);
    expect(b.y1).toBe(AY + REACH_Y + 1);
    expect(exitBox(0, 0, 5, 5)).toEqual({ x0: 0, y0: 0, x1: 4, y1: 4 });
  });
});
