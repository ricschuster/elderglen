import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import furniture from "../src/content/furniture.json";
import hats from "../src/content/hats.json";
import { isGiftRibbon } from "../src/scenes/art-ribbons";

const names = (path: string) =>
  (JSON.parse(readFileSync(path, "utf8")) as { names: string[] }).names;

describe("the heart gifts' pictures (note 143)", () => {
  it("has a placed cell for each of the 30 keepsakes", () => {
    const cells = names("art/placed/placed-furniture.json");
    const tokens = furniture.filter((d) => d.id.endsWith("-token"));
    expect(tokens).toHaveLength(30);
    for (const t of tokens) expect(cells).toContain(`furniture-${t.id}`);
  });

  it("has an icon for each of the 30 ribbons and no other hat", () => {
    const ribbons = hats.filter((h) => isGiftRibbon(h.id));
    expect(ribbons).toHaveLength(30);
    expect(names("art/items/items-ribbons.json").sort()).toEqual(
      ribbons.map((h) => `icon-${h.id}`).sort(),
    );
  });
});
