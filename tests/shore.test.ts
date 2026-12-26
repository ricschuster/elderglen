import { describe, expect, it } from "vitest";
import { pondShapes } from "../src/core/pondshape";
import { shoreLine, shoreOf } from "../src/core/shore";
import {
  isDeck,
  SAND_STAMPS,
  scatter,
  troddenCells,
} from "../src/core/grounddetail";

const W = 24;
const H = 16;
/** Sea from row 8 down, a river three cells wide running into it from the north. */
const sea = (x: number, y: number) => x >= 0 && x < W && y >= 8 && y < H;
const river = (x: number, y: number) => x >= 10 && x < 13 && y >= 0 && y < 8;

describe("the sea's shore (note 147 E4)", () => {
  const [shape] = pondShapes(W, H, 16, (x, y) => sea(x, y) || river(x, y));
  const shore = shoreOf(shape!, 16, { sea, river })!;
  const at = (x: number, y: number) => (y - shore.y0) * shore.w + x - shore.x0;

  it("counts pixels out from the outline, the first sea pixel as 1", () => {
    let y = 100;
    while (shore.dist[at(24, y)]! <= 0) y++;
    expect(shore.dist[at(24, y)]).toBe(1);
    expect(shore.dist[at(24, y - 1)]).toBe(0);
    expect(shore.dist[at(24, y - 6)]).toBe(-5);
    expect(shore.dist[at(24, y + 9)]).toBe(10);
  });

  it("runs on along the shore, a pixel a pixel on a straight stretch", () => {
    const y = 130;
    const step = Math.abs(shore.along[at(60, y)]! - shore.along[at(24, y)]!);
    expect(step).toBeGreaterThan(30);
    expect(step).toBeLessThan(42);
  });

  it("fades out where the river runs in", () => {
    expect(shore.sea[at(24, 140)]).toBe(255);
    expect(shore.sea[at(184, 129)]).toBeLessThan(20);
    expect(shore.sea[at(184, 150)]).toBeGreaterThan(20);
    expect(shore.sea[at(184, 200)]).toBe(255);
  });

  it("has no shore without sea", () => {
    expect(shoreOf(shape!, 16, { sea: () => false, river })).toBeUndefined();
  });

  it("walks a closed line once", () => {
    const inside = new Uint8Array(20 * 20);
    for (let y = 5; y < 15; y++) inside.fill(1, y * 20 + 5, y * 20 + 15);
    const line = shoreLine(inside, 20, 20);
    expect(line.length).toBe(36);
    expect(line.at(-1)!.at).toBe(35);
  });
});

describe("loose things on bare ground", () => {
  it("scatters the same stamps on every run, and only where they fit", () => {
    const run = () =>
      scatter(
        { x0: 0, y0: 0, w: 800, h: 400 },
        [40, 40],
        0.5,
        "t",
        SAND_STAMPS,
        () => ({ width: 10, height: 8 }),
        (x) => x >= 200,
      );
    expect(run()).toEqual(run());
    expect(run().length).toBeGreaterThan(20);
    expect(run().every((s) => s.x >= 200 && s.x + 10 <= 800)).toBe(true);
  });

  it("calls a path trodden where sand lies round it, not on a lawn", () => {
    const path = (x: number, y: number) => y >= 4 && y < 6 && x >= 0 && x < 20;
    const grass = (x: number, y: number) => x < 10 && !path(x, y);
    const sand = (x: number, y: number) => x >= 10 && !path(x, y);
    const t = troddenCells(20, 10, path, sand, grass);
    expect(t[4 * 20 + 3]).toBe(0);
    expect(t[4 * 20 + 15]).toBe(1);
    expect(t[2 * 20 + 15]).toBe(0);
  });

  it("knows a pier from a beach path", () => {
    const path = (x: number, y: number) => x >= 5 && x < 8 && y < 12;
    const water = (x: number, y: number) => y >= 6 && !path(x, y);
    expect(isDeck(6, 9, path, water)).toBe(true);
    expect(isDeck(6, 3, path, water)).toBe(false);
  });
});
