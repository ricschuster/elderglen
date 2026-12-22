import { describe, expect, it } from "vitest";
import mine from "../src/content/maps/mine.json";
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
const json = mine as unknown as TiledMapJson;
const { plan, set } = roomsOf("mine")!;
const layers = layersAtTier(json, 0, new Set()).filter(
  (l) => l.type === "tilelayer",
);
const base = composeShell(json, layers);
const rooms = composeRooms(base.grid, plan, set, base.doors);
const { width: w, height: h } = json;
const m = maps.get("mine");
/** What stands for each service: the piece, and the solid tile it stands on. */
const FIXTURES: Record<string, [string, number]> = {
  lift: ["mine-lift", 2],
  trainer: ["trainer-bench", 4],
  "ore-bin": ["ore-cart", 7],
  stairs: ["mine-stairs", 9],
  dummy: ["practice-dummy", 10],
};

describe("the mine's entrance hall (note 142 N3d)", () => {
  it("names only pieces the sheets hold, each with its class", () => {
    const used = new Set<string>(plan.builtins.map(([n]) => n));
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const a = rooms.pick(x, y);
        if (!a) continue;
        if (a.base) used.add(a.base);
        a.overlays.forEach((o) => used.add(o));
        if (a.face) used.add(`${a.face.strip}-${a.face.row}`);
      }
    expect([...used].filter((n) => !size.has(pieceKey(set.prefix, n)))).toEqual(
      [],
    );
    const classed = [
      ...pieces.floor,
      ...pieces.wall,
      ...pieces.top,
      ...pieces.standing,
    ];
    for (const [n] of plan.builtins) expect(classed).toContain(n);
  });

  it("is the portal's masonry up to the prop, then bare rock, with no pilasters", () => {
    const strip = (x: number) => rooms.pick(x, 1)?.face?.strip;
    for (let x = 1; x <= 7; x++)
      expect(strip(x), `${x}`).toMatch(/^face-(plain|carved)/);
    expect([8, 9, 10].map(strip)).toEqual([
      "face-join-l",
      "face-rock-2",
      "face-rock-3",
    ]);
    expect(rooms.pilasters).toEqual([]);
    expect(plan.builtins).toContainEqual(["prop-set", 8, 2]);
  });

  it("stands one piece on the solid tile of each thing the player uses", () => {
    for (const [kind, [name, x]] of Object.entries(FIXTURES)) {
      expect(m.serviceAt(x, 3)?.kind, kind).toBe(kind);
      expect(m.isBlocked(x, 3), kind).toBe(true);
      const at = plan.builtins.filter(([n]) => n === name);
      expect(at, name).toHaveLength(1);
      const [, px, foot] = at[0]!;
      const wide = size.get(pieceKey(set.prefix, name))![0] / 16;
      expect(foot, name).toBe(3);
      expect(px <= x && x + 1 <= px + wide, name).toBe(true);
    }
    // the list hangs over the open tile it is read from
    expect(m.serviceAt(6, 3)?.kind).toBe("wall-list");
    expect(m.isBlocked(6, 3)).toBe(false);
    const board = plan.builtins.find(([n]) => n === "slayer-board")!;
    expect(Math.round(board[1])).toBe(6);
    expect(board[2]).toBe(2);
  });

  it("runs the rails from the way out to the cart, flat on open floor", () => {
    const [, x, foot] = plan.builtins.find(([n]) => n === "rail-run")!;
    expect([x, foot]).toEqual([6, 8]);
    expect(size.get("int-dwarf-rail-run")).toEqual([32, 80]);
    for (let y = 4; y <= 7; y++)
      for (const c of [6, 7])
        expect(m.isBlocked(c, y), `${c},${y}`).toBe(false);
    expect(rooms.pick(6, 8)!.base).toBe("doorway");
    expect(rooms.pick(11, 5)!.base).toMatch(/^rough-/);
    for (const y of [2, 3, 4]) expect(rooms.pick(11, y)?.face).toBeUndefined();
  });

  it("hangs two lamps on the wall and a lantern by the stairs, and has no window", () => {
    const lamps = lampBuiltins(plan, set, () => undefined);
    expect(lamps.map((l) => l.name)).toEqual([
      "mine-lift",
      "dwarf-wall-lamp-0",
      "dwarf-wall-lamp-0",
      "beam-lantern",
    ]);
    // the lift's own lamp hangs in the middle of its cage, not over the picture's left tile
    expect(lamps[0]).toMatchObject({ radius: 5, light: { x: 2, y: 2 } });
    for (const [n, x, foot] of plan.builtins)
      if (n === "dwarf-wall-lamp-0")
        for (const c of [Math.floor(x), Math.ceil(x)])
          expect(rooms.pick(c, foot)?.face, `${c}`).toBeDefined();
    expect(windowBuiltins(plan)).toEqual([]);
  });

  it("keeps every marker in reach", () => {
    expect(unreachableMarkers("mine")).toEqual([]);
  });
});
