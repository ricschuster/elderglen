import fs from "node:fs";
import { describe, expect, it } from "vitest";
import { GLIMPSE_SEASONS, glimpseKey } from "../src/core/artseason";
import {
  topPiece,
  wildCliffMass,
  wildCliffRock,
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
    expect(wildCliffRock("mountain", 56, 31)).toBe("brown");
    expect(wildCliffRock("mountain", 60, 31)).toBe("grey"); // beside the mine stair
    expect(wildCliffRock("mountain", 70, 58)).toBe("grey");
    expect(wildCliffRock("forest", 60, 10)).toBe("brown");
  });
});
