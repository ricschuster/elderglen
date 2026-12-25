import fs from "node:fs";
import { describe, expect, it } from "vitest";
import { GLIMPSE_SEASONS, glimpseKey } from "../src/core/artseason";
import {
  topPiece,
  wildCliffMass,
  wildCliffRock,
  wildCliffs,
  type CliffDraw,
  WILD_CLIFF_HEIGHTS,
  wildCliffKey,
  wildCliffPieces,
  wildCliffSpan,
  type WildCliffHeight,
} from "../src/core/wildcliff";

interface NameFile {
  names: string[];
  cell: [number, number];
  anchors: Record<string, [number, number]>;
}
const sheet = (name: string): NameFile =>
  JSON.parse(fs.readFileSync(`art/objects/${name}.json`, "utf8"));

describe("wild cliff pieces (note 147 A1)", () => {
  it("has exactly the listed pieces in every season's sheets", () => {
    for (const season of GLIMPSE_SEASONS)
      for (const rock of ["brown", "grey"] as const) {
        const family = rock === "grey" ? "wildcliff-grey" : "wildcliff";
        const names = [
          ...sheet(`${family}-${season}`).names,
          ...sheet(`${family}-tiles-${season}`).names,
        ];
        const want = wildCliffPieces(rock).map((p) =>
          wildCliffKey(p, season, rock),
        );
        expect([...names].sort()).toEqual([...want].sort());
      }
  });

  it("gives keys that the season mapping also gives", () => {
    for (const rock of ["brown", "grey"] as const)
      expect(glimpseKey(wildCliffKey("tall-a", "spring", rock), "fall")).toBe(
        wildCliffKey("tall-a", "fall", rock),
      );
  });

  it("anchors every face on its foot row, in a cell that holds the tallest", () => {
    const { cell, anchors } = sheet("wildcliff-spring");
    const tallest = Math.max(
      ...(Object.keys(WILD_CLIFF_HEIGHTS) as WildCliffHeight[]).map(
        (h) => WILD_CLIFF_HEIGHTS[h].px,
      ),
    );
    expect(cell).toEqual([32, tallest]);
    for (const [ax, ay] of Object.values(anchors))
      expect([ax, ay]).toEqual([16, tallest - 1]);
  });

  it("spans two columns only for the wide pieces", () => {
    expect(wildCliffSpan("wide-a")).toBe(2);
    expect(wildCliffSpan("blend")).toBe(2);
    expect(wildCliffSpan("in-l")).toBe(1);
  });

  it("repeats the bare top every four tiles", () => {
    expect(topPiece(0, 0)).toBe("top-1");
    expect(topPiece(3, 3)).toBe("top-16");
    expect(topPiece(5, 4)).toBe(topPiece(1, 0));
    expect(topPiece(-1, 0)).toBe("top-4");
  });
});

/** A scene in text: `#` mass, `.` open. */
const at = (rows: string[]) => (x: number, y: number) => rows[y]?.[x] === "#";
const rand = (x: number, y: number, salt: number) =>
  ((x * 7919 + y * 104729 + salt * 1299709) % 1009) / 1009;
const plan = (
  rows: string[],
  rock: (x: number, y: number) => "brown" | "grey" = () => "brown",
) => wildCliffs(rows[0]!.length, rows.length, at(rows), rock, rand);
const faces = (draws: CliffDraw[], y: number) =>
  draws.filter((d) => d.kind === "face" && d.y === y);
const pad = (n: number, row: string) => new Array<string>(n).fill(row);

describe("wild cliff masses (note 147 E2)", () => {
  const mass = (rows: string[]) => {
    const cell = (c: string) => (x: number, y: number) => rows[y]?.[x] === c;
    return wildCliffMass(
      rows[0]!.length,
      rows.length,
      cell("#"),
      cell("P"),
      cell("R"),
    );
  };

  it("leaves props and placeholder buildings alone, and takes a long thin wall", () => {
    expect(mass(["....", ".##.", "....", ".#.."]).size).toBe(0);
    expect(mass(["RRR.", "###.", "###.", "...."]).size).toBe(0);
    expect(mass(new Array<string>(6).fill(".#.")).size).toBe(0);
    expect(mass(["......", "#####.", "......"]).size).toBe(5);
    expect(mass(["....", ".##.", ".##."]).size).toBe(4);
  });

  it("runs on behind a picture set into the rock, not behind one that stands free", () => {
    const set = mass(["####", "#PP#", "#PP#", "...."]);
    expect(set.size).toBe(12);
    expect(mass(["PPPP", "####", "####", "...."]).size).toBe(8);
  });

  it("is grey in the Quarry and the Mountain's north east", () => {
    expect(wildCliffRock("quarry", 3, 3)).toBe("grey");
    expect(wildCliffRock("mountain", 44, 30)).toBe("grey");
    expect(wildCliffRock("mountain", 43, 10)).toBe("brown");
    expect(wildCliffRock("mountain", 60, 31)).toBe("brown");
    expect(wildCliffRock("forest", 60, 10)).toBe("brown");
  });
});

describe("wild cliff placement (note 147 E2)", () => {
  it("takes the face's height from the run's thinnest column", () => {
    const height = (rows: number) => {
      const p = plan(["......", ...pad(rows, ".####."), "......"]);
      return faces(p.draws, rows).map((d) => d.piece.split("-")[0]);
    };
    expect(new Set(height(1))).toEqual(new Set(["low"]));
    expect(new Set(height(3))).toEqual(new Set(["low"]));
    expect(new Set(height(4))).toEqual(new Set(["short"]));
    expect(new Set(height(6))).toEqual(new Set(["tall"]));
    const uneven = plan([
      "......",
      "...##.",
      ...pad(3, "...##."),
      ".####.",
      ".####.",
      "......",
    ]);
    expect(
      faces(uneven.draws, 6).every((d) => d.piece.startsWith("low-")),
    ).toBe(true);
  });

  it("covers every foot column once, with ends, and never repeats a neighbour", () => {
    const w = 80;
    const p = plan([
      ".".repeat(w),
      ...pad(6, "." + "#".repeat(w - 2) + "."),
      ".".repeat(w),
    ]);
    const row = faces(p.draws, 6);
    expect(row[0]!.piece).toBe("tall-end-l");
    expect(row[row.length - 1]!.piece).toBe("tall-end-r");
    expect(row.reduce((sum, d) => sum + d.span, 0)).toBe(w - 2);
    row.slice(1).forEach((d, i) => {
      expect(d.piece).not.toBe(row[i]!.piece);
      expect(d.x).toBe(row[i]!.x + row[i]!.span);
    });
    expect(p.over).toEqual([]);
  });

  it("dresses an inner corner and the longer column's side", () => {
    const p = plan([
      "......",
      ...pad(5, ".####."),
      ...pad(5, ".##..."),
      "......",
    ]);
    expect(faces(p.draws, 5).map((d) => d.piece)).toEqual([
      "short-in-l",
      "short-end-r",
    ]);
    const side = p.draws
      .filter((d) => d.x === 2 && d.y >= 3 && d.y <= 5 && d.kind === "tile")
      .map((d) => `${d.y}:${d.piece.replace(/-[abc]$/, "")}`);
    expect(side).toEqual(["5:east", "4:east", "3:turn-l"]);
  });

  it("runs on past the map's edge: no side, no foot, no back there", () => {
    const all = plan(["####", "####"]);
    expect(all.draws).toEqual([]);
    const top = plan(["#####", "#####", "....."]);
    expect(
      top.draws.every((d) => !/end|in-|back|west|east/.test(d.piece)),
    ).toBe(true);
    expect(top.over).toEqual([{ x: 0, w: 5, foot: 1, top: 0, px: 4 }]);
  });

  it("gives a mass one row deep a low face that hides the row behind", () => {
    const p = plan([".......", ".#####.", "......."]);
    expect(p.draws.every((d) => d.piece.startsWith("low-"))).toBe(true);
    expect(p.over).toEqual([{ x: 1, w: 5, foot: 1, top: 1, px: 20 }]);
  });

  it("makes a column with two corners out of two halves", () => {
    const p = plan(["...", ...pad(5, ".#."), "..."]);
    expect(faces(p.draws, 5)).toMatchObject([
      { piece: "short-end-l", half: "l" },
      { piece: "short-end-r", half: "r" },
    ]);
  });

  it("turns brown to grey once, with bare tops only on the grey", () => {
    const p = plan(
      ["#".repeat(12), ...pad(5, "#".repeat(12)), ".".repeat(12)],
      (x) => (x >= 6 ? "grey" : "brown"),
    );
    const blend = p.draws.filter((d) => d.piece === "tall-blend");
    expect(blend).toMatchObject([{ x: 5, y: 5, span: 2, rock: "grey" }]);
    expect(blend[0]!.flip).toBeUndefined();
    const tops = p.draws.filter((d) => d.piece.startsWith("top-"));
    expect(tops.length).toBeGreaterThan(0);
    expect(tops.every((d) => d.x >= 6)).toBe(true);
    expect(p.draws.some((d) => d.piece === "fringe-l" && d.x === 6)).toBe(true);
  });
});
