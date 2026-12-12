import { describe, expect, it } from "vitest";
import { seedOf, WindField } from "../src/core/ambient";
import {
  SMOKE,
  smokeAmount,
  smokePuff,
  WINDOW_GLOW,
  windowGlow,
} from "../src/core/cottagelook";
import { nightDepth } from "../src/core/clock";
import { shadowShape } from "../src/core/shadow";

const SEED = seedOf("farm");

describe("chimney smoke", () => {
  it("is the same every time for the same seed", () => {
    for (let t = 0; t < 20000; t += 313)
      for (let i = 0; i < SMOKE.puffs; i++)
        expect(smokePuff(SEED, i, t, 0.4)).toEqual(smokePuff(SEED, i, t, 0.4));
    expect(smokePuff(SEED, 1, 5000)).not.toEqual(smokePuff(SEED + 1, 1, 5000));
  });

  it("gives whole pixels and no negative zero", () => {
    for (let t = 0; t < 40000; t += 97)
      for (let i = 0; i < SMOKE.puffs; i++) {
        const p = smokePuff(SEED, i, t, Math.sin(t / 900));
        expect(Number.isInteger(p.x)).toBe(true);
        expect(Number.isInteger(p.y)).toBe(true);
        expect(Object.is(p.x, -0)).toBe(false);
        expect(Object.is(p.y, -0)).toBe(false);
      }
  });

  it("rises, grows and fades through a puff's life, then starts again low", () => {
    // Puff 0 starts a cycle at t = 0: follow it for one cycle.
    const life = Array.from({ length: 20 }, (_, k) =>
      smokePuff(SEED, 0, (k / 20) * SMOKE.riseMs),
    );
    for (let k = 1; k < life.length; k++) {
      expect(life[k]!.y).toBeLessThanOrEqual(life[k - 1]!.y);
      expect(life[k]!.frame).toBeGreaterThanOrEqual(life[k - 1]!.frame);
    }
    expect(life[0]!.y).toBe(0);
    expect(life[19]!.y).toBeLessThanOrEqual(-SMOKE.rise * 0.9);
    expect(life[0]!.frame).toBe(0);
    expect(life[19]!.frame).toBe(2);
    // Fades in from nothing, peaks early, and is nearly gone at the top.
    const alphas = life.map((p) => p.alpha);
    expect(alphas[0]).toBe(0);
    expect(Math.max(...alphas)).toBeLessThanOrEqual(SMOKE.maxAlpha);
    expect(alphas[19]!).toBeLessThan(alphas[3]! * 0.4);
    expect(Math.max(...alphas)).toBeGreaterThan(0.3);
    expect(smokePuff(SEED, 0, SMOKE.riseMs).y).toBe(0);
  });

  it("keeps puffs spread through the cycle, never all at one height", () => {
    const ys = new Set<number>();
    for (let i = 0; i < SMOKE.puffs; i++) ys.add(smokePuff(SEED, i, 1234).y);
    expect(ys.size).toBe(SMOKE.puffs);
  });

  it("drifts with the wind: the gust's way, more the higher a puff has climbed", () => {
    const t = SMOKE.riseMs * 0.9; // puff 0 is high
    const calm = smokePuff(SEED, 0, t, 0);
    const east = smokePuff(SEED, 0, t, 1);
    const west = smokePuff(SEED, 0, t, -1);
    expect(east.x).toBeGreaterThan(calm.x);
    expect(west.x).toBeLessThan(calm.x);
    expect(east.x - calm.x).toBeLessThanOrEqual(SMOKE.wind);
    expect(east.x - calm.x).toBeGreaterThanOrEqual(5);
    // A low puff hardly moves.
    const low = smokePuff(SEED, 0, SMOKE.riseMs * 0.05, 1).x;
    const lowCalm = smokePuff(SEED, 0, SMOKE.riseMs * 0.05, 0).x;
    expect(Math.abs(low - lowCalm)).toBeLessThanOrEqual(1);
  });

  it("follows the wind field's gust west to east and east to west", () => {
    const wind = new WindField(SEED, 1920, 1280);
    const ts = [] as number[];
    for (let t = 0; t < 3 * wind.cycle; t += 200) ts.push(t);
    const at = (t: number) => wind.strength(t, 1011, 124);
    const strong = ts.filter((t) => Math.abs(at(t)) > 0.8);
    expect(strong.length).toBeGreaterThan(0);
    for (const t of strong) {
      const high = SMOKE.riseMs * 0.9 - (t % SMOKE.riseMs) + t;
      const d =
        smokePuff(SEED, 0, high, at(t)).x - smokePuff(SEED, 0, high, 0).x;
      expect(Math.sign(d)).toBe(Math.sign(at(t)));
    }
  });

  it("is off out of hours and thins in and out at the edges", () => {
    expect(smokeAmount(5 * 60)).toBe(0);
    expect(smokeAmount(0)).toBe(0);
    expect(smokeAmount(24 * 60)).toBe(0);
    expect(smokeAmount(25 * 60)).toBe(0);
    expect(smokeAmount(6 * 60)).toBeGreaterThan(0);
    expect(smokeAmount(6 * 60)).toBeLessThan(0.2);
    expect(smokeAmount(6 * 60 + SMOKE.fadeMin)).toBe(1);
    expect(smokeAmount(12 * 60)).toBe(1);
    expect(smokeAmount(23 * 60 + 50)).toBeLessThan(0.5);
    expect(smokeAmount(23 * 60 + 50)).toBeGreaterThan(0);
  });
});

describe("lit windows", () => {
  it("are dark by day and until the dusk wash begins", () => {
    for (const m of [6 * 60, 12 * 60, 17 * 60, 18 * 60])
      expect(windowGlow(nightDepth("spring", m))).toBe(0);
    expect(windowGlow(0)).toBe(0);
    expect(windowGlow(WINDOW_GLOW.from)).toBe(0);
  });

  it("rise with the darkness and never fall as it deepens", () => {
    let last = 0;
    for (let d = 0; d <= 1.0001; d += 0.01) {
      const g = windowGlow(d);
      expect(g).toBeGreaterThanOrEqual(last);
      expect(g).toBeGreaterThanOrEqual(0);
      expect(g).toBeLessThanOrEqual(1);
      last = g;
    }
    expect(windowGlow(0.1)).toBeGreaterThan(0);
    expect(windowGlow(0.1)).toBeLessThan(windowGlow(0.2));
    expect(windowGlow(1)).toBe(1);
  });

  it("follow the sky's depth by the clock: lit by 18:45, full by 19:40", () => {
    expect(windowGlow(nightDepth("spring", 18 * 60 + 45))).toBeGreaterThan(0);
    expect(windowGlow(nightDepth("spring", 19 * 60))).toBeGreaterThan(0.2);
    expect(windowGlow(nightDepth("spring", 19 * 60 + 40))).toBe(1);
    expect(windowGlow(nightDepth("spring", 25 * 60))).toBe(1);
    expect(windowGlow(nightDepth("winter", 16 * 60 + 45))).toBe(1);
  });
});

describe("foot shadows", () => {
  it("are odd wide, wider than the foot, flat and symmetrical", () => {
    for (const foot of [4, 8, 12, 15, 26]) {
      const s = shadowShape(foot);
      expect(s.width % 2).toBe(1);
      expect(s.width).toBeGreaterThan(foot);
      expect(s.height).toBeGreaterThanOrEqual(3);
      expect(s.height).toBeLessThan(s.width / 2);
      expect(s.rows).toHaveLength(s.height);
      for (const r of s.rows) {
        expect(r.outer[0] + r.outer[1]).toBe(s.width - 1);
        if (r.inner) {
          expect(r.inner[0] + r.inner[1]).toBe(s.width - 1);
          expect(r.inner[0]).toBeGreaterThan(r.outer[0]);
        }
      }
    }
  });

  it("is widest in the middle row and has a darker middle band", () => {
    const s = shadowShape(12);
    const mid = s.rows[Math.floor(s.height / 2)]!;
    const top = s.rows[0]!;
    expect(mid.outer[1] - mid.outer[0]).toBeGreaterThanOrEqual(
      top.outer[1] - top.outer[0],
    );
    expect(mid.inner).toBeDefined();
  });
});
