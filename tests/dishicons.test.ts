import { describe, expect, it } from "vitest";
import sheet from "../art/items/items-dishes.json";
import materials from "../art/items/items-materials.json";
import minerals from "../art/items/items-minerals.json";
import dishes from "../src/content/dishes.json";
// `core/items` sits in an import cycle that loads only when it is entered from here.
import "../src/core/save";
import { iconKey } from "../src/scenes/art";
import { goodKey } from "../src/scenes/art-goods";

describe("dish icons", () => {
  it("every dish has a picture in the dishes sheet", () => {
    const names = new Set(sheet.names);
    const missing = dishes
      .filter(
        (d) => iconKey(d.id) !== goodKey(d.id) || !names.has(goodKey(d.id)),
      )
      .map((d) => d.id);
    expect(missing).toEqual([]);
  });

  it("the garden pot and the refined crystal have pictures too", () => {
    expect(iconKey("garden-pot")).toBe("icon-good-garden-pot");
    expect(materials.names).toContain("icon-good-garden-pot");
    expect(iconKey("refined-crystal")).toBe("icon-refined-crystal");
    expect(minerals.names).toContain("icon-refined-crystal");
  });
});
