import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import {
  exitHome,
  exitToward,
  homeLegs,
  legWords,
  nextStretch,
  wayAhead,
  wayOn,
  wayField,
} from "../src/core/homeway";

const open = (id: string) =>
  maps.get(id).exits.filter((e) => e.requires === undefined);

const legs = (id: string, x: number, y: number): string[] => {
  const m = maps.get(id);
  const f = wayField(
    {
      width: m.width,
      height: m.height,
      blocked: (tx, ty) => m.isBlocked(tx, ty),
      isPath: (tx, ty) => m.isPath(tx, ty),
    },
    exitHome(id, open)!,
  );
  return homeLegs(f, { x, y });
};

describe("the next stretch", () => {
  const open9 = {
    width: 60,
    height: 60,
    blocked: (x: number, y: number) => x > 2 && y < 40 && x < 50,
    isPath: () => true,
  };
  const f = wayField(open9, { x: 55, y: 45, w: 1, h: 1 });
  it("says how far the first one goes, so nobody walks past the turn", () => {
    expect(nextStretch(f, { x: 1, y: 2 })).toMatch(
      /^south about 40 steps, then east$/,
    );
    expect(nextStretch(f, { x: 1, y: 34 })).toMatch(
      /^(south|south-east|east) /,
    );
  });
  it("is silent close by", () => {
    expect(nextStretch(f, { x: 54, y: 45 })).toBe("");
  });
});

describe("the way home", () => {
  it("takes the first way out toward the house", () => {
    expect(exitHome("farm", open)?.map).toBe("house");
    expect(exitHome("farm-woodland", open)?.map).toBe("house");
    expect(exitHome("forest", open)?.map).toBe("farm");
    expect(exitHome("hearthwell", open)?.map).toBe("farm");
    expect(exitHome("delta", open)?.map).toBe("farm");
    expect(exitHome("x", () => [])).toBeUndefined();
  });
  it("finds the way to any other place, and none to the map one stands on", () => {
    const to = (from: string, map: string) =>
      exitToward(from, open, (m) => m === map)?.map;
    expect(to("farm", "delta")).toBe("delta");
    expect(to("farm", "hall")).toBe("hearthwell");
    expect(to("forest", "hall")).toBe(to("forest", "hearthwell"));
    expect(to("farm", "nowhere")).toBeUndefined();
  });
  it("goes round by the road from the hermit's tower, not east through the trees", () => {
    expect(legs("forest", 24, 95)).toEqual(["east", "north", "east", "south"]);
    expect(legWords(legs("forest", 35, 100))).toBe("north, east, then south");
  });
  it("names the house's side on the farm, and nothing beside the door", () => {
    expect(legs("farm", 46, 2).join()).toMatch(/south|east/);
    expect(legs("farm", 62, 14)).toEqual([]);
  });
  it("follows a road round a wood that could be crossed", () => {
    // A road along the top and down the right side; open ground in between.
    const f = wayField(
      {
        width: 30,
        height: 30,
        blocked: () => false,
        isPath: (x, y) => y === 0 || x === 29,
      },
      { x: 29, y: 29, w: 1, h: 1 },
    );
    expect(homeLegs(f, { x: 0, y: 0 })).toEqual(["east", "south"]);
  });
  it("gives the next tiles for the lights on the ground, and none close by", () => {
    const f = wayField(
      { width: 20, height: 3, blocked: () => false, isPath: () => true },
      { x: 19, y: 1, w: 1, h: 1 },
    );
    const ahead = wayAhead(f, { x: 2, y: 1 }, 5);
    expect(ahead).toEqual([4, 5, 6, 7, 8].map((x) => ({ x, y: 1 })));
    expect(wayAhead(f, { x: 16, y: 1 }, 5)).toEqual([]);
  });

  it("goes round litter and not between it, where there is room (player n12)", () => {
    // Stones on both sides of the straight line, open ground above.
    const f = wayField(
      {
        width: 20,
        height: 9,
        blocked: (x, y) => x > 3 && x < 16 && (y === 6 || y === 8),
        isPath: () => false,
      },
      { x: 19, y: 7, w: 1, h: 1 },
    );
    const way = wayOn(f, { x: 0, y: 7 });
    expect(way.at(-1)).toEqual({ x: 19, y: 7 });
    expect(way.some((t) => t.y < 6)).toBe(true);
  });

  it("is silent where the way is shut", () => {
    const f = wayField(
      {
        width: 20,
        height: 3,
        blocked: (x) => x === 10,
        isPath: () => false,
      },
      { x: 19, y: 1, w: 1, h: 1 },
    );
    expect(homeLegs(f, { x: 0, y: 1 })).toEqual([]);
  });
});
