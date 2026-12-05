import { existsSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { BODY_IDS } from "../src/core/body";
import { bodyLayers, FACE_ITEMS, type FaceItem } from "../src/scenes/art-body";
import { artSheets } from "../src/scenes/art-sheets";

// Note 121, package A1: the eye layer is drawn on every body; the nine face items are
// exported per body but not loaded at boot (the picker package loads the chosen one).
const BODIES = [...BODY_IDS, "halfling-child-m", "halfling-child-f"];

describe("people eye layer and face items", () => {
  it("loads the eye layer for every body and no face item at boot", () => {
    const names = artSheets().map((s) => s.name);
    for (const b of BODIES) expect(names).toContain(`people-${b}-eyes`);
    expect(names.filter((n) => n.includes("-acc-"))).toEqual([]);
  });
  it("exports every face item on every body", () => {
    for (const b of BODIES)
      for (const item of Object.keys(FACE_ITEMS))
        expect(
          existsSync(`art/people/${b}/people-${b}-acc-${item}.png`),
          `${b} ${item}`,
        ).toBe(true);
  });
  it("puts the eyes over the body and a face item under or over the hair front", () => {
    expect(bodyLayers("short").slice(1, 3)).toEqual(["body", "eyes"]);
    for (const [item, at] of Object.entries(FACE_ITEMS)) {
      const layers = bodyLayers("bob", item as FaceItem);
      const i = layers.indexOf(`acc-${item}`);
      const hair = layers.indexOf("hair-bob-front");
      expect(at === "under" ? i < hair : i > hair, item).toBe(true);
      expect(i).toBeGreaterThan(layers.indexOf("shirt"));
    }
  });
});
