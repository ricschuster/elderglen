import { describe, expect, it } from "vitest";
import json from "../src/content/maps/farm-cave.json";
import pieces from "../src/content/room-pieces.json";
import { maps } from "../src/content/maps";
import type { TiledMapJson } from "../src/core/map";
import {
  lampBuiltins,
  pieceKey,
  roomsOf,
  rowsOver,
} from "../src/core/interior-rooms";
import { unreachableMarkers } from "./helpers/interior";

const sheets = Object.values(
  import.meta.glob<{ cell: [number, number]; names: string[] }>(
    "../art/interiors/interior-cave-*.json",
    { eager: true, import: "default" },
  ),
);
const size = new Map(
  sheets.flatMap((s) => s.names.map((n) => [n, s.cell] as const)),
);
const map = json as unknown as TiledMapJson;
const { plan, set } = roomsOf("farm-cave")!;
const m = maps.get("farm-cave");

describe("the farm cave inside (note 142 N7a)", () => {
  it("draws its shell as one picture of the map, with the rock above the map's edge as another", () => {
    const w = map.width * 16;
    expect(size.get("int-cave-cave-shell")).toEqual([w, map.height * 16]);
    expect(size.get("int-cave-cave-shell-over")).toEqual([
      w,
      rowsOver("farm-cave") * 16,
    ]);
  });

  it("keeps the day at the way out as a picture of its own, so it goes with the daylight (N7b)", () => {
    expect(size.get("int-cave-cave-shell-day")).toEqual(
      size.get("int-cave-cave-shell"),
    );
  });

  it("holds a picture for each of the two choices, the boxes one tile wide on the ledge", () => {
    for (const b of ["", "-b"]) {
      expect(size.has(`int-cave-bat-roost${b}`)).toBe(true);
      expect(size.get(`int-cave-mushroom-box${b}`)![0]).toBe(16);
    }
    const boxes = m.services.filter((s) => s.kind === "mushroom-box");
    expect(boxes).toHaveLength(6);
    for (const b of boxes) expect(m.isBlocked(b.x, b.y)).toBe(true);
  });

  it("lights the boxes, the dehydrator and most of the floor with its one lantern", () => {
    const [lamp, ...rest] = lampBuiltins(plan, set, () => undefined);
    expect(rest).toEqual([]);
    expect(pieces.standing).toContain(lamp!.name);
    expect(size.has(pieceKey(set.prefix, lamp!.name))).toBe(true);
    for (const [x, y] of [
      [2, 1],
      [9, 1],
      [2, 5],
      [8, 5],
      [5, 6],
    ] as const)
      expect(
        Math.hypot(lamp!.light.x - x, lamp!.light.y - y),
        `${x},${y}`,
      ).toBeLessThan(lamp!.radius);
  });

  it("keeps every marker in reach", () => {
    expect(unreachableMarkers("farm-cave")).toEqual([]);
  });
});
