import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import {
  clampSpot,
  clampView,
  edgePush,
  firstSpot,
  judgeSpot,
  pressMeans,
  spotUnder,
  standingRect,
  thingRect,
  viewShowing,
  type Thing,
} from "../src/core/placeview";
import { FARM_TYPES } from "../src/core/farmtypes";
import { newGame, serialize } from "../src/core/save";

const THINGS: Thing[] = [
  "coop",
  "barn",
  "stable",
  "silo",
  "greenhouse",
  "pond",
  "cabin",
];
const FARM = { width: 80, height: 65 };

describe("the spot", () => {
  it("opens where the building stands, else in front of the farm house", () => {
    const size = { w: 6, h: 3 };
    expect(firstSpot({ x: 9, y: 7 }, { x: 40, y: 10 }, size, FARM)).toEqual({
      x: 9,
      y: 7,
    });
    expect(firstSpot(undefined, { x: 40, y: 10 }, size, FARM)).toEqual({
      x: 37,
      y: 13,
    });
    expect(firstSpot(undefined, undefined, size, FARM)).toEqual({
      x: 37,
      y: 31,
    });
  });

  it("stays on the farm, with a row in front", () => {
    const size = { w: 6, h: 3 };
    expect(clampSpot({ x: -4, y: -1 }, size, FARM)).toEqual({ x: 0, y: 0 });
    expect(clampSpot({ x: 99, y: 99 }, size, FARM)).toEqual({ x: 74, y: 61 });
  });

  it("has the pointer's tile in its middle", () => {
    expect(spotUnder({ x: 10, y: 10 }, { w: 5, h: 5 })).toEqual({ x: 8, y: 8 });
    expect(spotUnder({ x: 10, y: 10 }, { w: 4, h: 2 })).toEqual({ x: 8, y: 9 });
  });

  it("is judged on every farm type, for every building, without a change to the game", () => {
    for (const type of FARM_TYPES) {
      const g = newGame();
      g.farmType = type.id;
      const map = maps.get(type.map);
      const before = serialize(g);
      for (const thing of THINGS) {
        const size = thingRect(thing, 0, 0);
        const at = firstSpot(
          standingRect(g, type.map, thing),
          map.entry("from_house"),
          size,
          map,
        );
        const spot = judgeSpot(g, map, type.map, thing, at.x, at.y);
        expect(spot.squares.length).toBeGreaterThanOrEqual(size.w * size.h);
        expect(spot.free).toBe(spot.squares.every((s) => s.free));
        expect(spot.line).toMatch(/\.$/);
      }
      // What is saved during the view is what was saved at the counter.
      expect(serialize(g)).toBe(before);
    }
  });

  it("says what is in the way, and marks its squares", () => {
    const g = newGame();
    const map = maps.get("farm");
    const rock = [...g.rocks.each()][0]!;
    const spot = judgeSpot(g, map, "farm", "silo", rock.x, rock.y);
    expect(spot.free).toBe(false);
    expect(
      spot.squares.find((s) => s.x === rock.x && s.y === rock.y)?.free,
    ).toBe(false);
    expect(spot.line).toMatch(/^(In the way|Not here): /);
  });
});

describe("a press", () => {
  it("of the mouse builds, says why not, or brings the spot", () => {
    const mouse = { touch: false, onSpot: true, free: true };
    expect(pressMeans(mouse)).toBe("build");
    expect(pressMeans({ ...mouse, free: false })).toBe("refuse");
    expect(pressMeans({ ...mouse, onSpot: false })).toBe("move");
  });
  it("of a finger never builds", () => {
    const finger = { touch: true, onSpot: true, free: true };
    expect(pressMeans(finger)).toBe("drag");
    expect(pressMeans({ ...finger, onSpot: false })).toBe("pan");
  });
});

describe("the view", () => {
  it("moves for a pointer at the window's edge", () => {
    expect(edgePush(500, 300, 1000, 600, 30)).toEqual({ x: 0, y: 0 });
    expect(edgePush(3, 590, 1000, 600, 30)).toEqual({ x: -1, y: 1 });
    expect(edgePush(999, 0, 1000, 600, 30)).toEqual({ x: 1, y: -1 });
  });

  it("stops at the farm's edges, and centres a farm smaller than the window", () => {
    const farm = { x: 0, y: -10, w: 1000, h: 800 };
    const view = { x: -50, y: 900, w: 400, h: 300 };
    expect(clampView(view, farm)).toEqual({ x: 0, y: 490, w: 400, h: 300 });
    expect(clampView({ ...view, w: 1200 }, farm).x).toBe(-100);
  });

  it("follows the spot only as far as it must", () => {
    const view = { x: 100, y: 100, w: 400, h: 300 };
    const room = { x: 20, top: 30, bottom: 10 };
    const inside = { x: 200, y: 200, w: 50, h: 50 };
    expect(viewShowing(view, inside, room)).toEqual(view);
    expect(viewShowing(view, { ...inside, x: 480 }, room).x).toBe(150);
    expect(viewShowing(view, { ...inside, y: 90 }, room).y).toBe(60);
    // Too big for the window: its middle.
    expect(viewShowing(view, { x: 0, y: 200, w: 600, h: 50 }, room).x).toBe(
      100,
    );
  });
});
