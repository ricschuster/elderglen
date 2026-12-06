import { describe, expect, it } from "vitest";
import { WHEEL_FRAMES, wheelFrame, wheelKey } from "../src/core/millwheel";

describe("sawmill water wheel loop (note 126 WH1)", () => {
  it("steps through all frames and wraps", () => {
    const seen = new Set<number>();
    for (let t = 0; t < 2000; t += 20) seen.add(wheelFrame(t));
    expect([...seen].sort()).toEqual([0, 1, 2, 3, 4, 5, 6, 7]);
    expect(wheelFrame(0)).toBe(0);
    expect(wheelFrame((WHEEL_FRAMES / 7) * 1000 + 1)).toBe(0);
  });

  it("is calm: a frame holds for over 100 ms", () => {
    expect(wheelFrame(100)).toBe(wheelFrame(140));
  });

  it("names the season's sheet keys", () => {
    expect(wheelKey(3, "spring")).toBe("mill-wheel-spring-3");
    expect(wheelKey(3, "winter")).toBe("mill-wheel-winter-3");
  });
});
