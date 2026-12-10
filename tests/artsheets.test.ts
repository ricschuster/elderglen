import { readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import {
  ArtSources,
  cellRect,
  checkSheet,
  crossSheetDuplicates,
  fitSize,
  isNameFile,
  PAINTER,
  sheetName,
} from "../src/core/artsheets";

/** Width and height from a PNG's header (IHDR follows the 8 byte signature). */
function pngSize(path: string): { width: number; height: number } {
  const b = readFileSync(path);
  return { width: b.readUInt32BE(16), height: b.readUInt32BE(20) };
}

function walk(dir: string): string[] {
  return readdirSync(dir).flatMap((f) => {
    const p = join(dir, f);
    return statSync(p).isDirectory() ? walk(p) : [p];
  });
}

const file = (n: number, cell: [number, number] = [16, 16]) => ({
  cell,
  names: Array.from({ length: n }, (_, i) => `key-${i}`),
});

describe("checkSheet", () => {
  it("passes a sheet whose last row is part filled", () => {
    expect(checkSheet("s", file(18), { width: 256, height: 32 })).toEqual([]);
    expect(checkSheet("s", file(3), { width: 48, height: 16 })).toEqual([]);
  });

  it("fails a duplicate name", () => {
    const f = { cell: [16, 16], names: ["a", "b", "a"] };
    expect(checkSheet("s", f, { width: 48, height: 16 })).toEqual([
      "s: duplicate name a",
    ]);
  });

  it("fails a size that is not whole cells", () => {
    expect(checkSheet("s", file(2), { width: 40, height: 16 })).toHaveLength(1);
  });

  it("fails too many names or a whole empty row", () => {
    expect(checkSheet("s", file(5), { width: 64, height: 16 })).toHaveLength(1);
    expect(checkSheet("s", file(4), { width: 64, height: 32 })).toHaveLength(1);
  });

  it("fails a bad name file shape", () => {
    expect(checkSheet("s", { names: [] }, { width: 16, height: 16 })).toEqual([
      's: name file must be { "cell": [w, h], "names": [...] }',
    ]);
    expect(isNameFile({ cell: [16, 0], names: ["a"] })).toBe(false);
  });

  it("checks slices: four whole borders", () => {
    const f = { cell: [32, 32], names: ["a"], slices: { a: [10, 10, 10, 10] } };
    expect(isNameFile(f)).toBe(true);
    expect(isNameFile({ ...f, slices: { a: [10, 10, 10] } })).toBe(false);
    expect(isNameFile({ ...f, slices: { a: [1, 1, -1, 1] } })).toBe(false);
    expect(isNameFile({ ...f, slices: [[1, 1, 1, 1]] })).toBe(false);
  });

  it("checks anchors: shape, a named key, inside the cell", () => {
    const f = { cell: [48, 80], names: ["a"], anchors: { a: [24, 79] } };
    expect(checkSheet("s", f, { width: 48, height: 80 })).toEqual([]);
    expect(isNameFile({ ...f, anchors: { a: [24] } })).toBe(false);
    expect(isNameFile({ ...f, anchors: [[24, 79]] })).toBe(false);
    expect(
      checkSheet(
        "s",
        { ...f, anchors: { b: [1, 1] } },
        { width: 48, height: 80 },
      ),
    ).toEqual(["s: anchor for unnamed key b"]);
    expect(
      checkSheet(
        "s",
        { ...f, anchors: { a: [48, 79] } },
        { width: 48, height: 80 },
      ),
    ).toEqual(["s: anchor of a lies outside its cell"]);
  });

  it("checks a people layer's ramp letter and six tones, both or neither", () => {
    const f = { cell: [16, 32], names: ["a"] };
    const tones = [
      "#470a27",
      "#6b0f2b",
      "#941b2f",
      "#bd2d32",
      "#e0604c",
      "#f7a17c",
    ];
    expect(isNameFile({ ...f, ramp: "c", tones })).toBe(true);
    expect(isNameFile({ ...f, ramp: "c" })).toBe(false);
    expect(isNameFile({ ...f, tones })).toBe(false);
    expect(isNameFile({ ...f, ramp: "cc", tones })).toBe(false);
    expect(isNameFile({ ...f, ramp: "c", tones: tones.slice(1) })).toBe(false);
    expect(
      isNameFile({ ...f, ramp: "c", tones: [...tones.slice(1), "red"] }),
    ).toBe(false);
  });

  it("checks sizes: shape, a named key, no bigger than the cell", () => {
    const f = { cell: [8, 7], names: ["a"], sizes: { a: [5, 4] } };
    const size = { width: 8, height: 7 };
    expect(checkSheet("s", f, size)).toEqual([]);
    expect(isNameFile({ ...f, sizes: { a: [5] } })).toBe(false);
    expect(checkSheet("s", { ...f, sizes: { b: [5, 4] } }, size)).toEqual([
      "s: size for unnamed key b",
    ]);
    expect(checkSheet("s", { ...f, sizes: { a: [9, 4] } }, size)).toEqual([
      "s: size of a does not fit its cell",
    ]);
  });
});

describe("sheets helpers", () => {
  it("names a sheet from its path", () => {
    expect(sheetName("/art/nature/nature-spring.png")).toBe("nature-spring");
    expect(sheetName("art/items/items-fish.json")).toBe("items-fish");
  });

  it("finds keys named by two sheets", () => {
    const a = { name: "a", file: { cell: [16, 16], names: ["x", "y"] } };
    const b = { name: "b", file: { cell: [16, 16], names: ["y"] } };
    expect(
      crossSheetDuplicates([a, b] as Parameters<
        typeof crossSheetDuplicates
      >[0]),
    ).toEqual(["y is named by a and b"]);
  });

  it("places cells left to right along the rows", () => {
    expect(cellRect(0, [16, 16], 256)).toEqual({ x: 0, y: 0, w: 16, h: 16 });
    expect(cellRect(17, [16, 32], 256)).toEqual({ x: 16, y: 32, w: 16, h: 32 });
  });

  it("counts keys by source and lists sheet keys", () => {
    const s = new ArtSources();
    s.record("tree-oak", "nature-spring");
    s.record("tree-pine", "nature-spring");
    s.record("icon-egg", PAINTER);
    s.noteOverride("tree-oak");
    expect(s.counts()).toEqual([
      { source: "nature-spring", count: 2 },
      { source: PAINTER, count: 1 },
    ]);
    expect(s.sheetKeys()).toEqual([
      { key: "tree-oak", sheet: "nature-spring", painterToo: true },
      { key: "tree-pine", sheet: "nature-spring", painterToo: false },
    ]);
    expect(s.fromSheet("icon-egg")).toBe(false);
  });
});

/**
 * Every committed sheet (note 115 decision 10). "A name the game never asks
 * for" is not checked here: the keys are built at run time by the painters
 * and the scene code, so there is no list to test against. The Debug, Art
 * list marks sheet keys no painter makes ("sheet only") instead.
 */
describe("art/ sheets", () => {
  const files = walk(join(__dirname, "..", "art"));
  const pngs = files.filter((f) => f.endsWith(".png"));

  it("each PNG has a good name file that matches its size", () => {
    const problems = pngs.flatMap((png) => {
      const json = png.replace(/\.png$/, ".json");
      if (!files.includes(json)) return [`${png}: no name file`];
      return checkSheet(
        sheetName(png),
        JSON.parse(readFileSync(json, "utf8")),
        pngSize(png),
      );
    });
    expect(problems).toEqual([]);
  });

  it("no key is named by two sheets", () => {
    const sheets = pngs.map((png) => ({
      name: sheetName(png),
      file: JSON.parse(readFileSync(png.replace(/\.png$/, ".json"), "utf8")),
    }));
    expect(
      crossSheetDuplicates(sheets.filter((s) => isNameFile(s.file))),
    ).toEqual([]);
  });

  it("each name file has its PNG", () => {
    const orphans = files
      .filter((f) => f.endsWith(".json"))
      .filter((f) => !files.includes(f.replace(/\.json$/, ".png")));
    expect(orphans).toEqual([]);
  });

  it("the placed machines are person height, 16 by 32 cells (IR15b1)", () => {
    const json = JSON.parse(
      readFileSync("art/placed/placed-machines-tall.json", "utf8"),
    ) as { cell: number[]; names: string[] };
    expect(json.cell).toEqual([16, 32]);
    expect(json.names).toHaveLength(17);
    expect(json.names.every((n) => n.startsWith("machine-"))).toBe(true);
    const small = JSON.parse(
      readFileSync("art/placed/placed-machines.json", "utf8"),
    ) as { names: string[] };
    expect(small.names).toContain("machine-ready");
    expect(small.names.filter((n) => json.names.includes(n))).toEqual([]);
  });
});

describe("the decor sheets (ID2)", () => {
  const read = (n: string) =>
    JSON.parse(readFileSync(`art/placed/${n}.json`, "utf8")) as {
      cell: number[];
      names: string[];
    };
  it("flat pieces are 16 by 16, standing pieces are tall or wide", () => {
    expect(read("placed-decor").cell).toEqual([16, 16]);
    expect(read("placed-decor").names).toHaveLength(12);
    expect(read("placed-decor-tall").cell).toEqual([16, 32]);
    expect(read("placed-decor-tall").names).toHaveLength(20);
    expect(read("placed-decor-bird").cell).toEqual([16, 48]);
    expect(read("placed-decor-wide").cell).toEqual([32, 32]);
    expect(read("placed-decor-wide").names).toHaveLength(4);
  });
  it("the chest frames sheet holds the lid frames and the paint and trim layers (ID7g)", () => {
    const sheet = read("placed-chest-frames");
    expect(sheet.cell).toEqual([16, 32]);
    // Per chest: 6 lid frames and 3 each, plus closed and open layers (2 each).
    expect(sheet.names).toHaveLength(4 * (6 * 3 + 4));
    for (const id of ["chest", "big-chest", "stone-chest", "big-stone-chest"]) {
      for (const n of [1, 2, 3, 4, 5, 6])
        for (const sfx of ["", "-paint", "-trim"])
          expect(sheet.names).toContain(`chest-lid-${id}-${n}${sfx}`);
      for (const k of [`chest-${id}`, `chest-open-${id}`])
        for (const sfx of ["-paint", "-trim"])
          expect(sheet.names).toContain(k + sfx);
    }
    expect(new Set(sheet.names).size).toBe(sheet.names.length);
  });
});

describe("fitSize", () => {
  it("keeps a square picture square and fits a tall one to the height", () => {
    expect(fitSize(16, 16, 54)).toEqual({ w: 54, h: 54 });
    expect(fitSize(16, 32, 54)).toEqual({ w: 27, h: 54 });
    expect(fitSize(32, 16, 54)).toEqual({ w: 54, h: 27 });
  });
});
