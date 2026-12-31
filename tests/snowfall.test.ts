import { describe, expect, it } from "vitest";
import type { RainView } from "../src/core/rainfall";
import {
  flakeAt,
  flakeCount,
  newFlake,
  SNOW,
  snows,
} from "../src/core/snowfall";

const view: RainView = { x: 320, y: 200, width: 640, height: 360 };
const flakes = (t: number, v: RainView = view, n = 300) =>
  Array.from({ length: n }, (_, i) => flakeAt(i, t, v));

describe("snowfall", () => {
  it("falls in snow only", () => {
    expect(snows("snowy")).toBe(true);
    expect(snows("rainy")).toBe(false);
    expect(snows("stormy")).toBe(false);
    expect(snows("sunny")).toBe(false);
  });

  it("sizes the pool to the view, with a ceiling", () => {
    const small = { x: 0, y: 0, width: 320, height: 180 };
    expect(flakeCount(view)).toBeGreaterThan(flakeCount(small));
    const huge = { x: 0, y: 0, width: 9000, height: 9000 };
    expect(flakeCount(huge)).toBe(SNOW.maxFlakes);
  });

  it("mixes sizes of one to three pixels, each flake keeping its own", () => {
    const now = flakes(0).map((f) => f.size);
    expect(new Set(now)).toEqual(new Set([1, 2, 3]));
    expect(flakes(98_765).map((f) => f.size)).toEqual(now);
  });

  it("drifts down slowly on whole pixels, swaying both ways", () => {
    const speeds = new Set<number>();
    let left = 0;
    let right = 0;
    for (let i = 0; i < 100; i++) {
      const a = flakeAt(i, 1000, view);
      const b = flakeAt(i, 1500, view);
      if (a.phase !== "fall" || b.phase !== "fall") continue;
      if (a.landX !== b.landX || a.landY !== b.landY) continue;
      expect(Number.isInteger(a.x) && Number.isInteger(a.y)).toBe(true);
      expect(b.y).toBeGreaterThan(a.y);
      expect(b.y - a.y).toBeLessThanOrEqual(20);
      expect(a.landY - a.y).toBeLessThanOrEqual(SNOW.height);
      speeds.add(b.y - a.y);
      if (b.x < a.x) left++;
      if (b.x > a.x) right++;
    }
    expect(speeds.size).toBeGreaterThan(3);
    expect(left).toBeGreaterThan(5);
    expect(right).toBeGreaterThan(5);
  });

  it("appears, lands on its spot and fades out there", () => {
    const f = newFlake();
    let landed = 0;
    let last = 1;
    let fell = false;
    for (let t = 0; t < 20_000; t += 10) {
      flakeAt(3, t, view, f);
      if (f.phase === "fall") {
        if (landed > 0) break;
        if (f.alpha < 1) fell = true;
      }
      if (f.phase === "fade" && fell) {
        expect([f.x, f.y]).toEqual([f.landX, f.landY]);
        expect(f.alpha).toBeLessThanOrEqual(last);
        last = f.alpha;
        landed++;
      }
    }
    expect(landed).toBeGreaterThan(20);
    expect(last).toBeLessThan(0.05);
  });

  it("keeps flakes in the world when the view moves", () => {
    const moved = { ...view, x: view.x + 3, y: view.y + 2 };
    const before = flakes(5000);
    const after = flakes(5000, moved);
    const same = before.filter(
      (f, i) => f.x === after[i]!.x && f.y === after[i]!.y,
    );
    expect(same.length).toBeGreaterThan(before.length * 0.9);
  });

  it("wraps every landing spot into the region round the view", () => {
    for (const f of flakes(123_456)) {
      expect(f.landX).toBeGreaterThanOrEqual(view.x - SNOW.margin);
      expect(f.landX).toBeLessThan(view.x + view.width + SNOW.margin);
      expect(f.landY).toBeGreaterThanOrEqual(view.y - SNOW.margin);
      expect(f.landY).toBeLessThan(view.y + view.height + SNOW.height + 40);
    }
  });
});
