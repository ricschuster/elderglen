import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import type { FarmMap } from "../src/core/map";
import { deserialize, newGame, serialize } from "../src/core/save";
import { tileKey } from "../src/core/tilekey";

/** The maps whose inner woods can be felled (note 165). */
const MAPS = ["forest", "mountain", "delta"];

const SIDES = [
  [1, 0],
  [-1, 0],
  [0, 1],
  [0, -1],
] as const;

/** Every condition the map's exits and entries ask for. */
const allHolds = (id: string): Set<string> =>
  new Set(
    [...maps.get(id).entries, ...maps.get(id).exits].flatMap((e) =>
      e.requires === undefined ? [] : [e.requires],
    ),
  );

/**
 * The tiles walked to from every entry with every tree felled (show trees stay). `before` takes the
 * map as it was: the opened cells wall again.
 */
function reach(map: FarmMap, holds: Set<string>, before: boolean) {
  const show = new Set(
    map.trees.filter((t) => t.cosmetic).map((t) => tileKey(t.x, t.y)),
  );
  const seen = new Set<string>();
  const queue: [number, number][] = [];
  const visit = (x: number, y: number) => {
    const k = tileKey(x, y);
    if (seen.has(k) || map.isBlocked(x, y) || show.has(k)) return;
    if (before && map.openWoods.has(k)) return;
    seen.add(k);
    queue.push([x, y]);
  };
  for (const e of map.entries)
    if (e.requires === undefined || holds.has(e.requires)) visit(e.x, e.y);
  for (let i = 0; i < queue.length; i++)
    for (const [dx, dy] of SIDES) visit(queue[i]![0] + dx, queue[i]![1] + dy);
  return seen;
}

describe.each(MAPS)("the felled woods of %s open nothing early", (id) => {
  for (const holds of [new Set<string>(), allHolds(id)]) {
    const map = maps.getWith(id, holds);
    const was = reach(map, holds, true);
    const now = reach(map, holds, false);
    const gained = [...now].filter((k) => !was.has(k));
    const name = holds.size === 0 ? "at the start" : "with every way mended";

    it(`reaches no new exit, service, gate or forage spot ${name}`, () => {
      const at = (x: number, y: number, w = 1, h = 1) => {
        const out: string[] = [];
        for (let dy = -1; dy <= h; dy++)
          for (let dx = -1; dx <= w; dx++) out.push(tileKey(x + dx, y + dy));
        return out;
      };
      const newly = (keys: string[]) =>
        keys.some((k) => now.has(k)) && !keys.some((k) => was.has(k));
      expect(map.exits.filter((e) => newly(at(e.x, e.y, e.w, e.h)))).toEqual(
        [],
      );
      expect(map.gates.filter((g) => newly(at(g.x, g.y, g.w, g.h)))).toEqual(
        [],
      );
      expect(map.services.filter((s) => newly(at(s.x, s.y)))).toEqual([]);
      expect(map.entries.filter((e) => newly(at(e.x, e.y)))).toEqual([]);
    });

    // A ledge top or a far bank is ground that was never woods: every new tile is an opened cell.
    it(`gains only opened woods ${name}`, () => {
      expect(gained.filter((k) => !map.openWoods.has(k))).toEqual([]);
    });
  }

  it("keeps a wall of woods along the edge and trees inside it", () => {
    const map = maps.get(id);
    expect(map.openWoods.size).toBeGreaterThan(0);
    for (const k of map.openWoods) {
      const [x, y] = k.split(",").map(Number) as [number, number];
      expect(
        Math.min(x, y, map.width - 1 - x, map.height - 1 - y),
      ).toBeGreaterThanOrEqual(4);
      expect(map.isThickWoods(x, y)).toBe(false);
      expect(map.isBlocked(x, y)).toBe(false);
    }
  });
});

describe("an old save gets the trees of the woods once", () => {
  const map = maps.get("forest");
  const fresh = map.trees.filter((t) => map.openWoods.has(tileKey(t.x, t.y)));
  /** A save as made before note 165: no tree in the woods and no mark of them. */
  const oldSave = (chestAt: { x: number; y: number }): string => {
    const g = newGame();
    const w = g.areas.forest!;
    for (const t of fresh) w.trees.remove(t.x, t.y);
    g.chests.add("forest", chestAt.x, chestAt.y, "chest");
    const raw = JSON.parse(serialize(g));
    delete raw.areas.forest.woods;
    return JSON.stringify(raw);
  };

  it("adds them, save for one under a chest, and a felled one stays down", () => {
    const [chest, felled] = [fresh[0]!, fresh[1]!];
    const back = deserialize(oldSave(chest))!;
    const trees = back.areas.forest!.trees;
    expect(fresh.length).toBeGreaterThan(300);
    expect(trees.at(chest.x, chest.y)).toBeUndefined();
    expect(fresh.filter((t) => trees.at(t.x, t.y))).toHaveLength(
      fresh.length - 1,
    );
    expect(trees.at(felled.x, felled.y)!.kind).toBe(felled.kind);
    trees.remove(felled.x, felled.y);
    const again = deserialize(serialize(back))!;
    expect(again.areas.forest!.trees.at(felled.x, felled.y)).toBeUndefined();
  });
});
