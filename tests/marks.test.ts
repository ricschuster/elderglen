import { describe, expect, it } from "vitest";
import { barFill, MARKS, parseHint } from "../src/core/marks";

const short = (line: string) =>
  parseHint(line).map(
    (p) =>
      `${p.keys.map((k) => k.label ?? k.mark.replace("key-", "")).join("+")}|${p.words}`,
  );

describe("parseHint", () => {
  it("reads a plain help line", () => {
    expect(short("Arrows: move   Enter: wear   Esc: close")).toEqual([
      "arrows|move",
      "enter|wear",
      "esc|close",
    ]);
  });

  it("reads several keys for one word, and two spaces between parts", () => {
    expect(
      short("Up and Down: move  J or Esc: close  1-5: press  Tab: side"),
    ).toEqual(["updown|move", "J+esc|close", "1-5|press", "Tab|side"]);
  });

  it("drops what is about the pointer and keeps the key", () => {
    expect(
      short(
        "Drag, Up and Down, or the wheel: scroll (1 of 9)   Tap or Enter: open   Space or press and hold: fill",
      ),
    ).toEqual(["updown|scroll (1 of 9)", "enter|open", "space|fill"]);
    expect(
      short(
        "Tap a pack item to donate one.   Wheel or swipe: scroll.   Hold or right-click: split",
      ),
    ).toEqual([]);
  });

  it("shows one axis of arrows as its own cap", () => {
    expect(
      short("Up and Down: pick   Left and Right: page   Up, Down, Left: go"),
    ).toEqual(["updown|pick", "leftright|page", "arrows|go"]);
  });

  it("keeps words that name no key", () => {
    expect(short("The road to Evenglade is open.")).toEqual([
      "|The road to Evenglade is open.",
    ]);
  });
});

describe("barFill", () => {
  it("fills in whole art pixels", () => {
    expect(barFill(50, 100, 100)).toBe(48);
    expect(barFill(0, 100, 100)).toBe(0);
  });

  it("shows a little for anything, and is full only at the max", () => {
    expect(barFill(1, 10000, 100)).toBe(4);
    expect(barFill(999, 1000, 100)).toBe(96);
    expect(barFill(1200, 1000, 100)).toBe(100);
    expect(barFill(1, 0, 100)).toBe(0);
  });
});

describe("MARKS", () => {
  it("names each picture once", () => {
    expect(new Set(MARKS).size).toBe(MARKS.length);
  });
});
