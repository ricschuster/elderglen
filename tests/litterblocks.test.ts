import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import { tileBlocked, type BlockWorld } from "../src/core/blocking";
import { returnDebris, Twigs } from "../src/core/debris";
import { FARM_TYPES } from "../src/core/farmtypes";
import { move } from "../src/core/movement";
import { newGame } from "../src/core/save";
import { litterKeepsWays } from "../src/core/treeways";
import { Trees } from "../src/core/trees";

const world = (farmType: string) => {
  const state = newGame(farmType);
  const mapId = FARM_TYPES.find((f) => f.id === farmType)!.map;
  const map = maps.get(mapId);
  const w: BlockWorld = {
    state,
    map,
    mapId,
    rocks: state.rocks,
    festivalShut: () => false,
  };
  return { state, map, mapId, w };
};

describe("litter on the farm (note 146 G20)", () => {
  it("blocks on wood and stones, not on weeds", () => {
    const { state, map, w } = world(FARM_TYPES[0]!.id);
    const [t] = map
      .tillableTiles()
      .filter((s) => !tileBlocked(w, s.x, s.y) && !state.weeds.at(s.x, s.y));
    state.twigs.add(t!.x, t!.y);
    expect(tileBlocked(w, t!.x, t!.y)).toBe(true);
    state.twigs.remove(t!.x, t!.y);
    state.weeds.add(t!.x, t!.y);
    expect(tileBlocked(w, t!.x, t!.y)).toBe(false);
  });

  for (const f of FARM_TYPES)
    it(`leaves a way to everything on a new ${f.id} farm`, () => {
      const { map, w } = world(f.id);
      const goals = [...map.exits, ...map.services, ...map.entries];
      // Flood from the first door or exit and expect to stand on or beside each goal.
      const seen = new Set<string>();
      const queue = [map.entries[0] ?? map.exits[0]!].map((s) => [s.x, s.y]);
      while (queue.length > 0) {
        const [x, y] = queue.pop()!;
        for (const [dx, dy] of [
          [1, 0],
          [-1, 0],
          [0, 1],
          [0, -1],
        ]) {
          const [nx, ny] = [x! + dx!, y! + dy!];
          if (nx < 0 || ny < 0 || nx >= map.width || ny >= map.height) continue;
          if (seen.has(`${nx},${ny}`) || tileBlocked(w, nx, ny)) continue;
          seen.add(`${nx},${ny}`);
          queue.push([nx, ny]);
        }
      }
      const reached = (e: { x: number; y: number; w?: number; h?: number }) => {
        for (let y = e.y - 1; y <= e.y + (e.h ?? 1); y++)
          for (let x = e.x - 1; x <= e.x + (e.w ?? 1); x++)
            if (seen.has(`${x},${y}`)) return true;
        return false;
      };
      expect(goals.filter((g) => !reached(g))).toEqual([]);
    });

  it("drops no piece that would close a way", () => {
    const twigs = new Twigs();
    returnDebris(
      "spring",
      1,
      { count: 0, add: () => true },
      twigs,
      new Trees(),
      () => 0.5,
      () => true,
      () => [
        { x: 1, y: 1 },
        { x: 2, y: 2 },
      ],
      undefined,
      (x) => x !== 1,
    );
    expect([...twigs.each()].every((t) => t.x !== 1)).toBe(true);
  });

  it("never lands on a door, an exit or a thing used by hand", () => {
    const { state, map, mapId } = world(FARM_TYPES[0]!.id);
    for (const s of [...map.exits, ...map.services, ...map.entries])
      expect(litterKeepsWays(state, state, map, mapId, s.x, s.y)).toBe(false);
  });
});

describe("stepping off litter (note 146 G20)", () => {
  const body = { hw: 5, h: 6 };
  const blocked = (x: number, y: number) => x === 1 && y === 1;

  it("lets a farmer standing on a blocked tile walk off it", () => {
    const at = { x: 24, y: 28 };
    expect(move(at, { x: 30, y: 0 }, body, 16, blocked).x).toBe(54);
  });

  it("does not let them back on", () => {
    const out = move({ x: 24, y: 28 }, { x: 30, y: 0 }, body, 16, blocked);
    const back = move(out, { x: -30, y: 0 }, body, 16, blocked);
    expect(back.x).toBeGreaterThanOrEqual(37);
  });
});
