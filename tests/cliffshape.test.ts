import fs from "node:fs";
import { describe, expect, it } from "vitest";
import {
  CLIFF_SPILL,
  wildCliffs,
  type CliffDraw,
  type CliffPlan,
} from "../src/core/cliffshape";
import { wildCliffMass, wildCliffPieces } from "../src/core/wildcliff";
import { BLOCK, PixelBlocks } from "../src/core/pixelblocks";

type Cut = Extract<CliffDraw, { kind: "cut" }>;
type Rock = "brown" | "grey";

const TS = 16;
const rand = (x: number, y: number, salt: number) =>
  ((x * 7919 + y * 104729 + salt * 1299709) % 1009) / 1009;
const pad = (n: number, row: string) => new Array<string>(n).fill(row);
/** A scene in text: `#` rock, `.` open. */
const at = (rows: string[]) => (x: number, y: number) => rows[y]?.[x] === "#";
const plan = (
  rows: string[],
  rock: (x: number, y: number) => Rock = () => "brown",
  stream?: (x: number, y: number) => boolean,
) =>
  wildCliffs(
    rows[0]!.length,
    rows.length,
    at(rows),
    rock,
    rand,
    undefined,
    stream,
  );
const cuts = (p: CliffPlan) =>
  p.draws.filter((d): d is Cut => d.kind === "cut");
const faces = (p: CliffPlan) =>
  cuts(p).filter((d) => d.face && !d.piece.startsWith("ledge"));
const pieces = (p: CliffPlan) => new Set(faces(p).map((d) => d.piece));

/** The first and last row of rock of every pixel column, from the faces of one plan. */
function outline(p: CliffPlan): Map<number, { top: number; foot: number }> {
  const out = new Map<number, { top: number; foot: number }>();
  for (const d of faces(p))
    for (let x = d.dx; x < d.dx + d.w; x++) {
      const o = out.get(x) ?? { top: Infinity, foot: -Infinity };
      out.set(x, {
        top: Math.min(o.top, d.dy),
        foot: Math.max(o.foot, d.dy + d.h),
      });
    }
  return out;
}

const STEP = [
  ".".repeat(24),
  ...pad(8, "#".repeat(24)),
  "............############",
  ".".repeat(24),
];

describe("wild cliff curves (note 147 E5)", () => {
  it("bends over a step instead of turning a corner", () => {
    const p = plan(STEP);
    expect([...pieces(p)].some((n) => /in-|end-/.test(n))).toBe(false);
    const line = outline(p);
    for (let x = 1; x < 24 * TS; x++) {
      const [a, b] = [line.get(x - 1)!, line.get(x)!];
      expect(Math.abs(a.foot - b.foot)).toBeLessThanOrEqual(3);
      expect(Math.abs(a.top - b.top)).toBeLessThanOrEqual(3);
    }
    expect(line.get(4)!.foot).toBeLessThanOrEqual(9 * TS);
    expect(line.get(23 * TS)!.foot).toBeGreaterThan(9 * TS);
  });

  it("keeps a corner where the step is larger than three rows", () => {
    const p = plan([
      ".".repeat(12),
      ...pad(6, "#".repeat(12)),
      ...pad(6, "......######"),
      ".".repeat(12),
    ]);
    const names = [...pieces(p)].map((n) => n.replace(/^\w+-/, ""));
    expect(names).toContain("in-r");
    expect(names).toContain("end-l");
  });

  it("keeps a corner beside a stream", () => {
    const p = plan(STEP, undefined, (x) => x === 12);
    expect([...pieces(p)].some((n) => /in-r/.test(n))).toBe(true);
  });

  it("takes the height from the thinnest column, and shows no ledge on a low face", () => {
    const height = (rows: number) => {
      const p = plan(["......", ...pad(rows, "######"), "......"]);
      const line = outline(p).get(48)!;
      return line.foot - line.top;
    };
    expect(height(3)).toBeLessThanOrEqual(36);
    expect(height(4)).toBeGreaterThan(36);
    expect(height(4)).toBeLessThanOrEqual(52);
    expect(height(6)).toBeGreaterThan(60);
    const wide = (rows: number) =>
      cuts(
        plan([".".repeat(60), ...pad(rows, "#".repeat(60)), ".".repeat(60)]),
      ).filter((d) => d.piece.startsWith("ledge")).length;
    expect(wide(3)).toBe(0);
    expect(wide(7)).toBeGreaterThan(0);
  });

  it("brings a tall wall's rim down to a low bench beside it", () => {
    const line = outline(
      plan([
        ...pad(7, "############............"),
        ...pad(3, "########################"),
        "............############",
        ".".repeat(24),
      ]),
    );
    for (let x = 1; x < 24 * TS; x++)
      expect(
        Math.abs(line.get(x)!.top - line.get(x - 1)!.top),
      ).toBeLessThanOrEqual(3);
    expect(line.get(8)!.top).toBeLessThan(line.get(20 * TS)!.top - 8);
  });

  it("rounds the outer ends inside their cells", () => {
    const p = plan([
      ".".repeat(14),
      ...pad(7, "..##########.."),
      ".".repeat(14),
    ]);
    const line = outline(p);
    expect(Math.min(...line.keys())).toBe(2 * TS);
    expect(Math.max(...line.keys())).toBe(12 * TS - 1);
    expect(line.get(2 * TS)!.foot).toBeLessThan(8 * TS - 8);
    expect(line.get(7 * TS)!.foot).toBeGreaterThan(8 * TS - 8);
    expect(cuts(p).some((d) => d.piece === "back-l")).toBe(true);
    expect(cuts(p).some((d) => d.piece === "back-r")).toBe(true);
  });

  it("runs on past the map's edge: no side, no foot, no back there", () => {
    expect(plan(["####", "####"]).draws.every((d) => d.kind === "top")).toBe(
      true,
    );
    const top = plan(["#####", "#####", "....."]);
    expect(
      cuts(top).every((d) => !/end|in-|back|west|east/.test(d.piece)),
    ).toBe(true);
  });

  it("ends at the map's edge where the view goes past it", () => {
    const rows = [".....", ...pad(5, "#####"), "....."];
    const none = () => false;
    const p = wildCliffs(5, 7, at(rows), () => "brown", rand, none, none, true);
    expect([...pieces(p)].filter((n) => n.includes("end-")).length).toBe(2);
  });

  it("hides the row behind a thin mass, and nothing behind a deep one", () => {
    const thin = plan([".......", ".......", ".#####.", "......."]);
    expect(thin.over).toMatchObject([{ x: 1, w: 5, top: 2 }]);
    expect(thin.over[0]!.px).toBeLessThanOrEqual(20);
    expect(
      plan([".........", ...pad(8, ".#######."), "........."]).over,
    ).toEqual([]);
  });

  it("turns brown to grey once, with bare tops only on the grey", () => {
    const p = plan([...pad(6, "#".repeat(12)), ".".repeat(12)], (x) =>
      x >= 6 ? "grey" : "brown",
    );
    const blend = faces(p).filter((d) => d.piece.endsWith("blend"));
    expect(new Set(blend.map((d) => d.x))).toEqual(new Set([5, 6]));
    expect(blend.every((d) => d.rock === "grey" && !d.flip)).toBe(true);
    const tops = p.draws.filter((d) => d.kind === "top");
    expect(tops.length).toBeGreaterThan(0);
    expect(tops.every((d) => d.x >= 6)).toBe(true);
  });

  it("is the same on every run", () => {
    expect(plan(STEP)).toEqual(plan(STEP));
  });
});

describe("wild cliffs on the real maps (note 147 E5)", () => {
  for (const id of ["forest", "mountain", "quarry"])
    it(`${id}: the rock stays on its cells but for a few pixels`, () => {
      const map = JSON.parse(
        fs.readFileSync(`src/content/maps/${id}.json`, "utf8"),
      );
      const [w, h] = [map.width as number, map.height as number];
      const tiles = map.layers.find(
        (l: { name: string }) => l.name === "objects",
      ).data as number[];
      const mass = wildCliffMass(w, h, (x, y) => tiles[y * w + x] === 7);
      const has = (x: number, y: number) => mass.has(`${x},${y}`);
      const rock = id === "quarry" ? "grey" : "brown";
      const p = wildCliffs(w, h, has, () => rock, rand);
      const known = new Set(wildCliffPieces(rock));
      const north = new Set(
        p.over.flatMap((o) =>
          Array.from({ length: o.w }, (_, i) => `${o.x + i},${o.top - 1}`),
        ),
      );
      for (const d of cuts(p)) {
        expect(known.has(d.piece)).toBe(true);
        expect(Math.min(d.w, d.h)).toBeGreaterThan(0);
        for (const v of [d.sx, d.sy, d.w, d.h, d.dx, d.dy])
          expect(Number.isInteger(v)).toBe(true);
        if (!d.face) continue;
        // Below: no rock deeper than the spill in an open cell.
        const foot = d.dy + d.h - 1;
        const cell = Math.floor((d.dx + (d.w >> 1)) / TS);
        const row = Math.floor(foot / TS);
        if (row < h && !has(cell, row) && has(cell, row - 1))
          expect(foot - row * TS + 1).toBeLessThanOrEqual(CLIFF_SPILL.foot);
        // Above: what stands over the open row is a picture that hides a figure there.
        const top = Math.floor(d.dy / TS);
        if (top >= 0 && !has(d.x, top) && has(d.x, top + 1))
          expect(north.has(`${d.x},${top}`)).toBe(true);
      }
    });
});

describe("pixel blocks (note 147 E5)", () => {
  const from = {
    data: new Uint32Array([0xff000001, 0, 0xff000003, 0xff000004]),
    width: 2,
  };
  const get = (b: PixelBlocks, x: number, y: number) =>
    b.blocks.get(Math.floor(y / BLOCK) * b.columns + Math.floor(x / BLOCK))?.[
      (y % BLOCK) * BLOCK + (x % BLOCK)
    ] ?? 0;

  it("copies over block borders, leaves clear pixels alone, mirrors and clips", () => {
    const b = new PixelBlocks(600, 600);
    b.blit(from, 0, 0, 2, 2, BLOCK - 1, BLOCK - 1);
    expect(b.blocks.size).toBe(4);
    expect(get(b, BLOCK - 1, BLOCK - 1)).toBe(0xff000001);
    expect(get(b, BLOCK, BLOCK - 1)).toBe(0);
    expect(get(b, BLOCK, BLOCK)).toBe(0xff000004);
    b.blit(from, 0, 1, 2, 1, 10, 10, true);
    expect([get(b, 10, 10), get(b, 11, 10)]).toEqual([0xff000004, 0xff000003]);
    b.blit(from, 0, 0, 2, 2, -1, -1);
    expect(get(b, 0, 0)).toBe(0xff000004);
    b.blit(from, 0, 0, 2, 2, 599, 599);
    expect(get(b, 599, 599)).toBe(0xff000001);
  });

  it("shades rock and leaves a clear tone on open ground", () => {
    const b = new PixelBlocks(64, 64);
    b.blit({ data: new Uint32Array([0xffc8c8c8]), width: 1 }, 0, 0, 1, 1, 0, 0);
    b.shade([0, 0, 0, 0.5], 0, 0, 2, 1);
    expect(get(b, 0, 0)).toBe(0xff646464);
    expect(get(b, 1, 0)).toBe(0x80000000);
  });
});
