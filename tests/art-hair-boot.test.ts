import { describe, expect, it } from "vitest";
import { BODY_IDS } from "../src/core/body";
import { HAIR_STYLES } from "../src/core/look";
import { villagerHairPairs } from "../src/core/villager-look";
import { artSheets, hairSheets } from "../src/scenes/art-sheets";

// Note 121: only hair-short is eager at boot; the hairstyles the villagers wear are loaded
// on demand (`hairSheets`), and no other style is bundled into the boot set.
describe("people hair sheets at boot", () => {
  it("loads hair-short for every body and no other hairstyle eagerly", () => {
    // The ten player bodies and the two child bodies, back and front.
    const hair = artSheets()
      .map((s) => s.name)
      .filter((n) => n.startsWith("people-") && n.includes("-hair-"));
    expect(hair.length).toBe(24);
    expect(hair.every((n) => n.includes("-hair-short-"))).toBe(true);
  });
  it("finds a back and a front sheet for every style the player may pick, on every body", async () => {
    const pairs = BODY_IDS.flatMap((body) =>
      HAIR_STYLES.map((s) => ({ body, style: s.id })),
    ).filter((p) => p.style !== "short");
    expect(await hairSheets(pairs)).toHaveLength(pairs.length * 2);
  });
  it("finds a back and a front sheet for every villager style", async () => {
    const pairs = villagerHairPairs().filter((p) => p.style !== "short");
    const sheets = await hairSheets(pairs);
    const names = new Set(sheets.map((s) => s.name));
    for (const p of pairs)
      for (const part of ["back", "front"])
        expect(names, `${p.body} ${p.style} ${part}`).toContain(
          `people-${p.body}-hair-${p.style}-${part}`,
        );
  });
});
