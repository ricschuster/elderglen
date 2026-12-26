import fs from "node:fs";
import { describe, expect, it } from "vitest";
import { GLIMPSE_SEASONS } from "../src/core/artseason";
import { sceneryPlace } from "../src/core/scenerymark";
import {
  HEDGE_MAZE,
  hedgeMazeKey,
  isSceneryName,
  SCENERY_NAMES,
  SCENERY_PIECES,
  sceneryAnchor,
  sceneryIn,
  sceneryKey,
  SUN_SHAFTS,
  sunShaftKey,
  type SunShaftName,
} from "../src/core/scenery";

interface NameFile {
  names: string[];
  cell: [number, number];
  anchors: Record<string, [number, number]>;
}
const SHEETS = ["scenery-small", "scenery", "scenery-large", "scenery-huge"];
const sheets = (season: string): NameFile[] =>
  SHEETS.map((s) =>
    JSON.parse(fs.readFileSync(`art/scenery/${s}-${season}.json`, "utf8")),
  );

describe("wild scenery table (note 147 A3a)", () => {
  it("has an exported picture for every piece in its seasons, and no other", () => {
    for (const season of GLIMPSE_SEASONS) {
      const want = SCENERY_NAMES.filter(
        (n) => sceneryIn(n, season) === n && !SCENERY_PIECES[n].texture,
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

  it("fills a way of 2 or 3 tiles with a cliff's stairs, 4 px over on each side (E5)", () => {
    for (const rock of ["stairs", "stairs-brown"])
      for (const tiles of [2, 3])
        for (const [rise, rows] of [
          ["low", 2],
          ["short", 3],
          ["tall", 5],
        ] as const) {
          const name = `${rock}-${tiles}-${rise}`;
          if (!isSceneryName(name)) throw new Error(name);
          const { size, footprint, flat } = SCENERY_PIECES[name];
          expect([...size], name).toEqual([tiles * 16 + 8, rows * 16 + 4]);
          expect([footprint, flat], name).toEqual([null, true]);
          // The way's first tile is (4, y): the marker is its middle, or left of it.
          const x = 4 + Math.floor((tiles - 1) / 2);
          const at = sceneryPlace({ x, y: 9, art: name }, name);
          expect(at, name).toEqual({ x: 64 + tiles * 8, y: 160 });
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
      ["tidebridge", "tidebridge-front"],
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

  it("has the sun shafts on a sheet of their own, anchored at the bottom centre (A3b)", () => {
    const sheet: NameFile = JSON.parse(
      fs.readFileSync("art/scenery/scenery-light.json", "utf8"),
    );
    const names = Object.keys(SUN_SHAFTS) as SunShaftName[];
    expect(sheet.names).toEqual(names.map(sunShaftKey));
    for (const name of names) {
      const [w, h] = SUN_SHAFTS[name].size;
      const [cw, ch] = sheet.cell;
      expect(sheet.anchors[sunShaftKey(name)], name).toEqual([
        Math.floor((cw - w) / 2) + Math.floor(w / 2),
        ch - 1,
      ]);
      expect(h).toBeLessThanOrEqual(ch);
    }
  });

  it("keeps the two states of a Secret Woods piece in one place (A3b)", () => {
    expect(SCENERY_PIECES["glowcaps-lit"]).toEqual(SCENERY_PIECES.glowcaps);
    expect(SCENERY_PIECES["spirit-stone-awake"]).toEqual(
      SCENERY_PIECES["spirit-stone"],
    );
  });

  it("keeps the two states of a shore piece on one lot (A5)", () => {
    expect(SCENERY_PIECES["dock-lantern-lit"]).toEqual(
      SCENERY_PIECES["dock-lantern"],
    );
    expect(SCENERY_PIECES["tidebridge-ruined"]).toEqual(
      SCENERY_PIECES.tidebridge,
    );
    // Marked at 87,48 the bridge covers columns 85 to 90, so its deck lies on 86 to 89.
    const at = sceneryPlace({ x: 87, y: 48, art: "tidebridge" }, "tidebridge");
    expect(at).toEqual({ x: 88 * 16, y: 49 * 16 });
  });

  it("centres the pier's and the dock's parts on the marker's tile (A5)", () => {
    for (const set of ["pier", "dock"])
      for (const part of ["shore", "plank", "middle", "end"]) {
        const name = `${set}-${part}`;
        if (!isSceneryName(name))
          throw new Error(`${name} is not in the table`);
        expect(sceneryPlace({ x: 4, y: 2, art: name }, name), name).toEqual({
          x: 4.5 * 16,
          y: 3 * 16,
        });
      }
  });

  it("keeps the lit festival pieces on the unlit ones' lot (A6a)", () => {
    for (const [lit, dark] of [
      ["brazier-lit", "brazier"],
      ["snow-lantern-lit", "snow-lantern"],
    ] as const) {
      expect(SCENERY_PIECES[lit].size).toEqual(SCENERY_PIECES[dark].size);
      expect(SCENERY_PIECES[lit].footprint).toEqual(
        SCENERY_PIECES[dark].footprint,
      );
    }
  });

  it("has the frozen lake's field, edge and stamps in winter (A6a)", () => {
    const read = (name: string) =>
      JSON.parse(
        fs.readFileSync(`art/ground/${name}.json`, "utf8"),
      ) as NameFile;
    const fill = read("ground-ice-winter");
    expect(fill.names).toEqual(["ground-ice-winter-fill"]);
    // Whole tiles, so that the field can be laid from map pixel (0, 0).
    expect(fill.cell.map((n) => n % 16)).toEqual([0, 0]);
    // The same strip as the sea's: 64 along the shore, 8 rows of land and 32 of ice.
    const edge = read("ground-iceshore-winter");
    expect(edge.names).toEqual(["ground-iceshore-winter-edge"]);
    expect(edge.cell).toEqual([64, 40]);
    expect(read("ground-ice-detail-winter").names).toHaveLength(12);
  });

  it("keeps every lit festival piece on the unlit one's lot (A6b)", () => {
    for (const dark of [
      "eve-gourds",
      "eve-gourd",
      "hedge-lantern",
      "bonfire",
      "lantern-string",
      "lantern-stall",
      "lantern-pole",
      "lantern-basket",
    ] as const) {
      const lit = SCENERY_PIECES[`${dark}-lit`];
      expect(lit.size, dark).toEqual(SCENERY_PIECES[dark].size);
      expect(lit.footprint, dark).toEqual(SCENERY_PIECES[dark].footprint);
      expect(lit.offset, dark).toEqual(SCENERY_PIECES[dark].offset);
      expect(lit.seasons, dark).toEqual(SCENERY_PIECES[dark].seasons);
    }
  });

  it("has a hedge tile for every hedge cell of both mazes, and no key twice (A6b)", () => {
    const sheet = JSON.parse(
      fs.readFileSync("art/scenery/hedge-maze-fall.json", "utf8"),
    ) as NameFile;
    expect(sheet.cell).toEqual(HEDGE_MAZE.tile);
    expect(new Set(sheet.names).size).toBe(
      HEDGE_MAZE.shapes * HEDGE_MAZE.phases,
    );
    for (const id of ["hedge", "hedge-even"]) {
      const map = JSON.parse(
        fs.readFileSync(`src/content/maps/${id}.json`, "utf8"),
      ) as {
        width: number;
        height: number;
        layers: { name: string; data?: number[] }[];
      };
      const cells = map.layers.find((l) => l.name === "objects")?.data ?? [];
      const hedge = (x: number, y: number) =>
        x < 0 ||
        y < 0 ||
        x >= map.width ||
        y >= map.height ||
        cells[y * map.width + x] === 6;
      for (let y = 0; y < map.height; y++)
        for (let x = 0; x < map.width; x++)
          if (hedge(x, y))
            expect(sheet.names).toContain(hedgeMazeKey(hedge, x, y));
    }
    // Alone it is the first shape, in the middle of a mass the last; the leaves come back 2 cells
    // aside every 2 rows.
    expect(hedgeMazeKey(() => false, 4, 4)).toBe("hedge-maze-fall-0-0");
    expect(hedgeMazeKey(() => true, 1, 3)).toBe("hedge-maze-fall-46-7");
  });
});
