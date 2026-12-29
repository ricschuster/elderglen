import { describe, expect, it } from "vitest";
import { doorStops, exitLanding, isWalkThrough } from "../src/core/doorstep";
import { isOutdoorMap, outdoorWorld } from "../src/core/blocking";
import { exitOpen } from "../src/core/map";
import { maps } from "../src/content/maps";
import { farmMapOf } from "../src/core/farmtypes";
import { festivalGate, festivalGateHolds } from "../src/core/festivals";
import { newGame } from "../src/core/save";
import { FarmMap } from "../src/core/map";
import { BUILT_FLOORS, floorLayout, floorMapJson } from "../src/core/mines";

describe("doors under the player's feet (note 146 G24)", () => {
  const g = newGame();
  const farm = farmMapOf(g);

  it("stops the farmer in front of a door opened by hand", () => {
    for (const id of ["house", "cave", "greenhouse"]) {
      const e = farm.exits.find((x) => x.id === id)!;
      expect(doorStops(g, farm, "farm", e.x, e.y), id).toBe(true);
    }
  });

  it("leaves open land and plain ground alone", () => {
    const e = farm.exits.find((x) => x.id === "hearthwell")!;
    expect(isWalkThrough(g, farm, "farm", e)).toBe(true);
    expect(doorStops(g, farm, "farm", e.x, e.y)).toBe(false);
    expect(doorStops(g, farm, "farm", 46, 40)).toBe(false);
  });

  it("does not stop anyone at the site of an unbuilt coop or barn", () => {
    const h = newGame();
    const e = farm.exits.find((x) => x.id === "coop")!;
    expect(doorStops(h, farm, "farm", e.x, e.y)).toBe(false);
    h.animals.coopBuilt = true;
    expect(doorStops(h, farm, "farm", e.x, e.y)).toBe(true);
  });

  it("walks out of every room through its way out, never stopped there", () => {
    for (const id of maps.ids) {
      const map = maps.get(id);
      const out = map.exits.find((e) => e.id === "door");
      if (out) expect(doorStops(g, map, id, out.x, out.y), id).toBe(false);
    }
  });

  it("walks through an outlying shop's door while it is open, and stops while shut", () => {
    const h = newGame();
    const map = maps.get("delta");
    const e = map.exits.find((x) => x.id === "fisher")!;
    h.day.clock.minutes = 420;
    expect(doorStops(h, map, "delta", e.x, e.y)).toBe(true);
    h.day.clock.minutes = 720;
    expect(doorStops(h, map, "delta", e.x, e.y)).toBe(false);
  });

  it("leaves a free tile before every door to stand on", () => {
    for (const id of maps.ids) {
      const map = maps.get(id);
      for (const e of map.exits) {
        if (!doorStops(g, map, id, e.x, e.y)) continue;
        const free = Array.from(
          { length: e.w },
          (_, i) =>
            !map.isBlocked(e.x + i, e.y + e.h) ||
            !map.isBlocked(e.x + i, e.y - 1),
        );
        expect(free.some(Boolean), `${id}:${e.id}`).toBe(true);
      }
    }
  });

  it("walks through every map edge that leads outdoors, and lands clear of the way back", () => {
    const narrow: string[] = [];
    for (const id of maps.ids) {
      const map = maps.get(id);
      if (!outdoorWorld(map, id)) continue;
      for (const e of map.exits) {
        const edge =
          e.x === 0 ||
          e.y === 0 ||
          e.x + e.w >= map.width ||
          e.y + e.h >= map.height;
        const to = maps.get(e.map);
        if (!edge || !isOutdoorMap(to, e.map)) continue;
        const name = `${id}:${e.id}`;
        if (Math.max(e.w, e.h) < 3) narrow.push(name);
        expect(isWalkThrough(g, map, id, e), name).toBe(true);
        expect(doorStops(g, map, id, e.x, e.y), name).toBe(false);
        const at = to.entry(e.entry)!;
        const back = to.exitAt(at.x, at.y);
        expect(back && isWalkThrough(g, to, e.map, back), name).toBeFalsy();
      }
    }
    expect(narrow).toEqual(["forest:to_secret_woods"]);
  });

  it("walks through a festival's gate on its day only (note 82 decision 11)", () => {
    const map = maps.get("hearthwell");
    for (const id of ["green", "hedge"]) {
      const gate = map.exits.find((e) => e.requires === festivalGate(id))!;
      const g = newGame();
      let open = 0;
      for (let day = 1; day <= 112; day++) {
        g.day.clock.day = day;
        const today = festivalGateHolds(day).includes(festivalGate(id));
        if (today) open++;
        expect(isWalkThrough(g, map, "hearthwell", gate)).toBe(today);
        expect(doorStops(g, map, "hearthwell", gate.x, gate.y)).toBe(!today);
      }
      expect(open).toBeGreaterThan(0);
    }
  });

  it("keeps the way to the Secret Woods shut behind its log", () => {
    const forest = maps.get("forest");
    const e = forest.exits.find((x) => x.id === "to_secret_woods")!;
    expect(exitOpen(e, new Set())).toBe(false);
    expect(exitOpen(e, new Set(["secret-log-cleared"]))).toBe(true);
    // The log lies across the whole opening.
    for (let y = e.y; y < e.y + e.h; y++) {
      const across = Array.from({ length: 12 }, (_, x) => x + 1);
      expect(
        across.some((x) => forest.logAt(x, y) || forest.isBlocked(x, y)),
      ).toBe(true);
    }
  });
});

describe("where an exit comes out (note 148)", () => {
  it("finds the tile past a door, and the hall above the mine's first floor", () => {
    const g = newGame();
    const house = farmMapOf(g).exits.find((x) => x.id === "house")!;
    expect(exitLanding(house, g.farmType)).toBeDefined();
    const up = FarmMap.fromTiled(floorMapJson(floorLayout(1, 5))).exits[0]!;
    expect(exitLanding(up, g.farmType)).toBeDefined();
  });

  it("lets the ladder up be used on every floor", () => {
    for (let f = 2; f <= BUILT_FLOORS; f++) {
      const map = FarmMap.fromTiled(floorMapJson(floorLayout(f, 5)));
      expect(map.exits.map((e) => e.map)).toContain(`mine-${f - 1}`);
      for (const e of map.exits)
        expect(() => exitLanding(e, "standard"), `floor ${f}`).not.toThrow();
    }
  });
});
