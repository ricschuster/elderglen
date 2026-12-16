import { describe, expect, it } from "vitest";
import floor from "./fixtures/kingdom-floor.json";
import rims from "./fixtures/kingdom-outpost-rims.json";
import stewardRims from "./fixtures/kingdom-steward-rims.json";
import outpost from "../src/content/maps/outpost.json";
import outpostRooms from "../src/content/maps/outpost-rooms.json";
import { layersAtTier, type TiledMapJson } from "../src/core/map";
import { composeShell, NO_RIM } from "../src/core/interior-shell";
import { roomsOf, windowBuiltins } from "../src/core/interior-rooms";
import { narrowAisles, unreachableMarkers } from "./helpers/interior";
import roomData from "../src/content/interior-rooms.json";
import {
  composeRooms,
  lampBuiltins,
  pieceKey,
  type RoomSetDef,
  type RoomsPlan,
} from "../src/core/interior-rooms";
import type { ShellGrid } from "../src/core/interior-shell";
import s16 from "../art/interiors/interior-kingdom-16x16.json";
import s1624 from "../art/interiors/interior-kingdom-16x24.json";
import s1632 from "../art/interiors/interior-kingdom-16x32.json";
import s2424 from "../art/interiors/interior-kingdom-24x24.json";
import s2432 from "../art/interiors/interior-kingdom-24x32.json";
import s3216 from "../art/interiors/interior-kingdom-32x16.json";
import s3232 from "../art/interiors/interior-kingdom-32x32.json";
import s3240 from "../art/interiors/interior-kingdom-32x40.json";
import s3248 from "../art/interiors/interior-kingdom-32x48.json";
import s4832 from "../art/interiors/interior-kingdom-48x32.json";
import s4848 from "../art/interiors/interior-kingdom-48x48.json";
import s6424 from "../art/interiors/interior-kingdom-64x24.json";
import s6428 from "../art/interiors/interior-kingdom-64x28.json";
import s6448 from "../art/interiors/interior-kingdom-64x48.json";
import s9632 from "../art/interiors/interior-kingdom-96x32.json";
import f1632 from "../art/placed/furniture-16x32.json";

const brimmerSheets = import.meta.glob<{ names: string[] }>(
  "../art/interiors/interior-brimmer-*.json",
  { eager: true, import: "default" },
);

const set = (roomData.sets as unknown as Record<string, RoomSetDef>).kingdom!;
const names = new Set(
  [
    s16,
    s1624,
    s1632,
    s2424,
    s2432,
    s3216,
    s3232,
    s3240,
    s3248,
    s4832,
    s4848,
    s6424,
    s6428,
    s6448,
    s9632,
  ].flatMap((s) => s.names),
);
for (const sh of Object.values(brimmerSheets))
  for (const n of sh.names) names.add(n);
const has = (n: string) => names.has(pieceKey(set.prefix, n));
const CODE = "abadov";
const decode = (rle: string) =>
  [...rle.matchAll(/(\D)(\d+)/g)].map(([, c, n]) => c!.repeat(+n!)).join("");

describe("kingdom rooms picker (note 136 V6k1)", () => {
  it("holds every piece the set names", () => {
    const look = set.looks.k!;
    for (const n of [
      "plain-0",
      "plain-1",
      "plain-2",
      "window",
      "pier",
      "pier-s",
    ])
      for (let r = 0; r < 3; r++)
        expect(has(`${look.face}-${n}-${r}`), n).toBe(true);
    for (const n of ["arch-l", "arch-m", "arch-r"])
      for (let r = 0; r < 3; r++) expect(has(`face-${n}-${r}`), n).toBe(true);
    for (const b of set.blocks)
      for (let i = 0; i < 9; i++) expect(has(`flag-${b}-${i}`), b).toBe(true);
    for (const n of Object.keys(set.named)) expect(has(n), n).toBe(true);
    for (const n of [
      "doorway",
      "passage",
      "rim",
      "void",
      "door-rooms",
      "window-night",
    ])
      expect(has(n), n).toBe(true);
    for (const n of Object.keys(set.lamps ?? {})) {
      expect(has(n), n).toBe(true);
      // another set's lamp lights with the furniture sheet's lit picture (`farm-draw.ts`)
      const bare = n.replace(/^int-[a-z]+-/, "");
      expect(has(`${n}-lit`) || f1632.names.includes(`${bare}-lit`), n).toBe(
        true,
      );
    }
    expect(look.floorMix).toBe("distinct");
    expect(look.floorBond).toBe(1);
  });

  it("picks the flag ninth the Outpost key frame does, running bond and all", () => {
    const { width: w, height: h, rows } = floor;
    const grid: ShellGrid = {
      width: w,
      height: h,
      cells: Array(w * h).fill("F"),
    };
    const plan: RoomsPlan = {
      set: "kingdom",
      rooms: [{ name: "all", rect: [0, 0, w - 1, h - 1], look: "k" }],
      passages: [],
      steps: [],
      strips: {},
      builtins: [],
    };
    const rooms = composeRooms(grid, plan, set, new Set(), false);
    const bad: string[] = [];
    const seen = new Set<string>();
    rows.forEach((row, y) =>
      row.split(" ").forEach((t, x) => {
        const want = `flag-${t[0]}-${t.slice(1)}`;
        seen.add(t[0]!);
        if (rooms.pick(x, y)!.base !== want) bad.push(`${x},${y}`);
      }),
    );
    expect(bad).toEqual([]);
    expect(seen.size).toBe(4);
  });

  it("lights its wall lamp at the dwarf wall lamp radius", () => {
    const plan = { builtins: [["lamp", 3, 2]] } as unknown as RoomsPlan;
    const lamps = lampBuiltins(plan, set, (id) =>
      id === "dwarf-wall-lamp" ? 2 : undefined,
    );
    expect(lamps.map((l) => [l.name, l.radius])).toEqual([["lamp", 2]]);
  });

  describe("the Outpost plan (V6k2)", () => {
    const json = outpost as unknown as TiledMapJson;
    const { plan } = roomsOf("outpost")!;
    const layers = layersAtTier(json, 0, new Set()).filter(
      (l) => l.type === "tilelayer",
    );
    const base = composeShell(json, layers);
    const rooms = composeRooms(base.grid, plan, set, base.doors);
    const { width: w, height: h } = json;

    it("draws every wall top and rim as the key frame does, cell by cell", () => {
      const cells = rims.cells as Record<string, string>;
      expect(rims.width).toBe(w);
      const bad: string[] = [];
      for (let y = 0; y < h; y++)
        for (let x = 0; x < w; x++) {
          if (base.grid.cells[y * w + x] === ".") continue;
          const want = cells[`${x},${y}`]
            ? decode(cells[`${x},${y}`]!)
            : ".".repeat(256);
          const got = Array.from(rooms.classes(x, y), (v) =>
            v !== NO_RIM ? CODE[v] : ".",
          ).join("");
          if (got !== want) bad.push(`${x},${y}`);
        }
      expect(bad).toEqual([]);
      expect(Object.keys(cells).length).toBeGreaterThan(150);
    });

    it("cuts the faces as the key frame: arches each side of the door, windows on the side walls", () => {
      const strip = (x: number, y: number) => rooms.pick(x, y)?.face?.strip;
      for (const [x, k] of [
        [4, "l"],
        [5, "m"],
        [6, "r"],
        [11, "l"],
        [12, "m"],
        [13, "r"],
      ] as const)
        for (let y = 1; y <= 3; y++)
          expect(strip(x, y), `${x},${y}`).toBe(`face-arch-${k}`);
      for (const x of [2, 15])
        for (let y = 10; y <= 12; y++)
          expect(strip(x, y), `${x},${y}`).toBe("face-window");
    });

    it("hangs the four wall lamps where the key frame does, lit, 14 px under the plate", () => {
      const lit = lampBuiltins(plan, set, () => 2);
      expect(lit.length).toBe(rims.lamps.length);
      const got = lit
        .map((l) => [l.x, l.foot - 2])
        .sort((a, b) => a[1]! - b[1]! || a[0]! - b[0]!);
      const want = rims.lamps
        .map(([x, top]) => [x!, top!])
        .sort((a, b) => a[1]! - b[1]! || a[0]! - b[0]!);
      expect(got).toEqual(want);
      for (const l of lit) {
        const top = l.foot - 2;
        // the lamp picture is 24 high: its top sits 14 px under the face's top row
        expect((l.foot + 1) * 16 - 24 - l.lift).toBe(top * 16 + 14);
        expect(l.flip).toBe(l.x >= 9);
      }
    });

    it("names only pieces the sheets hold", () => {
      for (const [n] of plan.builtins) expect(has(n), n).toBe(true);
      for (const wnd of windowBuiltins(plan))
        expect(has(`${wnd.name}-night`), wnd.name).toBe(true);
    });

    it("keeps every door, marker and aisle reachable", () => {
      expect(unreachableMarkers("outpost")).toEqual([]);
      expect(narrowAisles("outpost")).toEqual([]);
    });
  });

  describe("the steward's rooms plan (V6l)", () => {
    const json = outpostRooms as unknown as TiledMapJson;
    const { plan, set: planSet } = roomsOf("outpost-rooms")!;
    const layers = layersAtTier(json, 0, new Set()).filter(
      (l) => l.type === "tilelayer",
    );
    const base = composeShell(json, layers);
    const rooms = composeRooms(base.grid, plan, planSet, base.doors);
    const { width: w, height: h } = json;
    const fx = stewardRims as unknown as {
      cells: Record<string, string>;
      faces: Record<string, string>;
      floors: Record<string, string>;
      lamps: [string, number, number, number][];
    };

    it("is in the kingdom set, the door the only doorway", () => {
      expect(planSet).toBe(set);
      expect([...base.doors]).toEqual([19 * w + 5]);
    });

    it("draws every wall top and rim as the key frame does, cell by cell", () => {
      const bad: string[] = [];
      for (let y = 0; y < h; y++)
        for (let x = 0; x < w; x++) {
          if (base.grid.cells[y * w + x] === ".") continue;
          const want = fx.cells[`${x},${y}`]
            ? decode(fx.cells[`${x},${y}`]!)
            : ".".repeat(256);
          const got = Array.from(rooms.classes(x, y), (v) =>
            v !== NO_RIM ? CODE[v] : ".",
          ).join("");
          if (got !== want) bad.push(`${x},${y}`);
        }
      expect(bad).toEqual([]);
      expect(Object.keys(fx.cells).length).toBeGreaterThan(120);
    });

    it("wears stone, Brimmer timber and plaster faces where the key frame does", () => {
      const bad: string[] = [];
      for (const [k, want] of Object.entries(fx.faces)) {
        const [x, y] = k.split(",").map(Number) as [number, number];
        const got = rooms.pick(x, y)?.face?.strip.replace(/^int-brimmer-/, "");
        if (got !== want) bad.push(`${k}: ${got} not ${want}`);
      }
      expect(bad).toEqual([]);
    });

    it("lays flags, staggered planks and the rush mat as the key frame does", () => {
      const bad: string[] = [];
      for (const [k, want] of Object.entries(fx.floors)) {
        const [x, y] = k.split(",").map(Number) as [number, number];
        const a = rooms.pick(x, y)!;
        const got = a.cover
          ? `${a.cover.key.replace(set.prefix, "")}@${a.cover.sx},${a.cover.sy}`
          : a.base.replace(/^int-brimmer-/, "");
        if (got !== want) bad.push(`${k}: ${got} not ${want}`);
      }
      expect(bad).toEqual([]);
      expect(Object.keys(fx.floors).length).toBeGreaterThan(150);
    });

    it("lights the Brimmer wall lamps and the hat peg lamp where the key frame hangs them", () => {
      const lit = lampBuiltins(plan, planSet, () => 2).map((l) => [
        l.name.replace(/^int-brimmer-/, ""),
        l.x,
        l.foot,
        l.lift,
      ]);
      expect(lit).toEqual(fx.lamps);
    });

    it("names only pieces the sheets hold", () => {
      for (const [n] of plan.builtins) expect(has(n), n).toBe(true);
      for (const wnd of windowBuiltins(plan))
        expect(has(`${wnd.name}-night`), wnd.name).toBe(true);
      for (const look of ["t", "p"] as const) {
        const l = set.looks[look]!;
        for (const kind of Object.values(plan.strips[look]!))
          for (let r = 0; r < 3; r++)
            expect(has(`${l.face}-${kind}-${r}`), kind).toBe(true);
      }
      expect(has(set.looks.p!.floor)).toBe(true);
    });

    it("keeps every door, marker and aisle reachable", () => {
      expect(unreachableMarkers("outpost-rooms")).toEqual([]);
      expect(narrowAisles("outpost-rooms")).toEqual([]);
    });
  });
});
