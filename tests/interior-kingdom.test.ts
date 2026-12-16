import { describe, expect, it } from "vitest";
import floor from "./fixtures/kingdom-floor.json";
import roomData from "../src/content/interior-rooms.json";
import {
  composeRooms,
  lampBuiltins,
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
const has = (n: string) => names.has(set.prefix + n);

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
      expect(has(`${n}-lit`), n).toBe(true);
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
});
