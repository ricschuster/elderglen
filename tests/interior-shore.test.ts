import { describe, expect, it } from "vitest";
import json from "../src/content/maps/beach-elf-house.json";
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
    "../art/interiors/interior-shore-*.json",
    { eager: true, import: "default" },
  ),
);
const size = new Map(
  sheets.flatMap((s) => s.names.map((n) => [n, s.cell] as const)),
);
const map = json as unknown as TiledMapJson;
const { plan, set } = roomsOf("beach-elf-house")!;
const m = maps.get("beach-elf-house");
const wide = (n: string) => size.get(pieceKey(set.prefix, n))![0] / 16;

describe("Thalwen's cottage (note 142 N5a)", () => {
  it("names only pieces the sheets hold, each with its class", () => {
    const names = [plan.shell!, ...plan.builtins.map(([n]) => n)];
    expect(names.filter((n) => !size.has(pieceKey(set.prefix, n)))).toEqual([]);
    const classed = Object.values(pieces).flat();
    for (const [n] of plan.builtins) expect(classed).toContain(n);
  });

  it("draws its shell as one picture of the map's size", () => {
    expect(size.get("int-shore-elf-shell")).toEqual([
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
    // the back rows of the shelf, table, bed and chests lie under the same pictures
    expect([...solid].sort()).toEqual(
      [
        ...["6,4", "7,4", "5,6", "6,6", "7,6", "8,6", "1,6"],
        ...["11,6", "12,6", "1,9", "2,9", "11,9", "12,9"],
      ].sort(),
    );
    for (const at of solid) {
      const [x, y] = at.split(",").map(Number) as [number, number];
      expect(m.isBlocked(x, y), at).toBe(true);
    }
  });

  it("lights the bed, the table, the counter and the way out, and has a night picture for its windows", () => {
    const lamps = lampBuiltins(plan, set, () => undefined);
    for (const [x, y] of [
      [2, 8],
      [11, 7],
      [6, 7],
      [6, 13],
    ] as const)
      expect(
        lamps.some(
          ({ light, radius }) => Math.hypot(light.x - x, light.y - y) < radius,
        ),
        `${x},${y}`,
      ).toBe(true);
    const windows = windowBuiltins(plan);
    expect(windows.map((w) => w.name)).toEqual(["window", "window"]);
    expect(size.has("int-shore-window-night")).toBe(true);
  });

  it("lets the sea's cool light in, more blue than red", () => {
    const [r, , b] = set.patchTint!.match(/[0-9a-f]{2}/g)!;
    expect(parseInt(r!, 16)).toBeLessThan(parseInt(b!, 16));
  });

  it("keeps every marker in reach", () => {
    expect(unreachableMarkers("beach-elf-house")).toEqual([]);
  });
});
