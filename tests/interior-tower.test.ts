import { describe, expect, it } from "vitest";
import json from "../src/content/maps/hermit-tower.json";
import { maps } from "../src/content/maps";
import {
  lampBuiltins,
  pieceKey,
  roomsOf,
  windowBuiltins,
  windowPatchRect,
} from "../src/core/interior-rooms";
import { layersAtTier, type TiledMapJson } from "../src/core/map";
import { pieceClass } from "../src/core/room-pieces";
import { narrowAisles, unreachableMarkers } from "./helpers/interior";

const sheets = Object.values(
  import.meta.glob<{ cell: [number, number]; names: string[] }>(
    "../art/interiors/interior-wizard-*.json",
    { eager: true, import: "default" },
  ),
);
const size = new Map(
  sheets.flatMap((s) => s.names.map((n) => [n, s.cell] as const)),
);
const { plan, set } = roomsOf("hermit-tower")!;
const { width: w, height: h } = json;
const m = maps.get("hermit-tower");
const sizeOf = (n: string) => size.get(pieceKey(set.prefix, n))!;

describe("the hermit's tower (note 142 N4b)", () => {
  it("has one shell picture of the map's size and every piece it names", () => {
    expect(sizeOf(plan.shell!)).toEqual([w * 16, h * 16]);
    const names = plan.builtins.map(([n]) => n);
    expect(names.filter((n) => !size.has(pieceKey(set.prefix, n)))).toEqual([]);
    for (const n of Object.keys(set.lamps!))
      expect(size.has(pieceKey(set.prefix, `${n}-lit`)), n).toBe(true);
  });

  it("covers every fixture cell and stands only on blocked tiles", () => {
    const drawn = new Set<string>();
    for (const [n, x, foot] of plan.builtins) {
      if (pieceClass(n) !== "standing") continue;
      const [pw, ph] = sizeOf(n);
      for (let i = 0; i < pw / 16; i++) {
        expect(m.isBlocked(x + i, foot), `${n} ${x + i},${foot}`).toBe(true);
        for (let j = 0; j < Math.ceil(ph / 16); j++)
          drawn.add(`${x + i},${foot - j}`);
      }
    }
    const fixtures = layersAtTier(
      json as unknown as TiledMapJson,
      0,
      new Set(),
    ).find((l) => l.name === "fixtures")!.data!;
    const bare = fixtures
      .map((v, i) => (v ? `${i % w},${Math.floor(i / w)}` : ""))
      .filter((k) => k && !drawn.has(k));
    expect(bare).toEqual([]);
  });

  it("puts the furniture stand on its marker and the counter under both services", () => {
    const at = (n: string) => plan.builtins.find(([name]) => name === n)!;
    expect(at("stand-wizard").slice(1, 3)).toEqual([2, 29]);
    expect(at("hermit-counter").slice(1, 3)).toEqual([11, 27]);
  });

  it("has a round window on the two upper floors only, as the outside", () => {
    const wins = windowBuiltins(plan);
    expect(wins.map((v) => v.foot).sort((a, b) => a - b)).toEqual([2, 12]);
    expect(size.has("int-wizard-window-night")).toBe(true);
  });

  it("lets the study's daylight fall past the bookcase under the window (N4c)", () => {
    const study = windowBuiltins(plan).find((v) => v.foot === 12)!;
    const shelf = plan.builtins.find(([n]) => n === "book-shelf-low")!;
    expect(windowPatchRect(study, 24, 16).y).toBe((shelf[2] + 1) * 16);
  });

  it("lights every room after dark", () => {
    const lamps = lampBuiltins(plan, set, () => 3);
    const rooms = {
      bedroom: [13, 0, 21, 9],
      study: [11, 10, 21, 20],
      hall: [9, 21, 19, 31],
      "plant room": [1, 22, 7, 30],
    } as const;
    for (const [name, [x0, y0, x1, y1]] of Object.entries(rooms))
      expect(
        lamps.filter(
          ({ light: l }) => l.x >= x0 && l.x <= x1 && l.y >= y0 && l.y <= y1,
        ).length,
        name,
      ).toBeGreaterThan(1);
  });

  it("keeps every marker reachable", () => {
    expect(unreachableMarkers("hermit-tower")).toEqual([]);
    expect(narrowAisles("hermit-tower")).toEqual([]);
  });
});
