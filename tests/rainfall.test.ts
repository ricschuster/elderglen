import { describe, expect, it } from "vitest";
import {
  dropAt,
  dropCount,
  newDrop,
  rainKind,
  RAIN,
  type RainView,
} from "../src/core/rainfall";

const view: RainView = { x: 320, y: 200, width: 640, height: 360 };
const drops = (t: number, v: RainView = view, n = 300) =>
  Array.from({ length: n }, (_, i) => dropAt(i, t, v, "rain"));

describe("rainfall", () => {
  it("falls in rain and storms only", () => {
    expect(rainKind("rainy")).toBe("rain");
    expect(rainKind("stormy")).toBe("storm");
    expect(rainKind("sunny")).toBeUndefined();
    expect(rainKind("snowy")).toBeUndefined();
  });

  it("sizes the pool to the view, heavier in a storm, with a ceiling", () => {
    const small = { x: 0, y: 0, width: 320, height: 180 };
    expect(dropCount(view, "rain")).toBeGreaterThan(dropCount(small, "rain"));
    expect(dropCount(view, "storm")).toBeGreaterThan(dropCount(view, "rain"));
    const huge = { x: 0, y: 0, width: 9000, height: 9000 };
    expect(dropCount(huge, "storm")).toBe(RAIN.maxDrops);
  });

  it("falls down its slant to the landing spot, on whole pixels", () => {
    let seen = 0;
    for (let i = 0; i < 100; i++) {
      const a = dropAt(i, 1000, view, "rain");
      const b = dropAt(i, 1030, view, "rain");
      if (a.phase !== "fall" || b.phase !== "fall") continue;
      if (a.landX !== b.landX || a.landY !== b.landY) continue;
      seen++;
      expect(Number.isInteger(a.x) && Number.isInteger(a.y)).toBe(true);
      expect(b.y).toBeGreaterThan(a.y);
      expect(b.x).toBeGreaterThanOrEqual(a.x);
      expect(a.landY - a.y).toBeLessThanOrEqual(RAIN.height);
    }
    expect(seen).toBeGreaterThan(20);
  });

  it("splashes where it landed, through each frame in turn", () => {
    const frames: number[] = [];
    const d = newDrop();
    for (let i = 0; i < 20 && frames.length === 0; i++) {
      let falling = false;
      for (let t = 0; t < 2000; t += 5) {
        dropAt(i, t, view, "rain", d);
        if (d.phase === "splash" && falling) {
          expect([d.x, d.y]).toEqual([d.landX, d.landY]);
          if (frames.at(-1) !== d.frame) frames.push(d.frame);
        }
        if (d.phase === "fall") {
          if (frames.length > 0) break;
          falling = true;
        }
      }
    }
    expect(frames).toEqual([0, 1, 2]);
  });

  it("keeps drops in the world when the view moves", () => {
    const moved = { ...view, x: view.x + 3, y: view.y + 2 };
    const before = drops(5000);
    const after = drops(5000, moved);
    const same = before.filter(
      (d, i) => d.landX === after[i]!.landX && d.landY === after[i]!.landY,
    );
    expect(same.length).toBeGreaterThan(before.length * 0.9);
  });

  it("wraps every landing spot into the region round the view", () => {
    for (const d of drops(123_456)) {
      expect(d.landX).toBeGreaterThanOrEqual(view.x - RAIN.margin);
      expect(d.landX).toBeLessThan(view.x + view.width + 100);
      expect(d.landY).toBeGreaterThanOrEqual(view.y - RAIN.margin);
      expect(d.landY).toBeLessThan(view.y + view.height + RAIN.height + 40);
    }
  });
});
