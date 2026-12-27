import { describe, expect, it } from "vitest";
import { deviceWords } from "../src/core/keywords";

const sources = import.meta.glob<string>("../src/scenes/*.ts", {
  query: "?raw",
  import: "default",
  eager: true,
});

describe("the foot line of a screen", () => {
  it("is left alone for keys", () => {
    const line = "Arrows: move   Enter: buy   Esc: close";
    expect(deviceWords(line, false)).toBe(line);
  });

  it("says click, not tap, with a mouse", () => {
    expect(deviceWords("Tap or Enter: open", false)).toBe(
      "Click or Enter: open",
    );
  });

  it("names no key by touch, and keeps the touch way", () => {
    expect(deviceWords("Arrows: move   Enter: buy   Esc: close", true)).toBe(
      "",
    );
    expect(
      deviceWords(
        "Drag, Up and Down, or the wheel: scroll (1 of 9)   Left and Right: section   J or Esc: close   Tap or Enter: open   K: keep on screen",
        true,
      ),
    ).toBe("Drag: scroll (1 of 9)   Tap: open");
    expect(
      deviceWords("Tap a worn thing to take it off.   Esc or E: close", true),
    ).toBe("Tap a worn thing to take it off.");
  });

  it("holds for every foot line in the scenes", () => {
    const lines = Object.entries(sources).flatMap(([file, text]) =>
      [
        ...text.matchAll(
          /"([^"\n]*(?:Esc|Enter|Arrows|Up and down)[^"\n]*: [^"\n]*)"/g,
        ),
      ]
        .filter(() => !/Debug/.test(file))
        .map((m) => m[1] as string),
    );
    expect(lines.length).toBeGreaterThan(20);
    for (const l of lines)
      expect(deviceWords(l, true), l).not.toMatch(
        /\b(Esc|Enter|Arrows|Space)\b/,
      );
  });
});
