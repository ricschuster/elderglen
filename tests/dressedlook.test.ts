import { describe, expect, it } from "vitest";
import { PANTS, SHIRTS } from "../src/core/clothes";
import { Wardrobe } from "../src/core/hats";
import { DEFAULT_LOOK, dressedLook } from "../src/core/look";

describe("the look with worn clothes (note 146 G32)", () => {
  it("takes the colours of the worn shirt and trousers, and gives them back", () => {
    const w = new Wardrobe();
    const [shirt, pants] = [SHIRTS[0]!, PANTS[0]!];
    expect(dressedLook(DEFAULT_LOOK, w)).toEqual(DEFAULT_LOOK);
    w.addPiece("shirt", shirt.id);
    w.addPiece("pants", pants.id);
    w.wearPiece("shirt", shirt.id);
    w.wearPiece("pants", pants.id);
    expect(dressedLook(DEFAULT_LOOK, w)).toMatchObject({
      shirt: shirt.color,
      pants: pants.color,
    });
    w.wearPiece("shirt", undefined);
    expect(dressedLook(DEFAULT_LOOK, w).shirt).toBe(DEFAULT_LOOK.shirt);
  });

  it("shows the dye over the piece's own colour", () => {
    const w = new Wardrobe();
    const id = SHIRTS[0]!.id;
    w.addPiece("shirt", id);
    w.wearPiece("shirt", id);
    w.setTint("shirt", id, { h: 120, s: 1, v: 1 });
    expect(dressedLook(DEFAULT_LOOK, w).shirt).toBe("#00ff00");
  });
});
