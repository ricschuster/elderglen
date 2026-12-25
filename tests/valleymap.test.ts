import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import {
  areaOf,
  sightOf,
  stepArea,
  VALLEY_AREAS,
  VALLEY_ROADS,
} from "../src/core/valleymap";

const area = (id: string) => VALLEY_AREAS.find((a) => a.id === id)!;

/** Every exit that leads from one area to another. */
const crossings = maps.ids.flatMap((from) => {
  const map = maps.get(from);
  return map.exits
    .map((e) => ({ from, to: e.map, exit: e, map }))
    .filter((c) => {
      const a = area(areaOf(c.from));
      const b = area(areaOf(c.to));
      // The beach is a part of the delta's own map, so it has no road of its own.
      return a.id !== b.id && !a.within && !b.within;
    });
});

describe("valley map", () => {
  it("has every game map in exactly one area", () => {
    for (const id of maps.ids)
      expect(
        VALLEY_AREAS.filter((a) => a.maps.includes(id)).map((a) => a.id),
        id,
      ).toHaveLength(1);
    for (const a of VALLEY_AREAS)
      for (const id of a.maps) expect(maps.ids).toContain(id);
  });

  it("has the roads the exits make, and no others", () => {
    const key = (a: string, b: string) => [a, b].sort().join(" ");
    const real = new Set(
      crossings.map((c) => key(areaOf(c.from), areaOf(c.to))),
    );
    expect([...real].sort()).toEqual(
      VALLEY_ROADS.map(([a, b]) => key(a, b)).sort(),
    );
  });

  it("agrees with the edge each exit is on", () => {
    let seen = 0;
    for (const { from, to, exit, map } of crossings) {
      const a = area(areaOf(from));
      const b = area(areaOf(to));
      const note = `${from} to ${to}`;
      const sides: [boolean, number][] = [
        [exit.x <= 0, a.x - b.x],
        [exit.x + exit.w >= map.width, b.x - a.x],
        [exit.y <= 0, a.y - b.y],
        [exit.y + exit.h >= map.height, b.y - a.y],
      ];
      for (const [on, towards] of sides) {
        if (!on) continue;
        seen++;
        expect(towards, note).toBeGreaterThan(0);
      }
    }
    expect(seen).toBeGreaterThanOrEqual(8);
  });

  it("places indoors, mine floors and the beach", () => {
    expect(areaOf("house")).toBe("farm");
    expect(areaOf("hall")).toBe("hearthwell");
    expect(areaOf("mine-12")).toBe("mines");
    expect(areaOf("delta", 10)).toBe("delta");
    expect(areaOf("delta", 70)).toBe("beach");
    expect(areaOf("cabin-someone")).toBe("farm");
  });

  it("hides the secret woods until found and fades what is shut", () => {
    const none = new Set<string>();
    const never = () => false;
    expect(sightOf(area("secret-woods"), none, never)).toBe("hidden");
    expect(
      sightOf(area("secret-woods"), new Set(["secret-log-cleared"]), never),
    ).toBe("open");
    expect(
      sightOf(area("secret-woods"), none, (id) => id === "secret-woods"),
    ).toBe("open");
    expect(sightOf(area("cove"), none, never)).toBe("faint");
    expect(sightOf(area("cove"), new Set(["cove-open"]), never)).toBe("open");
    expect(sightOf(area("forest"), none, never)).toBe("open");
  });

  it("steps between areas by arrow", () => {
    expect(stepArea(VALLEY_AREAS, "farm", 0, -1)).toBe("forest");
    expect(stepArea(VALLEY_AREAS, "farm", 1, 0)).toBe("hearthwell");
    expect(stepArea(VALLEY_AREAS, "mines", 1, 0)).toBe("mines");
    // Every area can be reached from the farm.
    const found = new Set(["farm"]);
    for (const id of found)
      for (const [dx, dy] of [
        [1, 0],
        [-1, 0],
        [0, 1],
        [0, -1],
      ])
        found.add(stepArea(VALLEY_AREAS, id, dx!, dy!));
    expect(found.size).toBe(VALLEY_AREAS.length);
  });
});
