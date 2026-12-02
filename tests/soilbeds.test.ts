import { describe, expect, it } from "vitest";
import {
  placeGround,
  placeGroundAt,
  spotsNear,
  SPOT_REACH,
  type PlacedPiece,
} from "../src/core/dualgrid";
import {
  changedCells,
  SOIL,
  SoilBeds,
  soilCells,
  type BedPlot,
} from "../src/core/soilbeds";
import tilledSheet from "../art/ground/ground-tilled-spring.json";

const PREFIX = "ground-tilled-spring-";
const CELLS = new Set(tilledSheet.names.map((n) => n.slice(PREFIX.length)));

/** A small seeded random (mulberry32), so the cases are the same on every run. */
function seeded(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const key = (p: PlacedPiece) => `${p.x},${p.y}`;

/** The pieces of each spot, joined, so two placements can be compared spot by spot. */
function bySpot(placed: readonly PlacedPiece[]): Map<string, string> {
  const out = new Map<string, string>();
  for (const p of placed)
    out.set(key(p), out.has(key(p)) ? `${out.get(key(p))}+${p.name}` : p.name);
  return out;
}

describe("soil beds (note 116, note 119 step 6 part B)", () => {
  it("places the same pieces on chosen spots as over the whole map", () => {
    const rand = seeded(7);
    const w = 12;
    const h = 9;
    const cells = Array.from({ length: w * h }, () => rand() < 0.5);
    const has = (x: number, y: number) => cells[y * w + x]!;
    const all = placeGround(w, h, has, "tilled", CELLS);
    const spots = [];
    for (let y = 0; y <= h; y++)
      for (let x = 0; x <= w; x++) spots.push({ x, y });
    expect(placeGroundAt(w, h, has, "tilled", CELLS, spots)).toEqual(all);
  });

  it("lists the spots around a changed cell, kept on the map", () => {
    const r = SPOT_REACH;
    const near = spotsNear([{ x: 5, y: 5 }], 20, 20);
    expect(near).toHaveLength((2 * r + 2) ** 2);
    expect(near[0]).toEqual({ x: 5 - r, y: 5 - r });
    expect(near.at(-1)).toEqual({ x: 6 + r, y: 6 + r });
    const corner = spotsNear([{ x: 0, y: 0 }], 4, 3);
    expect(
      corner.every((s) => s.x >= 0 && s.y >= 0 && s.x <= 4 && s.y <= 3),
    ).toBe(true);
    // Two changed cells side by side share their spots, each listed once.
    const pair = spotsNear(
      [
        { x: 5, y: 5 },
        { x: 6, y: 5 },
      ],
      20,
      20,
    );
    expect(new Set(pair.map((s) => `${s.x},${s.y}`)).size).toBe(pair.length);
  });

  it("changes no piece outside the spots near a changed cell", () => {
    // Beds of rows, blocks, stairs and holes, edited cell by cell at random; the whole
    // map is placed before and after and compared spot by spot.
    const rand = seeded(11905);
    const w = 14;
    const h = 11;
    for (let round = 0; round < 60; round++) {
      const cells = Array.from({ length: w * h }, () => rand() < 0.45);
      const has = (x: number, y: number) => cells[y * w + x]!;
      const before = bySpot(placeGround(w, h, has, "tilled", CELLS));
      const edits = 1 + Math.floor(rand() * 3);
      const changed = [];
      for (let e = 0; e < edits; e++) {
        // Borders too: cells off the map copy the nearest one.
        const x = Math.floor(rand() * w);
        const y = Math.floor(rand() * h);
        cells[y * w + x] = !cells[y * w + x];
        changed.push({ x, y });
      }
      const after = bySpot(placeGround(w, h, has, "tilled", CELLS));
      const near = new Set(
        spotsNear(changed, w, h).map((s) => `${s.x},${s.y}`),
      );
      for (const k of new Set([...before.keys(), ...after.keys()]))
        if (before.get(k) !== after.get(k)) expect(near.has(k), k).toBe(true);
    }
  });

  it("reads plots as dry or wet cells and finds the cells that changed", () => {
    const plots: BedPlot[] = [
      { x: 1, y: 0, wet: false },
      { x: 2, y: 1, wet: true },
      { x: 9, y: 9, wet: true }, // off the map
    ];
    const a = soilCells(3, 2, plots);
    expect([...a]).toEqual([0, SOIL.dry, 0, 0, 0, SOIL.wet]);
    const b = soilCells(3, 2, [{ x: 1, y: 0, wet: true }]);
    expect(changedCells(a, b, 3)).toEqual([
      { x: 1, y: 0 },
      { x: 2, y: 1 },
    ]);
  });

  it("redraws everything once, then only the spots around a hoe, a watering or a clear", () => {
    const beds = new SoilBeds(20, 15);
    const bed: BedPlot[] = [];
    for (let y = 4; y < 7; y++)
      for (let x = 4; x < 8; x++) bed.push({ x, y, wet: false });
    const first = beds.update(bed);
    expect(first.length).toBeGreaterThan(0);
    expect(beds.tilled(4, 4)).toBe(true);
    expect(beds.update(bed)).toEqual([]); // nothing changed
    // Water one tile: only the spots near it.
    const watered = bed.map((p) =>
      p.x === 5 && p.y === 5 ? { ...p, wet: true } : p,
    );
    expect(beds.update(watered)).toEqual(spotsNear([{ x: 5, y: 5 }], 20, 15));
    expect(beds.wet(5, 5)).toBe(true);
    // The night: the soil dries and one plot reverts.
    const night = bed.filter((p) => !(p.x === 7 && p.y === 6));
    expect(beds.update(night)).toEqual(
      spotsNear(
        [
          { x: 5, y: 5 },
          { x: 7, y: 6 },
        ],
        20,
        15,
      ),
    );
    expect(beds.tilled(7, 6)).toBe(false);
  });
});
