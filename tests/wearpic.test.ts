import { describe, expect, it } from "vitest";
import {
  BODY_IDS,
  hairUnderHat,
  headUnderHood,
  lookTones,
} from "../src/core/body";
import { DEFAULT_LOOK, dressedLook, tintHex, tryOn } from "../src/core/look";
import { HATS, Wardrobe } from "../src/core/hats";
import {
  clothLayers,
  dyeSharedHat,
  type HatFit,
  hatPlace,
  hatTrim,
} from "../src/core/wearpic";
import { artSheets, hasLayer, layerSheets } from "../src/scenes/art-sheets";

const hats = artSheets().find((s) => s.name === "people-hats")!;
const fit: HatFit = hats.file.fit!;

/** Opaque pixels of one grey, or clear ones, from rows of `#` and `.`. */
const cells = (rows: string[]) =>
  new Uint8ClampedArray(
    rows.flatMap((r) =>
      [...r].flatMap((c) => (c === "#" ? [9, 9, 9, 255] : [0, 0, 0, 0])),
    ),
  );
const seen = (d: Uint8ClampedArray, width: number) => {
  const out: string[] = [];
  for (let i = 0; i < d.length; i += width * 4)
    out.push(
      Array.from({ length: width }, (_, x) =>
        d[i + x * 4 + 3] ? "#" : ".",
      ).join(""),
    );
  return out;
};
const rgb = (hex: string) =>
  [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));

describe("hair under a hat with its own picture (note 170)", () => {
  const hat = ["......", ".####.", "######", "######", ".####.", "......"];
  const all = Array(6).fill("######") as string[];

  it("stops at the brim row the picture gives, not its widest row", () => {
    const hair = cells(all);
    hairUnderHat(hair, cells(hat), 6, { brim: 1 });
    expect(seen(hair, 6)).toEqual(["......", "......", ...all.slice(2)]);
  });

  it("keeps the hair in a hat's own opening, and none beside or over it", () => {
    const bonnet = ["......", ".####.", ".#..#.", ".#..#.", "......"];
    const hair = cells(Array(5).fill("######") as string[]);
    hairUnderHat(hair, cells(bonnet), 6, { brim: 3 });
    const open = Array(2).fill("..##..") as string[];
    expect(seen(hair, 6)).toEqual(["......", "......", ...open, "######"]);
    const side = ["......", ".####.", ".##...", ".##...", "......"];
    const fringe = cells(Array(5).fill("######") as string[]);
    hairUnderHat(fringe, cells(side), 6, { brim: 3, side: true });
    expect(seen(fringe, 6)[2]).toBe("..###.");
    const cap = cells(Array(5).fill("######") as string[]);
    hairUnderHat(cap, cells(bonnet), 6);
    expect(seen(cap, 6).slice(0, 2)).toEqual(["......", "......"]);
  });

  it("tucks hair in: none outside the columns and none below the hat", () => {
    const hair = cells(all);
    hairUnderHat(hair, cells(hat), 6, { brim: 1, tuck: [1, 4] });
    expect(seen(hair, 6)).toEqual([
      "......",
      "......",
      ".####.",
      ".####.",
      ".####.",
      "......",
    ]);
  });

  it("hides ear tips beside a hood, in the hood's rows only", () => {
    const body = cells(all);
    headUnderHood(body, cells(hat), 6, { tuck: [1, 4] });
    const mid = Array(4).fill(".####.") as string[];
    expect(seen(body, 6)).toEqual([all[0], ...mid, all[5]]);
    const bare = cells(all);
    headUnderHood(bare, cells(hat), 6, { brim: 1 });
    expect(seen(bare, 6)).toEqual(all);
  });

  it("takes nothing off for a hat above the cell", () => {
    const hair = cells(all);
    hairUnderHat(hair, cells(hat), 6, { brim: -3 });
    expect(seen(hair, 6)).toEqual(all);
  });

  it("puts a hat on the head of each body, a row lower on the odd steps", () => {
    expect(hatPlace(fit, "human-m", 0)).toEqual({ x: -4, y: -4 });
    expect(hatPlace(fit, "human-m", 3)).toEqual({ x: -4, y: -3 });
    expect(hatPlace(fit, "elf-f", 0).y).toBe(-7);
    for (const b of BODY_IDS) expect(fit.head_top[b], b).toBeDefined();
  });

  it("moves brim and tuck with the cell", () => {
    expect(hatTrim(fit, "lantern-hood", "human-m", 1)).toEqual({
      brim: -3 + fit.brim["lantern-hood"]!,
      tuck: [1, 14],
    });
    expect(hatTrim(fit, "jesters-cap", "human-m", 0)).toEqual({});
  });
});

describe("which picture a piece has (note 170)", () => {
  const has =
    (...l: string[]) =>
    (x: string) =>
      l.includes(x);

  it("keeps the shared cut with nothing on, or a piece without a picture", () => {
    const plain = { shirt: "shirt", trousers: "trousers" };
    const base = has("wear-base-shirt", "wear-base-trousers");
    expect(clothLayers({}, base)).toEqual(plain);
    expect(clothLayers({ shirt: "x", pants: "y" }, base)).toEqual(plain);
  });

  it("puts the waist-length shirt over trousers with a picture, and whole trousers under a shirt", () => {
    const some = has(
      "wear-a",
      "wear-b",
      "wear-base-shirt",
      "wear-base-trousers",
    );
    expect(clothLayers({ pants: "b" }, some)).toEqual({
      shirt: "wear-base-shirt",
      trousers: "wear-b",
    });
    expect(clothLayers({ shirt: "a" }, some)).toEqual({
      shirt: "wear-a",
      trousers: "wear-base-trousers",
    });
    expect(clothLayers({ shirt: "a" }, has("wear-a")).trousers).toBe(
      "trousers",
    );
  });

  it("loads a piece's sheet on demand, only the base cuts at boot, with its ramp", async () => {
    expect(artSheets().filter((s) => /-wear-(?!base-)/.test(s.name))).toEqual(
      [],
    );
    const ramps: Record<string, string> = {};
    for (const body of BODY_IDS)
      for (const id of ["stripe-shirt", "rose-vest", "cream-breeches"]) {
        expect(hasLayer(body, `wear-${id}`), `${body} ${id}`).toBe(true);
        const [s] = await layerSheets([{ body, layer: `wear-${id}` }]);
        ramps[id] = s!.file.ramp!;
      }
    expect(ramps["stripe-shirt"]).toBe(ramps["rose-vest"]);
    expect(ramps["cream-breeches"]).not.toBe(ramps["rose-vest"]);
  });

  it("names every hat picture after a hat of the game", () => {
    const ids = new Set(HATS.map((h) => h.id));
    for (const n of hats.file.names)
      expect(ids, n).toContain(n.replace(/^hat-(.*)-[a-z]+$/, "$1"));
  });
});

describe("the look with a cut (note 170)", () => {
  it("names the worn pieces, and a tried piece in its slot only", () => {
    const w = new Wardrobe();
    expect(dressedLook(DEFAULT_LOOK, w).cut).toBeUndefined();
    w.setWorn("shirt", "shirt:rose-vest");
    const look = dressedLook(DEFAULT_LOOK, w);
    expect(look.cut).toEqual({ shirt: "rose-vest" });
    expect(tryOn(look, "pants", "cream-breeches", "#123456")).toMatchObject({
      pants: "#123456",
      shirt: look.shirt,
      cut: { shirt: "rose-vest", pants: "cream-breeches" },
    });
  });
});

describe("the shared hat in a dye (note 170)", () => {
  it("shows the dye itself as its middle tone, and leaves other colours", () => {
    const dye = tintHex({ h: 210, s: 0.5, v: 0.8 });
    const data = new Uint8ClampedArray(
      ["#b8893e", "#3d140d", "#941b2f", "#010203"].flatMap((h) => [
        ...rgb(h),
        255,
      ]),
    );
    dyeSharedHat(data, dye);
    const t = lookTones(dye, undefined);
    const got = [0, 4, 8, 12].map((i) => [...data.slice(i, i + 3)]);
    expect(got).toEqual([dye, t[0]!, t[2]!, "#010203"].map(rgb));
  });
});
