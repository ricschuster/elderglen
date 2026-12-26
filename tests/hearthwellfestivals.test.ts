import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import hall from "../src/content/maps/hall.json";
import hearthwell from "../src/content/maps/hearthwell.json";
import { newGame } from "../src/core/save";
import { villagersOn } from "../src/core/townfolk";
import {
  LAYOUTS,
  PARADE_LINE,
  PARADE_START,
  PARADE_TAIL,
  paradeSteps,
  type Tile,
} from "../src/core/festivalroutes";
import { PARADE_SQUARE } from "../src/core/parade";
import { isPierTile } from "../src/core/marketpier";
import type { FarmMap, TiledMapJson } from "../src/core/map";
import {
  litScenery,
  outByNight,
  sceneryAt,
  sceneryGlows,
} from "../src/core/scenerymark";
import {
  isSceneryName,
  SCENERY_PIECES,
  sceneryIn,
  type SceneryName,
} from "../src/core/scenery";
import type { Season } from "../src/core/calendar";

const jsons: Record<string, TiledMapJson> = {
  hearthwell: hearthwell as unknown as TiledMapJson,
  hall: hall as unknown as TiledMapJson,
};

/** The festivals drawn by package A6c: the season, the way in and a piece only that one has. */
const DAYS: [
  key: string,
  season: Season,
  from: [number, number],
  own: SceneryName,
][] = [
  ["hat-parade", "spring", [3, 61], "ribbon-pole"],
  ["cake-day", "summer", [3, 61], "cake-table-middle"],
  ["midwinter-feast", "winter", [3, 61], "feast-tree"],
  ["night-market", "winter", [3, 61], "market-lanterns"],
  ["midwinter-feast@hall", "winter", [26, 30], "hall-pudding"],
];

/** The tiles walked to from a tile, trees in the way. */
function walked(map: FarmMap, from: [number, number]): Set<string> {
  const trees = new Set(map.trees.map((t) => `${t.x},${t.y}`));
  const seen = new Set([from.join()]);
  const queue = [from];
  for (const [x, y] of queue)
    for (const [nx, ny] of [
      [x + 1, y],
      [x - 1, y],
      [x, y + 1],
      [x, y - 1],
    ] as [number, number][]) {
      const key = `${nx},${ny}`;
      if (seen.has(key) || map.isBlocked(nx, ny) || trees.has(key)) continue;
      seen.add(key);
      queue.push([nx, ny]);
    }
  return seen;
}

/** What the day adds to the village's own trees, gardens and lamps (note 147 W2). */
const added = (day: FarmMap, plain: FarmMap) =>
  day.scenery.slice(plain.scenery.length);

describe("Hearthwell's festivals in their own pictures (note 147 A6c)", () => {
  for (const [key, season, from, own] of DAYS) {
    const l = LAYOUTS.find((q) => q.key === key)!;
    const plain = maps.get(l.map)!;
    const day = maps.getWith(l.map, new Set([l.hold!]));

    it(`${key}: draws its scenery that day only, on closed ground`, () => {
      expect(plain.scenery.some((m) => m.art === own)).toBe(false);
      expect(added(day, plain).length).toBeGreaterThan(12);
      expect(day.problems()).toEqual([]);
      expect(day.scenery.some((m) => m.art === own)).toBe(true);
      const id = l.hold!.replace("festival-", "");
      expect(
        jsons[l.map]!.layers.filter((q) => q.name.startsWith(`objects-${id}`)),
      ).toEqual([]);
    });

    it(`${key}: has every piece in its season`, () => {
      for (const m of added(day, plain)) {
        if (!isSceneryName(m.art)) throw new Error(m.art);
        expect(sceneryIn(m.art, season), m.art).toBe(m.art);
      }
    });

    it(`${key}: leaves spots, starts, doors and services in reach`, () => {
      const usual = walked(plain, from);
      const reach = walked(day, from);
      expect(usual.size).toBeGreaterThan(200);
      for (const [x, y] of [
        ...l.starts,
        ...Object.values(l.spots),
        ...l.keepClear,
      ])
        if (usual.has(`${x},${y}`))
          expect(reach.has(`${x},${y}`), `${x},${y}`).toBe(true);
      const near = (set: Set<string>, x: number, y: number) =>
        [
          [x, y],
          [x + 1, y],
          [x - 1, y],
          [x, y + 1],
          [x, y - 1],
        ].some((t) => set.has(t.join()));
      for (const e of [...plain.exits, ...plain.services])
        if (near(usual, e.x, e.y))
          expect(near(reach, e.x, e.y), e.id).toBe(true);
      // The festival's own counters too, from the ground beside them.
      for (const s of day.services)
        if (!plain.services.some((q) => q.id === s.id)) {
          expect(near(reach, s.x, s.y), s.id).toBe(true);
          expect(sceneryAt(day.scenery, s.x, s.y), s.id).toBe(true);
        }
    });
  }

  it("leaves the front of the food and of each counter open to see", () => {
    const at = (key: string) =>
      Object.values(LAYOUTS.find((q) => q.key === key)!.spots);
    // A person is two tiles tall: on the row in front they would hide the table.
    const before = (key: string, x0: number, x1: number, y: number) =>
      at(key).filter((t) => t[0] >= x0 && t[0] <= x1 && t[1] === y);
    expect(before("cake-day", 16, 29, 63)).toEqual([]);
    expect(before("midwinter-feast", 66, 77, 66)).toEqual([]);
    expect(before("midwinter-feast", 66, 77, 67)).toEqual([]);
    expect(before("hat-parade", 74, 75, 66)).toEqual([]);
  });

  it("turns the evening visitors to what they look at too", () => {
    const day = 3 * 28 + 16;
    const there = villagersOn(newGame(), "hearthwell", day, 19 * 60);
    expect(there.find((p) => p.id === "odette")?.look).toBe("left");
    expect(there.find((p) => p.id === "pim")?.look).toBe("up");
  });

  it("stands no more than three people side by side outdoors", () => {
    for (const [key] of DAYS.filter((d) => !d[0].endsWith("@hall"))) {
      const at = new Set(
        Object.values(LAYOUTS.find((q) => q.key === key)!.spots).map(String),
      );
      for (const t of at) {
        const [x, y] = t.split(",").map(Number) as [number, number];
        expect(
          [1, 2, 3].every((n) => at.has(`${x + n},${y}`)),
          `${key} ${t}`,
        ).toBe(false);
      }
    }
  });

  it("walks nobody in the Hat Parade over water, a prop or a wall, to and from the line too", () => {
    const l = LAYOUTS.find((q) => q.key === "hat-parade")!;
    const day = maps.getWith("hearthwell", new Set([l.hold!]));
    const closed = (stand: Tile, index: number): string[] => {
      const steps = paradeSteps(stand, index, PARADE_START);
      expect(steps[0]!.p).toEqual(stand);
      expect(steps.at(-1)!.p).toEqual(stand);
      return steps.slice(1).flatMap(({ p: [x, y] }, i) => {
        const [fx, fy] = steps[i]!.p;
        // One way at a time: a slanted leg would cut over what stands beside it.
        expect(x === fx || y === fy, `${fx},${fy} to ${x},${y}`).toBe(true);
        const n = Math.max(Math.abs(x - fx), Math.abs(y - fy));
        return Array.from({ length: n + 1 }, (_, k) => [
          fx + Math.sign(x - fx) * k,
          fy + Math.sign(y - fy) * k,
        ])
          .filter(([cx, cy]) => day.isBlocked(cx!, cy!))
          .map(String);
      });
    };
    PARADE_LINE.forEach((id, i) =>
      expect(closed(l.spots[id]!, i), id).toEqual([]),
    );
    // A player falls in from any tile of the square they can walk to.
    const { x, y, w, h } = PARADE_SQUARE;
    const reach = walked(day, [3, 61]);
    for (let py = y; py < y + h; py++)
      for (let px = x; px < x + w; px++)
        if (reach.has(`${px},${py}`))
          expect(closed([px, py], PARADE_TAIL), `${px},${py}`).toEqual([]);
  });

  it("leaves the pier's planks open to fish from", () => {
    const day = maps.getWith("hearthwell", new Set(["festival-night-market"]));
    for (let y = 65; y <= 69; y++) {
      expect(isPierTile(63, y)).toBe(true);
      expect(day.isBlocked(63, y)).toBe(false);
    }
  });

  it("sets no lantern afloat on the bank, and burns the market's fire and lanterns by night only", () => {
    const market = maps.getWith(
      "hearthwell",
      new Set(["festival-night-market"]),
    );
    const afloat = market.scenery.filter((m) =>
      outByNight(m.art as SceneryName),
    );
    expect(afloat).toHaveLength(5);
    const river = (jsons.hearthwell!.layers.find((l) => l.name === "ground")!
      .data ?? []) as number[];
    const at = (x: number, y: number) => river[y * jsons.hearthwell!.width + x];
    for (const m of afloat)
      expect(at(m.x, m.y), `${m.x},${m.y}`).toBe(at(59, 70));
    expect(market.scenery.some((m) => m.art === "bonfire-lit")).toBe(false);
    expect(litScenery("bonfire")).toBe("bonfire-lit");
    expect(outByNight("market-lanterns")).toBe(false);
  });

  it("lights the evening pieces, each on the unlit one's lot", () => {
    for (const dark of [
      "feast-tree",
      "feast-table-west",
      "feast-table-east",
      "market-lanterns",
      "market-curios",
      "market-trader",
      "market-hats",
      "pier-booth",
      "hall-spread-a",
      "hall-spread-b",
      "hall-candles",
      "hall-pudding",
      "hall-tree",
    ] as const) {
      const lit = litScenery(dark)!;
      expect(lit).toBe(`${dark}-lit`);
      expect(SCENERY_PIECES[lit]).toEqual(SCENERY_PIECES[dark]);
    }
    const market = maps.getWith(
      "hearthwell",
      new Set(["festival-night-market"]),
    );
    expect(sceneryGlows(market.scenery).length).toBeGreaterThan(12);
  });
});
