import { describe, expect, it } from "vitest";
import { FURNITURE, furnitureById, styleOfPeople } from "../src/core/furniture";
import { DEFAULT_LOOK, PEOPLES, bodyOf } from "../src/core/look";
import { newGame } from "../src/core/save";
import { houseFrame } from "../src/core/house";

describe("start furniture follows the player's people (note 133, ruling 4)", () => {
  for (const people of PEOPLES) {
    it(`${people} starts with a full set in its own style`, () => {
      const look = { ...DEFAULT_LOOK, body: bodyOf(people, false) };
      const g = newGame(undefined, undefined, look);
      const ids = [
        ...g.furniture.stash,
        ...g.furniture.save().placed.map((p) => p.id),
      ];
      const style = styleOfPeople(people);
      for (const kind of [
        "bed",
        "hearth",
        "table",
        "chair",
        "rug",
        "window",
        "plant",
      ]) {
        const found = ids.filter((id) => {
          const f = furnitureById(id);
          return f?.kind === kind && f.style === style;
        });
        expect(found.length, `${people} ${kind}`).toBeGreaterThanOrEqual(1);
      }
      expect(ids).toContain("oriel-keepsake");
      expect(FURNITURE.length).toBeGreaterThan(0);
    });
  }
});

describe("the start hearth stands under the chimney (note 135 I2b)", () => {
  it("is a placed, movable piece on the old built-in hearth tile", () => {
    const g = newGame();
    const [x, y] = houseFrame(16, 13);
    const hearth = g.furniture
      .save()
      .placed.find((p) => furnitureById(p.id)?.kind === "hearth");
    expect([hearth?.x, hearth?.y]).toEqual([x, y]);
  });
});
