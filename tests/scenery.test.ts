import fs from "node:fs";
import { describe, expect, it } from "vitest";
import { GLIMPSE_SEASONS } from "../src/core/artseason";
import { sceneryPlace } from "../src/core/scenerymark";
import {
  isSceneryName,
  SCENERY_NAMES,
  SCENERY_PIECES,
  sceneryAnchor,
  sceneryIn,
  sceneryKey,
} from "../src/core/scenery";

interface NameFile {
  names: string[];
  cell: [number, number];
  anchors: Record<string, [number, number]>;
}
const SHEETS = ["scenery-small", "scenery", "scenery-large"];
const sheets = (season: string): NameFile[] =>
  SHEETS.map((s) =>
    JSON.parse(fs.readFileSync(`art/scenery/${s}-${season}.json`, "utf8")),
  );

describe("wild scenery table (note 147 A3a)", () => {
  it("has an exported picture for every piece in its seasons, and no other", () => {
    for (const season of GLIMPSE_SEASONS) {
      const want = SCENERY_NAMES.filter(
        (n) => sceneryIn(n, season) === n,
      ).flatMap((n) =>
        Array.from({ length: SCENERY_PIECES[n].frames ?? 1 }, (_, f) =>
          sceneryKey(n, season, f),
        ),
      );
      const have = sheets(season).flatMap((s) => s.names);
      expect([...have].sort()).toEqual([...want].sort());
    }
  });

  it("gives the exported pictures' size and bottom centre anchor", () => {
    for (const season of GLIMPSE_SEASONS)
      for (const sheet of sheets(season))
        for (const name of SCENERY_NAMES) {
          const key = sceneryKey(name, season);
          const at = sheet.anchors[key];
          if (!at) continue;
          const [w, h] = SCENERY_PIECES[name].size;
          const [ax, ay] = sceneryAnchor(name);
          const [cw, ch] = sheet.cell;
          expect(at, key).toEqual([Math.floor((cw - w) / 2) + ax, ch - h + ay]);
        }
  });

  it("names stand ins that exist in every season they stand in for", () => {
    for (const name of SCENERY_NAMES) {
      const { standIn, seasons } = SCENERY_PIECES[name];
      if (!standIn) continue;
      expect(seasons, name).toBeDefined();
      expect(isSceneryName(standIn), name).toBe(true);
      for (const season of GLIMPSE_SEASONS) {
        const drawn = sceneryIn(name, season);
        expect(drawn && sceneryIn(drawn, season), name).toBe(drawn);
      }
    }
    expect(sceneryIn("foxglove", "winter")).toBeUndefined();
    expect(sceneryIn("bluebells", "fall")).toBe("fern-small");
  });

  it("puts a bridge's near rail exactly over its deck (A4)", () => {
    const pairs = [
      ["plankbridge", "plankbridge-front"],
      ...["left", "middle-a", "middle-b", "right"].map((p) => [
        `stonebridge-${p}`,
        `stonebridge-front-${p}`,
      ]),
    ];
    for (const [deck, front] of pairs) {
      if (!deck || !front || !isSceneryName(deck) || !isSceneryName(front))
        throw new Error(`${deck} or ${front} is not in the table`);
      const mark = { x: 5, y: 9, art: deck };
      expect(sceneryPlace(mark, front), front).toEqual(
        sceneryPlace(mark, deck),
      );
      expect(SCENERY_PIECES[front].size[0]).toBe(SCENERY_PIECES[deck].size[0]);
    }
  });

  it("blocks no wider than the picture and nothing under a flat piece", () => {
    for (const name of SCENERY_NAMES) {
      const { size, footprint, flat } = SCENERY_PIECES[name];
      if (flat) expect(footprint, name).toBeNull();
      if (footprint) expect(footprint[0] * 16, name).toBeLessThan(size[0] + 16);
    }
    expect(isSceneryName("toString")).toBe(false);
  });
});
