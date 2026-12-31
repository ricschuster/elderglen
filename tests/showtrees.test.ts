import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import { chop } from "../src/core/actions";
import {
  areasEndDay,
  enterArea,
  GROVE_REGROW_STAGE,
  leaveArea,
} from "../src/core/areas";
import { tileKey } from "../src/core/tilekey";
import type { FarmMap } from "../src/core/map";
import { deserialize, newGame, serialize } from "../src/core/save";
import { mayTap, TAPPER } from "../src/core/tapper";
import { MATURE_STAGE, treeTiles } from "../src/core/trees";

/** Note 72: every tree of these maps can be chopped; Hearthwell keeps its show trees. */
const OPEN = ["forest", "mountain", "delta", "cove"] as const;

describe("show trees", () => {
  it.each(OPEN)("%s has none, and every tree takes the axe", (id) => {
    const g = newGame();
    enterArea(g, id);
    expect(g.trees.count).toBe(maps.get(id).trees.length);
    g.toolTiers.axe = 4;
    for (const t of [...g.trees.each()]) {
      expect(t.cosmetic).toBeUndefined();
      expect(mayTap({ ...t, stage: MATURE_STAGE })).toBe(true);
      g.day.energy.current = g.day.energy.max;
      expect(chop(g, t.x, t.y, () => 0).ok, `${t.x},${t.y}`).toBe(true);
    }
    leaveArea(g);
  });

  it("are not on Hearthwell, whose trees are scenery no axe reaches", () => {
    const town = maps.get("hearthwell");
    expect(town.trees).toHaveLength(0);
    expect(town.scenery.some((m) => m.art === "tree-oak")).toBe(true);
  });
});

describe("a save from when trees were for show", () => {
  it("can chop them, and keeps what the player changed", () => {
    const g = newGame();
    const w = g.areas.forest!;
    const [felled, stumped, tapped, kept] = [...w.trees.each()].filter(
      (t) => t.stage === MATURE_STAGE,
    );
    w.trees.remove(felled!.x, felled!.y);
    stumped!.stump = true;
    tapped!.tap = { since: 1 };
    w.ground.drop(felled!.x, felled!.y, TAPPER, 2);
    for (const t of w.trees.each()) if (t !== tapped) t.cosmetic = true;
    kept!.planted = true;
    const quarry = g.areas.quarry!.trees.save();
    for (const t of g.areas.quarry!.trees.each()) expect(t.cosmetic).toBe(true);

    const loaded = deserialize(serialize(g))!;
    const after = loaded.areas.forest!;
    expect(after.trees.save()).toEqual(
      w.trees.save().map((t) => {
        const plain = { ...t };
        delete plain.cosmetic;
        return plain;
      }),
    );
    expect(after.trees.at(felled!.x, felled!.y)).toBeUndefined();
    expect(after.ground.at(felled!.x, felled!.y)).toEqual(
      w.ground.at(felled!.x, felled!.y),
    );
    // The Quarry's map still marks its trees for show, so they stay so.
    expect(loaded.areas.quarry!.trees.save()).toEqual(quarry);
  });
});

describe("a felled tree's spot", () => {
  it("does not sprout under a chest", () => {
    const g = newGame();
    const w = g.areas.forest!;
    const [a, b] = [...w.trees.each()];
    w.trees.remove(a!.x, a!.y);
    w.trees.remove(b!.x, b!.y);
    g.chests.add("forest", a!.x, a!.y, "chest");
    areasEndDay(g, () => 0);
    expect(w.trees.at(a!.x, a!.y)).toBeUndefined();
    expect(w.trees.at(b!.x, b!.y)?.stage).toBe(GROVE_REGROW_STAGE);
  });
});

/** Tiles walked to from the entry, with these tiles and any log solid. */
function walk(
  map: FarmMap,
  from: { x: number; y: number },
  solid: Set<string>,
) {
  const seen = new Set<string>();
  if (map.isBlocked(from.x, from.y)) return seen;
  const queue = [from];
  seen.add(tileKey(from.x, from.y));
  for (const { x, y } of queue)
    for (const [nx, ny] of [
      [x + 1, y],
      [x - 1, y],
      [x, y + 1],
      [x, y - 1],
    ] as const) {
      const k = tileKey(nx, ny);
      if (seen.has(k) || solid.has(k)) continue;
      if (map.isBlocked(nx, ny) || map.logAt(nx, ny)) continue;
      seen.add(k);
      queue.push({ x: nx, y: ny });
    }
  return seen;
}

describe("the maps with every tree gone", () => {
  const readings = OPEN.flatMap((id) =>
    [[], ["mines-open", "quarry-open", "cove-open", "bridge-mended"]].map(
      (holds) => [id, holds] as const,
    ),
  );

  it.each(readings)("%s %j opens only the trees' own tiles", (id, holds) => {
    const map = maps.getWith(id, new Set(holds));
    const trees = new Set(
      map.trees.flatMap((t) => treeTiles(t).map((p) => tileKey(p.x, p.y))),
    );
    // One tile on the Mountain shut in by the tree at 31,54, which could always be chopped.
    const pocket = id === "mountain" ? tileKey(32, 54) : "";
    for (const entry of map.entries) {
      const before = walk(map, entry, trees);
      const opened = [...walk(map, entry, new Set())].filter(
        (k) => !before.has(k) && !trees.has(k) && k !== pocket,
      );
      expect(opened, entry.name).toEqual([]);
    }
  });

  it("leaves the Secret Woods shut behind the log", () => {
    const map = maps.get("forest");
    const open = walk(map, map.entry("from_farm")!, new Set());
    const exit = map.exits.find((e) => e.id === "to_secret_woods")!;
    for (let y = exit.y; y < exit.y + exit.h; y++)
      expect(open.has(tileKey(exit.x, y))).toBe(false);
  });
});
