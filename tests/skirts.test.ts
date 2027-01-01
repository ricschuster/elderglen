import { describe, expect, it } from "vitest";
import cropData from "../src/content/crops.json";
import { BODY_IDS } from "../src/core/body";
import { isSkirt, PANTS } from "../src/core/clothes";
import { wearId, wearParts } from "../src/core/hats";
import { itemTip } from "../src/core/itemtip";
import {
  DEFAULT_LOOK,
  dressedLook,
  type PlayerLook,
  startingLook,
  tintHex,
} from "../src/core/look";
import { GameRoomWorld } from "../src/core/roomworld";
import { deserialize, newGame, serialize } from "../src/core/save";
import { SPOOL } from "../src/core/tailoring";
import { takeOffItem } from "../src/core/wear";
import { clothLayers, legsUnderSkirt } from "../src/core/wearpic";
import { hasLayer } from "../src/scenes/art-sheets";

const SHIRT = "#b83f6f";
const look: PlayerLook = { ...DEFAULT_LOOK, body: "human-f", shirt: SHIRT };
const farm = (l = look) => newGame(undefined, "shared", l);
const SKIRTS = PANTS.filter((p) => isSkirt(p.id));

/** Every part of two colours within 3 of 255. */
const near = (a: string, b: string) =>
  [1, 3, 5].every(
    (i) =>
      Math.abs(
        parseInt(a.slice(i, i + 2), 16) - parseInt(b.slice(i, i + 2), 16),
      ) <= 3,
  );
const skirtColour = (item: string | undefined) => {
  const p = wearParts(item!)!;
  expect(p).toMatchObject({ kind: "pants", id: "plain-skirt" });
  return tintHex(p.tint!);
};

/** A version 4 save of a farmer and a guest, with the old wardrobe shape. */
function oldSave(wardrobe: object, l = look): string {
  const g = farm(l);
  g.players.add("p2", 0);
  const raw = JSON.parse(serialize(g));
  raw.version = 4;
  raw.wardrobe = wardrobe;
  for (const p of raw.players) p.wardrobe = {};
  return JSON.stringify(raw);
}

describe("skirts (note 170)", () => {
  it("has four, each sewn from a crop nothing else uses, with a picture on every body", () => {
    expect(SKIRTS).toHaveLength(4);
    for (const s of SKIRTS) {
      const rows = SPOOL.filter((r) => r.id === s.id);
      expect(rows, s.id).toHaveLength(1);
      const { item, kind } = rows[0]!;
      expect(kind).toBe("pants");
      expect(SPOOL.filter((r) => r.item === item)).toHaveLength(1);
      expect(
        cropData.some((c) => c.id === item),
        item,
      ).toBe(true);
      expect(itemTip(wearId("pants", s.id), 0).kind).toBe("Skirt");
      for (const b of BODY_IDS)
        expect(hasLayer(b, `wear-${s.id}`), `${b} ${s.id}`).toBe(true);
    }
  });

  it("starts a new farmer in one, in the shirt's colour, which comes off", () => {
    for (const shirt of [SHIRT, "#3f6fb8", "#101418", "#f8f4e9"]) {
      const g = farm({ ...look, shirt });
      const now = dressedLook(g.look, g.wardrobe);
      expect(near(skirtColour(g.wardrobe.wornItem("pants")), shirt)).toBe(true);
      expect(now).toMatchObject({ shirt, legs: look.pants });
      expect(startingLook(g.look)).toEqual({ ...now, pants: shirt });
    }
    const g = farm();
    expect(takeOffItem(g, "pants")).toBeUndefined();
    expect(dressedLook(g.look, g.wardrobe)).toEqual(g.look);
    expect(farm(DEFAULT_LOOK).wardrobe.pantsWorn).toBeUndefined();
    expect(startingLook(DEFAULT_LOOK)).toBe(DEFAULT_LOOK);
  });

  it("starts a guest who joins in one too", () => {
    const w = new GameRoomWorld(farm());
    w.admit("p2", "Ann");
    w.addPlayer("p2", "Ann");
    const item = w.g.players.get("p2").wardrobe.wornItem("pants");
    expect(near(skirtColour(item), SHIRT)).toBe(true);
  });

  it("gives an old save's farmer and guest one, once only", () => {
    const g = deserialize(oldSave({}))!;
    for (const p of g.players.each())
      expect(near(skirtColour(p.wardrobe.wornItem("pants")), SHIRT)).toBe(true);
    for (const p of g.players.each()) p.wardrobe.setWorn("pants", undefined);
    const again = deserialize(serialize(g))!;
    for (const p of again.players.each())
      expect(p.wardrobe.pantsWorn).toBeUndefined();
  });

  it("takes the colour of a worn shirt, and leaves worn trousers and other bodies alone", () => {
    const red = { h: 0, s: 0.8, v: 0.7 };
    const g = deserialize(
      oldSave({
        shirts: ["plain-shirt"],
        shirtWorn: "plain-shirt",
        tints: { "shirt:plain-shirt": red },
      }),
    )!;
    expect(near(skirtColour(g.wardrobe.wornItem("pants")), tintHex(red))).toBe(
      true,
    );
    const t = deserialize(
      oldSave({ pants: ["rust-trousers"], pantsWorn: "rust-trousers" }),
    )!;
    expect(t.wardrobe.wornItem("pants")).toBe("pants:rust-trousers");
    expect(t.wardrobe.hasPiece("pants", "plain-skirt")).toBe(false);
    const m = deserialize(oldSave({}, DEFAULT_LOOK))!;
    expect(m.wardrobe.pantsWorn).toBeUndefined();
  });

  it("draws farmers in the whole cut and other people as before", () => {
    const has = (l: string) => hasLayer("human-f", l);
    expect(clothLayers({}, has)).toEqual({
      shirt: "shirt",
      trousers: "trousers",
    });
    expect(clothLayers({ farmer: true }, has)).toEqual({
      shirt: "wear-base-shirt",
      trousers: "wear-base-trousers",
    });
    expect(
      clothLayers({ farmer: true }, (l) => hasLayer("human-m", l)),
    ).toEqual({ shirt: "shirt", trousers: "trousers" });
  });

  it("puts the farmer's trousers on the legs only", () => {
    const px = (...c: number[][]) => new Uint8ClampedArray(c.flat());
    const skirt = px([0x17, 0x0f, 0x0b, 255], [9, 9, 9, 255], [0, 0, 0, 0]);
    const blue = [0, 0, 200, 255];
    legsUnderSkirt(skirt, px(blue, blue, blue));
    expect(skirt).toEqual(px(blue, [9, 9, 9, 255], [0, 0, 0, 0]));
  });
});
