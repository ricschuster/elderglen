import { describe, expect, it } from "vitest";
import { coverStep, TITLE_H, TITLE_W, titleZoom } from "../src/core/titleview";

describe("the title picture", () => {
  it("covers every window with the smallest whole step", () => {
    for (const [w, h] of [
      [640, 360],
      [960, 540],
      [1120, 630],
      [1920, 1080],
      [800, 1200],
      [2560, 1440],
    ] as const) {
      const s = coverStep(w, h);
      expect(Number.isInteger(s)).toBe(true);
      expect(TITLE_W * s).toBeGreaterThanOrEqual(w);
      expect(TITLE_H * s).toBeGreaterThanOrEqual(h);
      const less = s - 1;
      expect(TITLE_W * less < w || TITLE_H * less < h).toBe(true);
    }
  });

  it("grows the buttons on a big window and never shrinks a larger UI size", () => {
    expect(titleZoom(1, 1120, 630)).toBe(1);
    expect(titleZoom(1, 1920, 1080)).toBe(2);
    expect(titleZoom(1.5, 1440, 810)).toBe(1.5);
    expect(titleZoom(0.8, 768, 432)).toBe(0.8);
  });
});
