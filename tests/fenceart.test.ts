import { describe, expect, it } from "vitest";
import forestJson from "../src/content/maps/forest.json";
import {
  FENCE_BOXES,
  YARD_DRESSING,
  fencePieces,
  inFenceBox,
} from "../src/core/fenceart";

const WALL = 7;

describe("the wooden fence on the forest (note 138 O6 P3)", () => {
  const objects = forestJson.layers.find((l) => l.name === "objects")!;
  const at = (x: number, y: number) =>
    (objects.data as number[])[y * forestJson.width + x];

  it("covers the yard and paddock wall tiles and no building wall", () => {
    for (const [x, y] of [
      [94, 23],
      [94, 29],
      [108, 29],
      [108, 16],
      [102, 22],
      [85, 26],
    ] as const) {
      expect(at(x, y)).toBe(WALL);
      expect(inFenceBox("forest", x, y)).toBe(true);
    }
    expect(inFenceBox("forest", 90, 20)).toBe(false);
    expect(inFenceBox("forest", 100, 20)).toBe(false);
    expect(inFenceBox("farm", 94, 23)).toBe(false);
    expect(FENCE_BOXES.forest!.length).toBeGreaterThan(0);
  });

  it("puts a post on every cell and a rail between neighbours", () => {
    const cells = [
      { x: 1, y: 1 },
      { x: 2, y: 1 },
      { x: 2, y: 2 },
    ];
    const has = (x: number, y: number) =>
      cells.some((c) => c.x === x && c.y === y);
    const pieces = fencePieces(has, cells, () => 0.1);
    expect(pieces.filter((p) => p.art === "rail")).toEqual([
      { art: "rail", cx: 2, row: 1 },
    ]);
    expect(pieces.filter((p) => p.art.startsWith("post"))).toHaveLength(3);
  });

  it("dresses the yard inside its bounds, off the fence", () => {
    for (const d of YARD_DRESSING.forest!) {
      expect(d.x).toBeGreaterThanOrEqual(95);
      expect(d.x).toBeLessThan(108);
      expect(d.y).toBeGreaterThanOrEqual(23);
      expect(d.y).toBeLessThan(29);
      if (d.kind === "hay") expect(at(d.x, d.y)).not.toBe(WALL);
    }
  });
});
