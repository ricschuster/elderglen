import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import { DAYS_PER_SEASON } from "../src/core/calendar";
import { FESTIVALS } from "../src/core/festivals";
import { festivalHolds, festivalLayout } from "../src/core/festivalroutes";
import type { FarmMap } from "../src/core/map";
import { relayoutSave } from "../src/core/relayout";
import { newGame } from "../src/core/save";
import { sceneryAt, sceneryGlows } from "../src/core/scenerymark";
import { TIDE_BRIDGE_FLAG } from "../src/core/tidebridge";

const plain = maps.getWith("delta", new Set());
const mended = maps.getWith("delta", new Set([TIDE_BRIDGE_FLAG]));

/** The tiles walked to from the farm, trees in the way. */
function walked(map: FarmMap): Set<string> {
  const from = map.entry("from_farm")!;
  const trees = new Set(map.trees.map((t) => `${t.x},${t.y}`));
  const seen = new Set([`${from.x},${from.y}`]);
  const queue = [[from.x, from.y]];
  for (const [x, y] of queue)
    for (const [dx, dy] of [
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
    ]) {
      const [nx, ny] = [x! + dx!, y! + dy!];
      const key = `${nx},${ny}`;
      if (seen.has(key) || map.isBlocked(nx, ny) || trees.has(key)) continue;
      seen.add(key);
      queue.push([nx, ny]);
    }
  return seen;
}
const box = (x0: number, y0: number, x1: number, y1: number) => {
  const out: [number, number][] = [];
  for (let y = y0; y <= y1; y++)
    for (let x = x0; x <= x1; x++) out.push([x, y]);
  return out;
};

describe("Lamplight Evening's launch line (note 147 R4)", () => {
  it("holds every tile of the shore that faces the sea", () => {
    const f = FESTIVALS.find((x) => x.id === "lamplight-evening")!;
    const zone = f.place!.zone!;
    const evening = maps.getWith(
      "delta",
      new Set(festivalHolds(DAYS_PER_SEASON + f.day)),
    );
    const line = evening.regions.find((r) => r.id === "launch-line")!;
    const within = (x: number, y: number) =>
      x >= line.x && x < line.x + line.w && y >= line.y && y < line.y + line.h;
    // The pier's deck (x 80 to 82) and what lies past it are no shore to launch from.
    const shore = [...walked(evening)]
      .map((k) => k.split(",").map(Number) as [number, number])
      .filter(
        ([x, y]) =>
          x >= zone.x &&
          x < 80 &&
          y >= zone.y &&
          y < zone.y + zone.h &&
          evening.waterKindAt(x, y + 1) === "sea",
      );
    expect(shore.map(([x]) => x).sort()).toEqual(
      box(67, 0, 79, 0).map(([x]) => x),
    );
    expect(shore).toContainEqual([74, 52]);
    expect(shore.filter(([x, y]) => !within(x, y))).toEqual([]);
  });
});

describe("the reshaped delta (note 147 M4)", () => {
  const reach = walked(plain);

  it("leads from the farm to every exit, trees in the way", () => {
    for (const e of plain.exits)
      expect(
        box(e.x, e.y, e.x + e.w - 1, e.y + e.h - 1).filter(
          ([x, y]) => !reach.has(`${x},${y}`),
        ),
        e.id,
      ).toEqual([]);
    for (const e of plain.entries)
      expect(reach.has(`${e.x},${e.y}`), e.name).toBe(true);
  });

  it("opens every deck from side to side and shuts the rows beside it", () => {
    for (const [name, deck, shut] of [
      [
        "river",
        box(61, 35, 66, 37),
        [...box(61, 34, 66, 34), ...box(61, 38, 66, 38)],
      ],
      [
        "side channel",
        box(49, 23, 53, 24),
        [...box(50, 22, 52, 22), ...box(50, 25, 52, 25)],
      ],
      [
        "creek",
        box(15, 53, 19, 54),
        [...box(17, 52, 18, 52), ...box(17, 55, 18, 55)],
      ],
      [
        "pier",
        box(80, 48, 82, 58),
        [...box(80, 59, 82, 59), ...box(79, 53, 79, 58)],
      ],
      [
        "dock",
        box(24, 54, 28, 57),
        [[24, 58], [28, 58], ...box(25, 59, 27, 59)],
      ],
    ] as const) {
      for (const [x, y] of deck)
        expect(reach.has(`${x},${y}`), `${name} ${x},${y}`).toBe(true);
      for (const [x, y] of shut)
        expect(plain.isBlocked(x, y), `${name} ${x},${y}`).toBe(true);
    }
  });

  it("opens the tide pool footbridge only once it is mended", () => {
    const over = walked(mended);
    for (const [x, y] of box(85, 44, 90, 47)) {
      expect(over.has(`${x},${y}`), `${x},${y}`).toBe(true);
      if (x >= 86 && x <= 89) expect(plain.isBlocked(x, y)).toBe(true);
    }
    for (const y of [43, 48])
      for (const [x] of box(85, y, 90, y))
        expect(mended.isBlocked(x, y), `${x},${y}`).toBe(true);
    const art = (m: FarmMap) =>
      m.scenery.map((s) => s.art).filter((a) => a.startsWith("tidebridge"));
    expect(art(plain)).toEqual(["tidebridge-ruined"]);
    expect(art(mended).sort()).toEqual(["tidebridge", "tidebridge-front"]);
    expect(plain.waterKindAt(87, 50)).toBe("sea");
  });

  it("keeps each water its kind round the bends", () => {
    for (const [x, y, kind] of [
      [63, 1, "river"],
      [55, 18, "river"],
      [44, 31, "river"],
      [63, 46, "river"],
      [25, 11, "marsh-lake"],
      [17, 51, "marsh-lake"],
      [26, 62, "marsh-lake"],
      [88, 41, "sea"],
      [60, 56, "sea"],
    ] as const)
      expect(plain.waterKindAt(x, y), `${x},${y}`).toBe(kind);
  });

  it("frees a player saved on a tile that is closed now", () => {
    expect(plain.layoutRev).toBeGreaterThan(1);
    const g = newGame();
    for (const [x, y] of [
      [26, 60],
      [93, 25],
      [54, 58],
      [97, 30],
    ] as const) {
      g.at = { map: "delta", x, y };
      relayoutSave(g, { delta: 1 }, (id) => maps.get(id));
      expect(g.at.map).toBe("delta");
      expect(reach.has(`${g.at.x},${g.at.y}`), `${x},${y}`).toBe(true);
    }
  });
});

describe("Lamplight Evening in its own pictures (note 147 M4)", () => {
  const l = festivalLayout(
    FESTIVALS.find((f) => f.id === "lamplight-evening")!,
  )!;
  const day = maps.getWith("delta", new Set([l.hold!]));
  const festive = /^(lantern|float-lantern|bunting|bonfire|driftwood-bench)/;

  it("shows its scenery that evening only", () => {
    expect(
      day.scenery.filter((m) => festive.test(m.art)).length,
    ).toBeGreaterThan(25);
    expect(plain.scenery.filter((m) => festive.test(m.art))).toEqual([]);
    // The fisher's gear is cleared off the shore, and its ground with it.
    expect(plain.isBlocked(71, 49)).toBe(true);
    expect(day.isBlocked(71, 49)).toBe(false);
  });

  it("leaves every spot, start and exit in reach and the stall under its service", () => {
    const reach = walked(day);
    for (const t of [...l.starts, ...Object.values(l.spots), ...l.keepClear])
      expect(reach.has(`${t[0]},${t[1]}`), String(t)).toBe(true);
    for (const e of day.exits)
      expect(reach.has(`${e.x},${e.y}`), e.id).toBe(true);
    const stall = day.services.find((s) => s.id === "lantern-stall")!;
    expect(sceneryAt(day.scenery, stall.x, stall.y)).toBe(true);
  });

  it("floats its lanterns on the sea, and every lit piece gives soft light", () => {
    const floats = day.scenery.filter((m) => m.art.startsWith("float-lantern"));
    for (const m of floats) expect(day.isWater(m.x, m.y)).toBe(true);
    const glows = sceneryGlows(day.scenery);
    for (const m of day.scenery)
      if (/^(lantern|float-lantern|bonfire|dock-lantern)/.test(m.art))
        expect(
          glows.some((g) => g.x === m.x && g.y === m.y && g.soft),
          m.art,
        ).toBe(true);
  });
});
