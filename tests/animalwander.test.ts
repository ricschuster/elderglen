import { describe, expect, it } from "vitest";
import {
  animalSpeed,
  chooseRest,
  facingFrame,
  facingOf,
  pickTile,
  spreadTiles,
  walkFrameMs,
  walkReach,
  wayOff,
} from "../src/core/animal-wander";

const seq = (...v: number[]) => {
  let i = 0;
  return () => v[i++ % v.length]!;
};

describe("animal wandering choices", () => {
  it("walks young slower and far-from-home faster", () => {
    expect(animalSpeed(true, false)).toBeLessThan(animalSpeed(false, false));
    expect(animalSpeed(false, true)).toBeGreaterThan(animalSpeed(false, false));
    expect(walkReach(true).max).toBeLessThan(walkReach(false).max);
  });
  it("keeps the walk frames at the pace of the ground", () => {
    expect(walkFrameMs(16, 22)).toBeGreaterThan(100);
    expect(walkFrameMs(32, 22)).toBeGreaterThan(walkFrameMs(16, 22));
    expect(walkFrameMs(16, 33)).toBeLessThan(walkFrameMs(16, 22));
  });
  it("rests or grazes for a few seconds", () => {
    expect(chooseRest(seq(0.1, 0.5))).toMatchObject({ kind: "graze" });
    const stand = chooseRest(seq(0.9, 0.5));
    expect(stand.kind).toBe("stand");
    expect(stand.ms).toBeGreaterThanOrEqual(2000);
    expect(stand.ms).toBeLessThanOrEqual(6000);
  });
  it("picks a tile in range that is open, or none", () => {
    const from = { x: 10, y: 10 };
    const t = pickTile(from, seq(0.9, 0.9), () => true, 3, 8)!;
    expect(
      Math.max(Math.abs(t.x - 10), Math.abs(t.y - 10)),
    ).toBeGreaterThanOrEqual(3);
    expect(pickTile(from, seq(0.9, 0.2), () => false, 3, 8)).toBeUndefined();
    // Always too close: never accepted.
    expect(pickTile(from, seq(0.5), () => true, 3, 8)).toBeUndefined();
  });
  it("spreads a herd over reachable ground, one to a tile", () => {
    const open = (x: number, y: number) => x >= 0 && y >= 0 && x < 12 && y < 12;
    const r = Math.random;
    const out = spreadTiles({ x: 5, y: 5 }, 6, r, open);
    expect(out).toHaveLength(6);
    expect(new Set(out.map((t) => `${t.x},${t.y}`)).size).toBe(6);
    for (const t of out) expect(open(t.x, t.y)).toBe(true);
    // Walled in: they stand on the start.
    const walled = spreadTiles({ x: 5, y: 5 }, 2, r, () => false);
    expect(walled).toEqual([
      { x: 5, y: 5 },
      { x: 5, y: 5 },
    ]);
  });
  it("faces by the longer step and mirrors left", () => {
    expect(facingOf(1, 0)).toBe("right");
    expect(facingOf(0, -1)).toBe("up");
    expect(facingFrame("left")).toEqual({ row: "right", flip: true });
    expect(facingFrame("down")).toEqual({ row: "down", flip: false });
  });
  it("finds the shortest way off a sown field, never over solid ground", () => {
    const inField = (x: number, y: number) =>
      x >= 0 && x < 7 && y >= 0 && y < 7;
    const path = wayOff(
      { x: 1, y: 3 },
      () => true,
      (x, y) => !inField(x, y),
    )!;
    expect(path.at(-1)).toEqual({ x: -1, y: 3 });
    expect(path).toHaveLength(2);
    const walled = wayOff({ x: 1, y: 3 }, inField, (x, y) => !inField(x, y));
    expect(walled).toBeUndefined();
  });
});
