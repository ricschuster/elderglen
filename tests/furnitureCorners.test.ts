import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import {
  FURN_CORNER_MAP,
  FURN_STAND_KINDS,
  furnStandStock,
} from "../src/core/furniturecorners";
import { newGame } from "../src/core/save";
import { counterShutLine } from "../src/core/shophours";
import { furnStyle } from "../src/core/shopoffers";
import { SHOPS } from "../src/core/villagers";

const CORNERS = [
  ["human", "general-store", "furn-stand-human", "furn-human"],
  ["elf", "healer", "furn-stand-elf", "furn-elf"],
  ["dwarf", "library", "furn-stand-dwarf", "furn-dwarf"],
  ["wizard", "hermit-tower", "furn-stand-wizard", "furn-wizard"],
] as const;

function when(day: number, h: number, weather: "sunny" | "rainy" = "sunny") {
  const g = newGame();
  g.day.clock.day = day;
  g.day.clock.minutes = h * 60;
  g.weather = weather;
  return g;
}

describe("furniture corners on the maps (note 132 S2)", () => {
  for (const [style, mapId, kind, stock] of CORNERS) {
    it(`has one ${style} stand on a reachable tile in ${mapId}`, () => {
      const map = maps.get(mapId);
      const stands = map.services.filter((s) =>
        FURN_STAND_KINDS.includes(s.kind),
      );
      expect(stands).toHaveLength(1);
      const s = stands[0]!;
      expect(s.kind).toBe(kind);
      expect(furnStandStock(kind)).toBe(stock);
      expect(furnStyle(furnStandStock(kind))).toBe(style);
      expect(FURN_CORNER_MAP[style]).toBe(mapId);
      expect(map.isBlocked(s.x, s.y)).toBe(true);
      const from = map.entries[0]!;
      const walk = map.reachable(from);
      const next = [
        [1, 0],
        [-1, 0],
        [0, 1],
        [0, -1],
      ].some(([dx, dy]) => walk.has(`${s.x + dx!},${s.y + dy!}`));
      expect(next).toBe(true);
      // The stand does not sit on a door, an entry or another service.
      expect(map.exitAt(s.x, s.y)).toBeUndefined();
      expect(
        map.services.filter((o) => o.x === s.x && o.y === s.y),
      ).toHaveLength(1);
    });
  }

  it("keeps the counters' own services", () => {
    expect(maps.get("library").serviceAt(19, 26)?.kind).toBe("counter-library");
    expect(maps.get("healer").serviceAt(4, 21)?.kind).toBe("counter-healer");
    expect(maps.get("general-store").serviceAt(4, 28)?.kind).toBe("shop");
    expect(maps.get("hermit-tower").serviceAt(12, 27)?.kind).toBe("hermit");
  });

  it("keeps each corner on its shop's hours", () => {
    expect(
      counterShutLine(when(1, 10), "general-store", "furn-stand-human"),
    ).toBe("");
    expect(
      counterShutLine(when(1, 7), "general-store", "furn-stand-human"),
    ).toMatch(/opens at 9:00 am/);
    // Wed (day 3) the store is shut; Sat (day 6) the healer is.
    expect(
      counterShutLine(when(3, 10), "general-store", "furn-stand-human"),
    ).toMatch(/shut today/);
    expect(counterShutLine(when(6, 10), "healer", "furn-stand-elf")).toMatch(
      /shut today/,
    );
    expect(counterShutLine(when(1, 11), "library", "furn-stand-dwarf")).toMatch(
      /shut today/,
    );
    expect(counterShutLine(when(2, 11), "library", "furn-stand-dwarf")).toBe(
      "",
    );
    // Spring 21 is a festival day, noon to 6 pm.
    expect(counterShutLine(when(21, 13), "healer", "furn-stand-elf")).toMatch(
      /festival|shut/i,
    );
  });

  it("opens the hermit's corner 9 to 5 every day, in rain too", () => {
    const k = "furn-stand-wizard";
    expect(counterShutLine(when(1, 8), "hermit-tower", k)).toMatch(
      /opens at 9:00 am/,
    );
    for (const d of [1, 2, 3, 4, 5, 6, 7]) {
      expect(counterShutLine(when(d, 12), "hermit-tower", k), `day ${d}`).toBe(
        "",
      );
      expect(counterShutLine(when(d, 12, "rainy"), "hermit-tower", k)).toBe("");
    }
    expect(counterShutLine(when(1, 17), "hermit-tower", k)).toMatch(
      /shut for the day/,
    );
    expect(SHOPS.find((s) => s.id === "hermit-corner")?.keeper).toBe(
      "rosmarin",
    );
    // Her elderfruit counter keeps no hours.
    expect(counterShutLine(when(1, 8), "hermit-tower", "hermit")).toBe("");
  });
});

describe("coverings at the corners (note 135 ruling 3)", () => {
  it("each corner lists its own coverings and sells them into the pack", async () => {
    const { offerIds, shopBuy } = await import("../src/core/shopoffers");
    const { DECOR } = await import("../src/core/decor");
    for (const [style, , , stock] of CORNERS) {
      const own = DECOR.filter((d) => d.seller === style).map((d) => d.id);
      expect(own.length, style).toBeGreaterThan(0);
      const g = newGame();
      g.money = 10000;
      expect(offerIds(g, stock)).toEqual(expect.arrayContaining(own));
      expect(shopBuy(g, stock, own[0]!, 1)).toBeUndefined();
      expect(g.inventory.count(own[0]!)).toBe(1);
      expect(g.money).toBe(10000 - DECOR.find((d) => d.id === own[0])!.price);
    }
  });

  it("does not say counter twice for Cuthbert's post counter", () => {
    const line = counterShutLine(when(1, 3), "outpost", "counter-outpost");
    expect(line).toContain("post counter");
    expect(line).not.toContain("counter counter");
  });
});
