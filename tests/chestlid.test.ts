import { describe, expect, it } from "vitest";
import {
  LID_MS,
  LID_OPEN,
  LID_TOTAL,
  lidFrame,
  lidKeys,
} from "../src/core/chestlid";

describe("the chest lid swing", () => {
  it("opens through the six in-betweens in about half a second", () => {
    expect(LID_MS).toHaveLength(6);
    expect(LID_TOTAL).toBe(500);
    expect(lidFrame(true, 0)).toBe(1);
    expect(lidFrame(true, 99)).toBe(1);
    expect(lidFrame(true, 100)).toBe(2);
    expect(lidFrame(true, 499)).toBe(6);
    expect(lidFrame(true, 500)).toBe(LID_OPEN);
    expect(lidFrame(true, 99999)).toBe(LID_OPEN);
  });
  it("closes by playing the same frames backwards", () => {
    expect(lidFrame(false, 0)).toBe(6);
    expect(lidFrame(false, 99)).toBe(6);
    expect(lidFrame(false, 100)).toBe(5);
    expect(lidFrame(false, 499)).toBe(1);
    expect(lidFrame(false, 500)).toBe(0);
  });
  it("names the still, paint and trim textures of a frame", () => {
    expect(lidKeys("big-chest", 0)).toEqual({
      still: "chest-big-chest",
      paint: "chest-big-chest-paint",
      trim: "chest-big-chest-trim",
    });
    expect(lidKeys("chest", 3).still).toBe("chest-lid-chest-3");
    expect(lidKeys("stone-chest", LID_OPEN).trim).toBe(
      "chest-open-stone-chest-trim",
    );
  });
});
