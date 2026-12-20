import { describe, expect, it } from "vitest";
import { ANIMALS_HOME_MINUTE } from "../src/core/animals";
import { DAYS_PER_SEASON } from "../src/core/calendar";
import { maps } from "../src/content/maps";
import { newGame } from "../src/core/save";
import {
  YARD_BELOW,
  YARD_BOX,
  YARD_COWS,
  YARD_MAP,
  YARD_STALL,
  isYardCow,
  yardCowsOut,
} from "../src/core/yard-cows";

function at(minutes: number, weather = "sunny", day = 3) {
  const g = newGame();
  g.weather = weather as typeof g.weather;
  g.day.clock.day = day;
  g.day.clock.minutes = minutes;
  return g;
}
const ids = (minutes: number, weather?: string, day?: number) =>
  yardCowsOut(at(minutes, weather, day)).map((c) => c.id);

describe("the keeper's yard cows (note 140 A5)", () => {
  it("are two grown cows, white and brown, with ids no farm animal has", () => {
    expect(YARD_COWS.map((c) => c.id)).toEqual([-101, -102]);
    expect(new Set(YARD_COWS.map((c) => c.id)).size).toBe(2);
    expect(YARD_COWS.map((c) => c.coat)).toEqual([0, 1]);
    expect(YARD_COWS.every((c) => c.species === "cow" && c.age >= 28)).toBe(
      true,
    );
    expect(YARD_COWS.every((c) => isYardCow(c.id))).toBe(true);
    expect(isYardCow(-1)).toBe(false);
    expect(isYardCow(7)).toBe(false);
  });

  it("turn out at 6:10 and 6:30 and go in at 6 pm and 6:10 pm", () => {
    expect(ids(6 * 60)).toEqual([]);
    expect(ids(6 * 60 + 10)).toEqual([-101]);
    expect(ids(6 * 60 + 20)).toEqual([-101]);
    expect(ids(6 * 60 + 30)).toEqual([-101, -102]);
    expect(ids(12 * 60)).toEqual([-101, -102]);
    expect(ids(ANIMALS_HOME_MINUTE - 10)).toEqual([-101, -102]);
    expect(ids(ANIMALS_HOME_MINUTE)).toEqual([-102]);
    expect(ids(ANIMALS_HOME_MINUTE + 10)).toEqual([]);
    expect(ids(22 * 60)).toEqual([]);
  });

  it("stay in in rain, storm and snow, and in winter", () => {
    for (const w of ["rainy", "stormy", "snowy"])
      expect(ids(12 * 60, w)).toEqual([]);
    expect(ids(12 * 60, "sunny", 3 * DAYS_PER_SEASON + 3)).toEqual([]);
    expect(ids(12 * 60, "sunny", 2 * DAYS_PER_SEASON + 3)).toHaveLength(2);
  });

  it("never touch the player's animals", () => {
    const g = at(12 * 60);
    yardCowsOut(g);
    expect(g.animals.animals).toEqual([]);
  });
});

describe("the yard on the forest map", () => {
  const map = maps.get(YARD_MAP);
  const inBox = (x: number, y: number) =>
    x >= YARD_BOX.x0 &&
    x <= YARD_BOX.x1 &&
    y >= YARD_BOX.y0 &&
    y <= YARD_BOX.y1;
  const tiles: [number, number][] = [];
  for (let y = YARD_BOX.y0; y <= YARD_BOX.y1; y++)
    for (let x = YARD_BOX.x0; x <= YARD_BOX.x1; x++) tiles.push([x, y]);

  it("is open ground on every tile", () => {
    for (const [x, y] of tiles) {
      expect(map.isBlocked(x, y), `${x},${y}`).toBe(false);
      expect(map.exitAt(x, y), `${x},${y} exit`).toBeUndefined();
    }
    expect(inBox(YARD_BELOW.x, YARD_BELOW.y)).toBe(true);
  });

  it("is reachable from its top left corner, and shut on every side", () => {
    const seen = new Set<string>([`${YARD_BOX.x0},${YARD_BOX.y0}`]);
    const queue: [number, number][] = [[YARD_BOX.x0, YARD_BOX.y0]];
    const stall = (x: number, y: number) =>
      y === YARD_STALL.y &&
      x >= YARD_STALL.x &&
      x < YARD_STALL.x + YARD_STALL.w;
    const outside: string[] = [];
    for (let i = 0; i < queue.length; i++) {
      const [x, y] = queue[i]!;
      for (const [dx, dy] of [
        [1, 0],
        [-1, 0],
        [0, 1],
        [0, -1],
      ] as const) {
        const nx = x + dx;
        const ny = y + dy;
        const k = `${nx},${ny}`;
        if (seen.has(k) || map.isBlocked(nx, ny)) continue;
        // The stall opening is the one way in and out of the yard.
        if (!inBox(nx, ny) && !stall(nx, ny)) {
          outside.push(k);
          continue;
        }
        seen.add(k);
        if (!stall(nx, ny)) queue.push([nx, ny]);
      }
    }
    expect(outside).toEqual([]);
    for (const [x, y] of tiles)
      expect(seen.has(`${x},${y}`), `${x},${y}`).toBe(true);
  });
});
