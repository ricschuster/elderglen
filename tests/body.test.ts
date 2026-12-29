import { describe, expect, it } from "vitest";
import {
  BODY_IDS,
  CHILD_BODY_IDS,
  childBodyOf,
  bodyFrame,
  DEFAULT_BODY,
  parseBodyId,
  dirFromIndex,
  lookTones,
  recolourPixels,
  sheetCell,
  tone,
  WALK_FRAME_MS,
  hairUnderHat,
} from "../src/core/body";

describe("bodyFrame", () => {
  it("is idle when still or mounted", () => {
    expect(bodyFrame("up", false, 5000, false).name).toBe("up-0");
    expect(bodyFrame("left", true, 500, true).name).toBe("left-0");
  });
  it("cycles 0 1 2 3 at WALK_FRAME_MS a frame while walking", () => {
    const at = (ms: number) => bodyFrame("down", true, ms, false).frame;
    const t = WALK_FRAME_MS;
    expect([0, t - 1, t, 2 * t, 3 * t, 4 * t, 5 * t].map(at)).toEqual([
      0, 0, 1, 2, 3, 0, 1,
    ]);
  });
});

describe("sheetCell", () => {
  it("mirrors the right cell for left", () => {
    expect(
      sheetCell(bodyFrame("left", true, WALK_FRAME_MS, false), "hat"),
    ).toEqual({
      key: "people-human-m-hat-right-1",
      flip: true,
    });
    expect(
      sheetCell(bodyFrame("up", false, 0, false), "shirt", "elf-f").key,
    ).toBe("people-elf-f-shirt-up-0");
    expect(sheetCell(bodyFrame("up", false, 0, false), "shirt").flip).toBe(
      false,
    );
  });
  it("reads the wire direction", () => {
    expect(dirFromIndex(2)).toBe("left");
    expect(dirFromIndex(9)).toBe("down");
  });
});

describe("recolour", () => {
  it("puts the base colour at step 3 for cloth and step 4 for skin", () => {
    expect(lookTones("#3f6fb8", "c")[3]).toBe("#3f6fb8");
    expect(lookTones("#f0c8a0", "s")[4]).toBe("#f0c8a0");
    expect(lookTones("#3f6fb8", "c")[0]).toBe(tone("#3f6fb8", -0.72));
  });
  it("maps only the ramp pixels", () => {
    const from = ["#000001", "#000002"];
    const to = ["#ff0000", "#00ff00"];
    const d = new Uint8ClampedArray([0, 0, 2, 255, 9, 9, 9, 255, 0, 0, 1, 0]);
    recolourPixels(d, from, to);
    expect([...d]).toEqual([0, 255, 0, 255, 9, 9, 9, 255, 0, 0, 1, 0]);
  });
});

describe("bodies", () => {
  it("has ten ids, the default among them", () => {
    expect(BODY_IDS).toHaveLength(10);
    expect(new Set(BODY_IDS).size).toBe(10);
    expect(BODY_IDS).toContain(DEFAULT_BODY);
  });
  it("parses a body id, or gives the default", () => {
    expect(parseBodyId("dwarf-f")).toBe("dwarf-f");
    // The child bodies are villager-only: never parsed from a save or a URL.
    for (const c of CHILD_BODY_IDS) expect(parseBodyId(c)).toBe(DEFAULT_BODY);
    expect(childBodyOf("halfling-f")).toBe("halfling-child-f");
    expect(childBodyOf("elf-m")).toBeUndefined();
    expect(parseBodyId("orc-m")).toBe(DEFAULT_BODY);
    expect(parseBodyId("")).toBe(DEFAULT_BODY);
    expect(parseBodyId(null)).toBe(DEFAULT_BODY);
  });
});

describe("hair under a hat (note 150)", () => {
  it("goes down to the brim, the lowest row at full width, and stays below it", () => {
    // A 4 by 5 cell: a crown, a brim of two rows, a narrower underside, and hair everywhere.
    const rows = ["....", ".##.", "####", "####", ".##."];
    const hat = new Uint8ClampedArray(
      rows.flatMap((r) =>
        [...r].flatMap((c) => [9, 9, 9, c === "#" ? 255 : 0]),
      ),
    );
    const hair = new Uint8ClampedArray(4 * 5 * 4).fill(255);
    hairUnderHat(hair, hat, 4);
    expect([...hair].filter((v) => v).length).toBe(4 * 4);
    expect(hair[4 * 4 * 4]).toBe(255);
  });
});
