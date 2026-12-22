import fs from "node:fs";
import { describe, expect, it } from "vitest";
import roomData from "../src/content/interior-rooms.json";
import pieceData from "../src/content/room-pieces.json";
import { pieceKey, roomsOf } from "../src/core/interior-rooms";
import {
  lyingSortY,
  overlap,
  OVER,
  paintedOver,
  pieceClass,
  placePieces,
} from "../src/core/room-pieces";
import { bedPlace, VILLAGERS } from "../src/core/villagers";

const sizes = new Map<string, { width: number; height: number }>();
for (const f of fs.readdirSync("art/interiors")) {
  if (!f.endsWith(".json")) continue;
  const sheet = JSON.parse(fs.readFileSync(`art/interiors/${f}`, "utf8")) as {
    cell?: [number, number];
    names?: (string | null)[];
  };
  for (const n of sheet.names ?? [])
    if (n && sheet.cell)
      sizes.set(n, { width: sheet.cell[0], height: sheet.cell[1] });
}
const MAPS = Object.keys(roomData.maps);
const placedOn = (map: string) => {
  const { plan, set } = roomsOf(map)!;
  return placePieces(plan, (n) => sizes.get(pieceKey(set.prefix, n)));
};
const plan = (...builtins: [string, number, number, number?, number?][]) => ({
  builtins,
});
const box = () => ({ width: 32, height: 32 });

describe("built-ins among the people (note 142 F1)", () => {
  it("gives every built-in of the room plans a class, and no name two", () => {
    const missing = new Set<string>();
    for (const m of MAPS)
      for (const [name] of roomsOf(m)!.plan.builtins)
        try {
          pieceClass(name);
        } catch {
          missing.add(name);
        }
    expect([...missing]).toEqual([]);
    const all = [
      ...pieceData.floor,
      ...pieceData.wall,
      ...pieceData.top,
      ...pieceData.standing,
    ];
    expect(new Set(all).size).toBe(all.length);
  });

  it("throws on a name in no list", () => {
    expect(() => pieceClass("no-such-piece")).toThrow(/no-such-piece/);
    expect(pieceClass("int-brimmer-burrow-rug-0")).toBe("floor");
  });

  it("sorts a standing piece between the person behind it and the one in front", () => {
    const [p] = placePieces(plan(["fish-counter", 2, 5]), box);
    // feet at the bottom of row 4, and at the top of row 6
    expect(p!.sortY!).toBeGreaterThan(5 * 16);
    expect(p!.sortY!).toBeLessThan(6 * 16);
  });

  it("keeps rugs and wall pieces in the ground, half tiles, lifts and mirrors in place", () => {
    const [rug, lamp, shelf] = placePieces(
      plan(
        ["rug-hall", 1, 4],
        ["lamp", 8.5, 2, 10, 1],
        ["stone-chair-0", 3.5, 6, 8],
      ),
      box,
    );
    expect(rug!.sortY).toBeUndefined();
    expect(lamp).toMatchObject({ x: 136, y: 6, flip: true, kind: "wall" });
    expect(lamp!.sortY).toBeUndefined();
    expect(shelf).toMatchObject({ x: 56, y: 72, tile: { x: 3, y: 6 } });
  });

  it("sorts a table lamp just in front of its table, however high it is lifted", () => {
    const [table, lamp, front] = placePieces(
      plan(
        ["round-table-0", 8, 8],
        ["brimmer-table-lamp-0", 8, 8, 24],
        ["round-table-0", 8, 9],
      ),
      box,
    );
    const step = lamp!.sortY! - table!.sortY!;
    expect(step).toBeGreaterThan(OVER.patch);
    expect(step).toBeLessThan(1);
    expect(front!.sortY!).toBeGreaterThan(lamp!.sortY!);
  });

  it("rests every table lamp of the plans on a standing piece", () => {
    for (const m of MAPS) {
      const pieces = placedOn(m);
      for (const lamp of pieces.filter((p) => p.kind === "top")) {
        const own = lamp.y + lamp.h;
        expect(lamp.sortY, m).toBeGreaterThan(own);
      }
    }
  });

  it("draws a lamp hung over two bookcases again on each, and nothing under a later piece", () => {
    const pieces = placePieces(
      plan(["shelf-half", 1, 5], ["shelf-door", 3, 5], ["lamp", 2, 4, 10]),
      box,
    );
    expect(paintedOver(pieces).map((o) => o.on.name)).toEqual([
      "shelf-half",
      "shelf-door",
    ]);
    const under = placePieces(plan(["lamp", 2, 4], ["shelf-half", 2, 5]), box);
    expect(paintedOver(under)).toEqual([]);
  });

  it("sorts a sleeper over the bed they lie on, never under it", () => {
    const hidden: string[] = [];
    for (const v of VILLAGERS) {
      const bed = bedPlace(v);
      if (!bed?.map || !MAPS.includes(bed.map)) continue;
      const feet = (bed.y + 1) * 16 - 1;
      const body = { x: bed.x * 16 - 8, y: feet - 16, w: 32, h: 16 };
      const pieces = placedOn(bed.map);
      const row = lyingSortY(pieces, bed.x, bed.y);
      expect(row).toBeGreaterThanOrEqual(feet);
      for (const p of pieces)
        if (p.sortY !== undefined && p.sortY > row && overlap(p, body))
          hidden.push(`${v.id} under ${p.name}`);
    }
    expect(hidden).toEqual([]);
  });
});
