import { describe, expect, it } from "vitest";
import { doorStops, isWalkThrough } from "../src/core/doorstep";
import { maps } from "../src/content/maps";
import { farmMapOf } from "../src/core/farmtypes";
import { newGame } from "../src/core/save";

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
});
