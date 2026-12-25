import { describe, expect, it } from "vitest";
import sheet from "../art/items/items-dishes.json";
import dishes from "../src/content/dishes.json";
// `core/items` sits in an import cycle that loads only when it is entered from here.
import "../src/core/save";
import { iconKey } from "../src/scenes/art";
import { goodKey } from "../src/scenes/art-goods";

/** Dishes still to be drawn (note 146 G4). Take an id out when its picture is in the sheet. */
const NOT_DRAWN = [
  "jam-tart",
  "farmhouse-stew",
  "healing-broth",
  "runners-porridge",
  "camp-scramble",
  "honeyed-milk",
  "tower-tonic",
  "dilly-supper",
  "korvi-supper",
  "maren-supper",
  "marl-supper",
  "rundahl-supper",
  "rushie-supper",
  "thalwen-supper",
  "wren-supper",
];

describe("dish icons", () => {
  it("every dish has a picture in the dishes sheet, but for the listed ones", () => {
    const names = new Set(sheet.names);
    const missing = dishes
      .filter(
        (d) => iconKey(d.id) !== goodKey(d.id) || !names.has(goodKey(d.id)),
      )
      .map((d) => d.id);
    expect(missing.sort()).toEqual([...NOT_DRAWN].sort());
  });
});
