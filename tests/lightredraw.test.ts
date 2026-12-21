import { describe, expect, it } from "vitest";
import { LightRedraw, type DrawnLight } from "../src/core/lightredraw";

const lamp: DrawnLight = { x: 3, y: 4, radius: 5 };
const ring: DrawnLight = { x: 1.5, y: 2.25, radius: 3, worn: true };
type Args = Parameters<LightRedraw["changed"]>;
const base: Args = ["farm", 10, 20, 320, 180, 0x202040, [lamp, ring]];

function drawn(): LightRedraw {
  const r = new LightRedraw();
  r.changed(...base);
  return r;
}

describe("LightRedraw", () => {
  it("draws the first time, then not while nothing changes", () => {
    const r = new LightRedraw();
    expect(r.changed(...base)).toBe(true);
    expect(r.changed(...base)).toBe(false);
    expect(
      r.changed("farm", 10, 20, 320, 180, 0x202040, [{ ...lamp }, ring]),
    ).toBe(false);
  });

  it("draws again when any input changes, once", () => {
    const changes: Args[] = [
      ["mine-10", 10, 20, 320, 180, 0x202040, [lamp, ring]],
      ["farm", 11, 20, 320, 180, 0x202040, [lamp, ring]],
      ["farm", 10, 21, 320, 180, 0x202040, [lamp, ring]],
      ["farm", 10, 20, 322, 180, 0x202040, [lamp, ring]],
      ["farm", 10, 20, 320, 182, 0x202040, [lamp, ring]],
      ["farm", 10, 20, 320, 180, 0x202041, [lamp, ring]],
      ["farm", 10, 20, 320, 180, 0x202040, [lamp]],
      ["farm", 10, 20, 320, 180, 0x202040, [lamp, ring, lamp]],
      ["farm", 10, 20, 320, 180, 0x202040, [ring, lamp]],
      ["farm", 10, 20, 320, 180, 0x202040, [{ ...lamp, x: 4 }, ring]],
      ["farm", 10, 20, 320, 180, 0x202040, [{ ...lamp, y: 5 }, ring]],
      ["farm", 10, 20, 320, 180, 0x202040, [{ ...lamp, radius: 6 }, ring]],
      ["farm", 10, 20, 320, 180, 0x202040, [lamp, { ...ring, worn: false }]],
    ];
    for (const args of changes) {
      const r = drawn();
      expect(r.changed(...args)).toBe(true);
      expect(r.changed(...args)).toBe(false);
    }
  });

  it("draws again after invalidate", () => {
    const r = drawn();
    r.invalidate();
    expect(r.changed(...base)).toBe(true);
    expect(r.changed(...base)).toBe(false);
  });
});
