import { describe, expect, it } from "vitest";
import { chop } from "../src/core/actions";
import { farmMapOf } from "../src/core/farmtypes";
import { maps } from "../src/content/maps";
import { deserialize, serialize } from "../src/core/save";
import { startGame } from "../src/core/toolbar";
import { Trees, treeTiles } from "../src/core/trees";
import { tileKey } from "../src/core/tilekey";
import { sweep } from "./helpers/sweep";

// Note 119 step 10.7: a large stump stands on a 2 by 2 block from its marker's
// tile (the top left), as Stardew's.

const blockOf = (s: { x: number; y: number }) =>
  treeTiles({ ...s, large: true });

describe("a large stump's 2 by 2 block", () => {
  it("blocks all four tiles and no more", () => {
    const trees = new Trees([{ x: 4, y: 4, stage: 5, large: true }]);
    for (const p of blockOf({ x: 4, y: 4 }))
      expect(trees.blocks(p.x, p.y), `${p.x},${p.y}`).toBe(true);
    for (const [x, y] of [
      [3, 4],
      [6, 4],
      [4, 3],
      [4, 6],
      [6, 6],
    ] as const)
      expect(trees.blocks(x, y), `${x},${y}`).toBe(false);
    expect(trees.at(5, 5)).toBe(trees.at(4, 4));
    expect(trees.count).toBe(1);
  });

  it("refuses a seed on its other tiles; a small stump stays one tile", () => {
    const trees = new Trees([
      { x: 4, y: 4, stage: 5, large: true },
      { x: 10, y: 10, stage: 5 },
    ]);
    expect(trees.add(5, 4)).toBe(false);
    const felled = trees.at(10, 10)!;
    felled.stump = true;
    expect(trees.blocks(11, 10)).toBe(false);
    expect(trees.add(11, 11)).toBe(true);
  });

  for (const [dx, dy] of [
    [0, 0],
    [1, 0],
    [0, 1],
    [1, 1],
  ] as const)
    it(`is chopped from its tile +${dx},+${dy}, and clearing frees all four`, () => {
      const g = startGame();
      g.toolTiers.axe = 1;
      const s = farmMapOf(g).trees.find((t) => t.large)!;
      const before = g.trees.count;
      for (let i = 0; i < 8; i++) chop(g, s.x + dx, s.y + dy, () => 0.5);
      sweep(g);
      expect(g.inventory.count("hardwood")).toBe(2);
      expect(g.trees.count).toBe(before - 1);
      for (const p of blockOf(s)) {
        expect(g.trees.at(p.x, p.y)).toBeUndefined();
        expect(g.trees.blocks(p.x, p.y)).toBe(false);
      }
    });

  it("needs the copper axe from any tile", () => {
    const g = startGame();
    const s = farmMapOf(g).trees.find((t) => t.large)!;
    expect(chop(g, s.x + 1, s.y + 1)).toEqual({
      ok: false,
      reason: "needs a better axe",
    });
  });

  it("round trips a save, and an old save's stump blocks its block", () => {
    const g = startGame();
    const s = farmMapOf(g).trees.find((t) => t.large)!;
    const back = deserialize(serialize(g))!;
    for (const p of blockOf(s)) expect(back.trees.blocks(p.x, p.y)).toBe(true);
    // A save from before step 10.7 holds a large stump where the map no
    // longer has one, perhaps with a weed on a spare tile: it still loads.
    const raw = JSON.parse(serialize(g));
    raw.trees.push({
      x: 70,
      y: 2,
      stage: 5,
      stump: true,
      large: true,
      hits: 0,
      seed: false,
    });
    const old = deserialize(JSON.stringify(raw))!;
    expect(old.trees.blocks(71, 3)).toBe(true);
    expect(old.trees.at(71, 2)?.large).toBe(true);
  });
});

describe("the large stumps on the maps", () => {
  const counts = (id: string) => {
    const m = maps.get(id);
    return {
      large: m.trees.filter((t) => t.large).length,
      trees: m.trees.filter((t) => !t.large).length,
      rocks: m.rocks.length,
      weeds: m.litter.weeds.length,
      twigs: m.litter.twigs.length,
      logs: m.logs.length,
    };
  };

  it("keeps the farm's counts", () => {
    expect(counts("farm")).toEqual({
      large: 42,
      trees: 228,
      rocks: 350,
      weeds: 300,
      twigs: 450,
      logs: 24,
    });
    expect(counts("farm-woodland")).toMatchObject({ large: 6, trees: 46 });
  });

  for (const id of ["farm", "farm-woodland", "secret-woods"])
    it(`gives every large stump on ${id} a free 2 by 2 block`, () => {
      const m = maps.get(id);
      const others = new Set<string>();
      const mark = (x: number, y: number) => others.add(tileKey(x, y));
      for (const t of m.trees) if (!t.large) mark(t.x, t.y);
      for (const r of m.rocks) mark(r.x, r.y);
      for (const w of [...m.litter.weeds, ...m.litter.twigs]) mark(w.x, w.y);
      for (const l of m.logs) mark(l.x, l.y);
      for (const f of m.forageSpots) mark(f.x, f.y);
      for (const e of m.entries) mark(e.x, e.y);
      for (const s of m.services) mark(s.x, s.y);
      const stumpTiles = new Set<string>();
      for (const s of m.trees.filter((t) => t.large))
        for (const p of blockOf(s)) {
          const k = tileKey(p.x, p.y);
          const at = `${id} stump ${s.x},${s.y} tile ${p.x},${p.y}`;
          expect(m.isBlocked(p.x, p.y), at).toBe(false);
          expect(m.isWater(p.x, p.y), at).toBe(false);
          expect(m.isPath(p.x, p.y), at).toBe(false);
          expect(m.exitAt(p.x, p.y), at).toBeUndefined();
          expect(others.has(k), at).toBe(false);
          expect(stumpTiles.has(k), at).toBe(false);
          stumpTiles.add(k);
        }
      expect(m.problems()).toEqual([]);
    });
});
