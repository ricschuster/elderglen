import fs from "node:fs";
import { describe, expect, it } from "vitest";
import { GLIMPSE_SEASONS, glimpseKey } from "../src/core/artseason";
import {
  topPiece,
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
