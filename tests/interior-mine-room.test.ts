import { describe, expect, it } from "vitest";
import json from "../src/content/maps/mine-room.json";
import pieces from "../src/content/room-pieces.json";
import { maps } from "../src/content/maps";
import { layersAtTier, type TiledMapJson } from "../src/core/map";
import { composeShell } from "../src/core/interior-shell";
import {
  composeRooms,
  lampBuiltins,
  pieceKey,
  roomsOf,
  windowBuiltins,
} from "../src/core/interior-rooms";
import { unreachableMarkers } from "./helpers/interior";

const sheets = Object.values(
  import.meta.glob<{ cell: [number, number]; names: string[] }>(
    "../art/interiors/interior-dwarf-*.json",
    { eager: true, import: "default" },
  ),
);
const size = new Map(
  sheets.flatMap((s) => s.names.map((n) => [n, s.cell] as const)),
);
const map = json as unknown as TiledMapJson;
const { plan, set } = roomsOf("mine-room")!;
const layers = layersAtTier(map, 0, new Set()).filter(
  (l) => l.type === "tilelayer",
);
const base = composeShell(map, layers);
const rooms = composeRooms(base.grid, plan, set, base.doors);
const m = maps.get("mine-room");
const wide = (n: string) => size.get(pieceKey(set.prefix, n))![0] / 16;

describe("Maren's room (note 142 N3g)", () => {
  it("names only pieces the sheets hold, each with its class", () => {
    const used = new Set<string>(plan.builtins.map(([n]) => n));
    for (let y = 0; y < map.height; y++)
      for (let x = 0; x < map.width; x++) {
        const a = rooms.pick(x, y);
        if (a?.base) used.add(a.base);
        a?.overlays.forEach((o) => used.add(o));
        if (a?.face) used.add(`${a.face.strip}-${a.face.row}`);
      }
    expect([...used].filter((n) => !size.has(pieceKey(set.prefix, n)))).toEqual(
      [],
    );
    const classed = Object.values(pieces).flat();
    for (const [n] of plan.builtins) expect(classed).toContain(n);
  });

  it("stands a piece on every furniture tile of the plan and on no open one", () => {
    const solid = new Set<string>();
    for (const [n, x, foot] of plan.builtins) {
      if (!pieces.standing.includes(n)) continue;
      for (let c = x; c < x + wide(n); c++) solid.add(`${c},${foot}`);
    }
    // the lower row of the bed and the table; their upper row lies under the same picture
    expect([...solid].sort()).toEqual(
      [
        ...["4,3", "5,3", "6,3", "8,3", "9,3", "10,3"],
        ...["1,5", "2,5", "11,6", "12,6", "1,7", "2,9", "12,9"],
      ].sort(),
    );
    for (const at of solid) {
      const [x, y] = at.split(",").map(Number) as [number, number];
      expect(m.isBlocked(x, y), at).toBe(true);
    }
  });

  it("is bare rock with a light over the mat and no window", () => {
    expect(rooms.pick(5, 1)?.face?.strip).toMatch(/^face-rock/);
    expect(rooms.pilasters).toEqual([]);
    expect(windowBuiltins(plan)).toEqual([]);
    const lamps = lampBuiltins(plan, set, () => undefined);
    expect(lamps.map((l) => l.name).sort()).toEqual([
      ...["crag-lantern", "crag-lantern", "crag-lantern"],
      ...["dwarf-wall-lamp-0", "sword-rack"],
    ]);
    const mat = plan.builtins.find(([n]) => n === "mat-woven")!;
    const near = lamps.some(
      (l) =>
        Math.hypot(l.light.x - (mat[1] + 2), l.light.y - mat[2]) < l.radius,
    );
    expect(near).toBe(true);
    // the tally, the middle of the floor and the way out (note 142 N8)
    for (const [x, y] of [
      [3, 2],
      [6, 7],
      [6, 12],
    ] as const)
      expect(
        lamps.some(
          ({ light, radius }) =>
            Math.hypot(light.x - x, light.y - y) < radius - 0.5,
        ),
        `${x},${y}`,
      ).toBe(true);
  });

  it("keeps every marker in reach", () => {
    expect(unreachableMarkers("mine-room")).toEqual([]);
  });
});
