import { describe, expect, it } from "vitest";
import {
  headCrop,
  headTop,
  PORTRAIT_CROP,
  portraitOrigin,
  portraitScale,
} from "../src/core/portrait";

describe("portrait maths", () => {
  it("uses whole-number scales", () => {
    expect(portraitScale(48)).toBe(3);
    expect(portraitScale(88)).toBe(5);
    expect(portraitScale(5)).toBe(1);
  });
  it("centres the crop in the box", () => {
    const o = portraitOrigin(100, 50, 48);
    expect(o.scale).toBe(3);
    expect(o.x + PORTRAIT_CROP.x * 3).toBe(100);
    expect(o.y + PORTRAIT_CROP.y * 3).toBe(50);
  });
});

describe("portrait crop per height", () => {
  const frame = (top: number): Uint8ClampedArray => {
    const data = new Uint8ClampedArray(16 * 36 * 4);
    for (let y = top; y < 34; y++) data[(y * 16 + 7) * 4 + 3] = 255;
    return data;
  };
  it("finds the top of the head", () => {
    for (const top of [2, 8, 14]) expect(headTop(frame(top), 16)).toBe(top);
  });
  it("shows head and shoulders with room for hair", () => {
    expect(headCrop(14, 48)).toEqual({ x: 0, y: 11, w: 16, h: 16 });
    expect(headCrop(0, 48).y).toBe(0);
    expect(headCrop(35, 48).y).toBe(20);
  });
  it("shows the face alone in a small well", () => {
    expect(headCrop(6, 24)).toEqual({ x: 2, y: 7, w: 12, h: 12 });
  });
});
