import { describe, expect, it } from "vitest";
import json from "../src/content/maps/greenhouse.json";
import pieces from "../src/content/room-pieces.json";
import { maps } from "../src/content/maps";
import type { TiledMapJson } from "../src/core/map";
import {
  lampBuiltins,
  pieceKey,
  roomsOf,
  rowsOver,
  windowBuiltins,
} from "../src/core/interior-rooms";
import { unreachableMarkers } from "./helpers/interior";

const sheets = Object.values(
  import.meta.glob<{ cell: [number, number]; names: string[] }>(
    "../art/interiors/interior-glass-*.json",
    { eager: true, import: "default" },
  ),
);
const size = new Map(
  sheets.flatMap((s) => s.names.map((n) => [n, s.cell] as const)),
);
const map = json as unknown as TiledMapJson;
const { plan, set } = roomsOf("greenhouse")!;
const m = maps.get("greenhouse");

describe("the greenhouse inside (note 142 N7a)", () => {
  it("names only pieces the sheets hold, each with its class", () => {
    const names = [plan.shell!, ...plan.builtins.map(([n]) => n)];
    expect(names.filter((n) => !size.has(pieceKey(set.prefix, n)))).toEqual([]);
    const classed = Object.values(pieces).flat();
    for (const [n] of plan.builtins) expect(classed).toContain(n);
  });

  it("draws its shell as one picture of the map, and the glass above the map's edge as another", () => {
    const w = map.width * 16;
    expect(size.get("int-glass-glass-shell")).toEqual([w, map.height * 16]);
    expect(size.get("int-glass-glass-shell-over")).toEqual([
      w,
      rowsOver("greenhouse") * 16,
    ]);
    expect(rowsOver("barn")).toBe(0);
  });

  it("keeps the sun on the floor and the side panes by night as pictures of their own (N7b)", () => {
    for (const part of ["day", "night"])
      expect(size.get(`int-glass-glass-shell-${part}`)).toEqual(
        size.get("int-glass-glass-shell"),
      );
  });

  it("stands its pieces on solid tiles only, so no digging or planting place is lost", () => {
    for (const [n, x, foot] of plan.builtins) {
      if (!pieces.standing.includes(n)) continue;
      const w = size.get(pieceKey(set.prefix, n))![0];
      const last = Math.ceil(x + w / 16) - 1;
      for (let c = Math.floor(x); c <= last; c++)
        expect(m.isBlocked(c, foot), `${n} ${c},${foot}`).toBe(true);
    }
  });

  it("has two lamps, one over the bed and one by the way out, and the glass by night", () => {
    const lamps = lampBuiltins(plan, set, () => undefined);
    expect(lamps.map((l) => l.name)).toEqual(["house-lamp", "door-lamp"]);
    const lit = (x: number, y: number) =>
      lamps.some(
        ({ light, radius }) => Math.hypot(light.x - x, light.y - y) < radius,
      );
    expect(lit(9, 6)).toBe(true);
    expect(lit(9, 16)).toBe(true);
    expect(windowBuiltins(plan).map((w) => w.name)).toEqual(["window-wall"]);
    expect(size.has("int-glass-window-wall-night")).toBe(true);
  });

  it("keeps every marker in reach", () => {
    expect(unreachableMarkers("greenhouse")).toEqual([]);
  });
});
