import { describe, expect, it } from "vitest";
import { FURNITURE } from "../src/core/furniture";
import { HATS } from "../src/core/hats";
import { itemTip } from "../src/core/itemtip";
import { VILLAGERS } from "../src/core/villagers";

/** The heart gifts (note 145): a keepsake at 8 hearts and a ribbon at 10, for all thirty people. */
const people = VILLAGERS.map((v) => v.id);
const keepsake = (who: string) =>
  FURNITURE.find((f) => f.id === `${who}-token`);
const ribbon = (who: string) => HATS.find((h) => h.id === `${who}-ribbon`);

describe("the heart gifts", () => {
  it("has both gifts for everybody, each with a name of its own", () => {
    expect(people).toHaveLength(30);
    const names = people.flatMap((w) => [keepsake(w)?.name, ribbon(w)?.name]);
    expect(names).not.toContain(undefined);
    expect(new Set(names).size).toBe(60);
    for (const n of names) expect(n).not.toMatch(/Token$|^\S+'s Ribbon$/);
  });

  it("keeps the names short enough for the tip box and the lists", () => {
    for (const w of people)
      for (const n of [keepsake(w)!.name, ribbon(w)!.name])
        expect(n.length, n).toBeLessThanOrEqual(24);
  });

  it("tells what each keepsake is in the item tip", () => {
    for (const w of people) {
      const text = keepsake(w)!.description!;
      expect(text, w).toBeTruthy();
      expect(text.length, w).toBeLessThanOrEqual(100);
      expect(itemTip(`${w}-token`).text).toBe(text);
    }
    expect(itemTip("furniture-catalogue").text).toBe("Not for sale.");
  });
});
