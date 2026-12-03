import { describe, expect, it } from "vitest";
import { ALL_CROPS } from "../src/core/crops";
import {
  CORN_CROPS,
  CROP_SETS,
  GRAIN_CROPS,
  RIPE_COLOURS,
  ROOT_CROPS,
  cropLookKey,
  cropSetOf,
  cropStageKey,
  cropTintKey,
  lightnessOf,
  paleness,
  ripeCropKey,
  ripeRamp,
  tintStepOf,
} from "../src/core/croplook";

describe("generic crop looks (note 119 step 11.4)", () => {
  it("gives every crop a set and a ripe colour", () => {
    for (const c of ALL_CROPS) {
      expect(RIPE_COLOURS[c.id], c.id).toMatch(/^#[0-9a-f]{6}$/);
      expect(["leaf", "root", "corn", "grain"]).toContain(cropSetOf(c.id));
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

  it("draws corn and wheat from the stalk sets (note 119 step 12.2)", () => {
    expect(cropSetOf("corn")).toBe("corn");
    expect(cropSetOf("wheat")).toBe("grain");
    expect(cropStageKey("corn", 0, true, "spring")).toBe(
      "crop-spring-corn-0-wet",
    );
    expect(cropTintKey("grain", "spring")).toBe("crop-spring-grain-3-tint");
    expect(cropLookKey("wheat", 2, false, "spring")).toBe(
      "crop-spring-grain-2",
    );
    expect(cropLookKey("corn", 3, false, "spring")).toBe(
      ripeCropKey("corn", "spring"),
    );
    expect(CROP_SETS).toEqual(["leaf", "root", "corn", "grain"]);
    const ids = ALL_CROPS.map((c) => c.id);
    for (const id of [...CORN_CROPS, ...GRAIN_CROPS]) expect(ids).toContain(id);
    // No crop is on two lists, and only the listed ones leave the leaf set.
    const listed = [...ROOT_CROPS, ...CORN_CROPS, ...GRAIN_CROPS];
    expect(new Set(listed).size).toBe(listed.length);
    for (const c of ALL_CROPS)
      if (!listed.includes(c.id)) expect(cropSetOf(c.id)).toBe("leaf");
  });

  it("keeps a dark rim on pale ripe colours, by lightness not by crop", () => {
    const rim = (id: string) => lightnessOf(ripeRamp(id)[0]!);
    const base = (id: string) => lightnessOf(ripeRamp(id)[3]!);
    // Every pale crop (cauliflower, garlic, parsnip, ...) has a near black rim ...
    const pale = ALL_CROPS.filter((c) => paleness(ripeRamp(c.id)[3]!) > 0.5);
    expect(pale.map((c) => c.id)).toEqual(
      expect.arrayContaining(["cauliflower", "garlic", "parsnip"]),
    );
    for (const c of pale) {
      expect(rim(c.id), c.id).toBeLessThan(0.3);
      // Mid dark, not near black, and the body steps stay pale.
      expect(rim(c.id), c.id).toBeGreaterThan(0.1);
      expect(lightnessOf(ripeRamp(c.id)[2]!), c.id).toBeGreaterThan(0.4);
    }
    // ... a long way under the colour, and the rim is never lighter than a darker
    // crop's.
    expect(base("cauliflower") - rim("cauliflower")).toBeGreaterThan(0.5);
    for (const c of ALL_CROPS) expect(rim(c.id), c.id).toBeLessThan(base(c.id));
    // A dark colour is left as it was, and the ramp still rises step by step.
    expect(paleness(ripeRamp("eggplant")[3]!)).toBe(0);
    expect(ripeRamp("tomato")[0]).toEqual([
      0xd9 + Math.round((20 - 0xd9) * 0.72),
      0x43 + Math.round((10 - 0x43) * 0.72),
      0x2f + Math.round((24 - 0x2f) * 0.72),
    ]);
    for (const c of ALL_CROPS) {
      const ls = ripeRamp(c.id).map(lightnessOf);
      for (let i = 1; i < ls.length; i++)
        expect(ls[i]!, c.id).toBeGreaterThanOrEqual(ls[i - 1]!);
    }
  });
});
