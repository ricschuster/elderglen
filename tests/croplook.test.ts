import { describe, expect, it } from "vitest";
import { ALL_CROPS } from "../src/core/crops";
import {
  RIPE_COLOURS,
  ROOT_CROPS,
  cropLookKey,
  cropSetOf,
  cropStageKey,
  cropTintKey,
  ripeCropKey,
  ripeRamp,
  tintStepOf,
} from "../src/core/croplook";

describe("generic crop looks (note 119 step 11.4)", () => {
  it("gives every crop a set and a ripe colour", () => {
    for (const c of ALL_CROPS) {
      expect(RIPE_COLOURS[c.id], c.id).toMatch(/^#[0-9a-f]{6}$/);
      expect(["leaf", "root"]).toContain(cropSetOf(c.id));
    }
    const ids = ALL_CROPS.map((c) => c.id);
    for (const id of ROOT_CROPS) expect(ids).toContain(id);
    for (const id of Object.keys(RIPE_COLOURS)) expect(ids).toContain(id);
  });

  it("draws roots from the root set and the rest from the leaf set", () => {
    expect(cropSetOf("parsnip")).toBe("root");
    expect(cropSetOf("beet")).toBe("root");
    expect(cropSetOf("tomato")).toBe("leaf");
    expect(cropSetOf("tulip")).toBe("leaf");
    expect(cropSetOf("unknown-crop")).toBe("leaf");
  });

  it("maps the four stages to the sheet's keys, the sown stage wet or dry", () => {
    expect(cropStageKey("leaf", 0, false, "spring")).toBe("crop-spring-leaf-0");
    expect(cropStageKey("leaf", 0, true, "spring")).toBe(
      "crop-spring-leaf-0-wet",
    );
    expect(cropStageKey("root", 2, true, "spring")).toBe("crop-spring-root-2");
    expect(cropStageKey("root", 9, false, "spring")).toBe("crop-spring-root-3");
    expect(cropTintKey("root", "spring")).toBe("crop-spring-root-3-tint");
    expect(cropLookKey("potato", 1, true, "spring")).toBe("crop-spring-root-1");
    expect(cropLookKey("potato", 0, true, "spring")).toBe(
      "crop-spring-root-0-wet",
    );
    expect(cropLookKey("tomato", 3, false, "spring")).toBe(
      ripeCropKey("tomato", "spring"),
    );
  });

  it("builds a ramp round the crop's colour, dark rim to glint", () => {
    const ramp = ripeRamp("tomato");
    expect(ramp).toHaveLength(6);
    expect(ramp[3]).toEqual([0xd9, 0x43, 0x2f]);
    const light = (c: number[]) => c[0]! + c[1]! + c[2]!;
    for (let i = 1; i < ramp.length; i++)
      expect(light(ramp[i]!)).toBeGreaterThan(light(ramp[i - 1]!));
    // The rim stays dark, so the outline still reads.
    expect(light(ramp[0]!)).toBeLessThan(200);
    expect(ripeRamp("unknown-crop")[3]).toEqual([0xe0, 0xc0, 0x40]);
  });

  it("reads a mask pixel's step from its red channel", () => {
    expect([0, 51, 102, 153, 204, 255].map(tintStepOf)).toEqual([
      0, 1, 2, 3, 4, 5,
    ]);
    expect(tintStepOf(300)).toBe(5);
  });
});
