import { describe, expect, it } from "vitest";
import json from "../src/content/maps/quarry-tent.json";
import pieces from "../src/content/room-pieces.json";
import { maps } from "../src/content/maps";
import type { TiledMapJson } from "../src/core/map";
import {
  lampBuiltins,
  pieceKey,
  roomsOf,
  windowBuiltins,
} from "../src/core/interior-rooms";
import { unreachableMarkers } from "./helpers/interior";

const sheets = Object.values(
  import.meta.glob<{ cell: [number, number]; names: string[] }>(
    "../art/interiors/interior-tent-*.json",
    { eager: true, import: "default" },
  ),
);
const size = new Map(
  sheets.flatMap((s) => s.names.map((n) => [n, s.cell] as const)),
);
const map = json as unknown as TiledMapJson;
const { plan, set } = roomsOf("quarry-tent")!;
const m = maps.get("quarry-tent");
const wide = (n: string) => size.get(pieceKey(set.prefix, n))![0] / 16;

describe("Marl's tent (note 142 N6b)", () => {
  it("names only pieces the sheets hold, each with its class", () => {
    const names = [plan.shell!, ...plan.builtins.map(([n]) => n)];
    expect(names.filter((n) => !size.has(pieceKey(set.prefix, n)))).toEqual([]);
    const classed = Object.values(pieces).flat();
    for (const [n] of plan.builtins) expect(classed).toContain(n);
  });

  it("draws its shell as one picture of the map's size", () => {
    expect(size.get("int-tent-tent-shell")).toEqual([
      map.width * 16,
      map.height * 16,
    ]);
  });

  it("stands a piece on every furniture tile of the plan and on no open one", () => {
    const solid = new Set<string>();
    for (const [n, x, foot] of plan.builtins) {
      if (!pieces.standing.includes(n)) continue;
      for (let c = x; c < x + wide(n); c++) solid.add(`${c},${foot}`);
    }
    // the lower row of the bed; its upper row lies under the same picture
    expect([...solid].sort()).toEqual(
      [
        ...["5,3", "6,3", "3,4", "8,4", "9,5"],
        ...["1,7", "2,7", "9,7", "10,7", "1,8"],
      ].sort(),
    );
    for (const at of solid) {
      const [x, y] = at.split(",").map(Number) as [number, number];
      expect(m.isBlocked(x, y), at).toBe(true);
    }
  });

  it("has one lantern that reaches the bed and the table, a candle at the way out and no window", () => {
    const lamps = lampBuiltins(plan, set, () => undefined);
    expect(lamps.map((l) => l.name)).toEqual(["tent-lantern", "flap-candle"]);
    const { light, radius } = lamps[0]!;
    for (const [x, y] of [
      [1, 7],
      [10, 7],
    ] as const)
      expect(Math.hypot(light.x - x, light.y - y)).toBeLessThan(radius);
    const door = lamps[1]!;
    expect(Math.hypot(door.light.x - 5, door.light.y - 11)).toBeLessThan(
      door.radius,
    );
    expect(windowBuiltins(plan)).toEqual([]);
  });

  it("keeps every marker in reach", () => {
    expect(unreachableMarkers("quarry-tent")).toEqual([]);
  });
});
