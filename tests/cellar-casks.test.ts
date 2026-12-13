import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import { stockCellar, pickUpCask } from "../src/core/cask";
import { finishBuild } from "../src/core/debug";
import { CELLAR_MAP } from "../src/core/house";
import { deserialize, newGame, serialize } from "../src/core/save";

const cellarCasks = (g: ReturnType<typeof newGame>) => [
  ...g.casks.each(CELLAR_MAP),
];

describe("the cellar comes with casks", () => {
  it("stands 33 empty casks in 3 rows of 11 when the upgrade finishes", () => {
    const g = newGame();
    g.houseTier = 2;
    g.houseBuild = { tier: 3, daysLeft: 1 };
    expect(g.casks.count).toBe(0);
    finishBuild(g);
    const casks = cellarCasks(g);
    expect(casks).toHaveLength(33);
    expect(casks.every((c) => c.job === undefined)).toBe(true);
    const rows = new Map<number, number>();
    for (const c of casks) rows.set(c.y, (rows.get(c.y) ?? 0) + 1);
    expect([...rows.values()]).toEqual([11, 11, 11]);
  });

  it("stands them on open floor, reachable from the stairs entry", () => {
    const g = newGame();
    g.houseTier = 3;
    stockCellar(g);
    const m = maps.get(CELLAR_MAP);
    const walkable = m.reachable(m.entry("from_above")!);
    for (const c of g.casks.each(CELLAR_MAP)) {
      expect(m.isBlocked(c.x, c.y)).toBe(false);
      expect(m.exits.some((e) => e.x === c.x && Math.abs(c.y - e.y) <= 2)).toBe(
        false,
      );
      const open = [
        [1, 0],
        [-1, 0],
        [0, 1],
        [0, -1],
      ].some(
        ([dx = 0, dy = 0]) =>
          walkable.has(`${c.x + dx},${c.y + dy}`) &&
          !g.casks.at(c.x + dx, c.y + dy),
      );
      expect(open, `${c.x},${c.y}`).toBe(true);
    }
  });

  it("does not restock after the player takes some away", () => {
    const g = newGame();
    g.houseTier = 3;
    stockCellar(g);
    expect(pickUpCask(g, 4, 7).ok).toBe(true);
    stockCellar(g);
    expect(g.casks.at(4, 7)).toBe(false);
    const back = deserialize(serialize(g))!;
    expect(back.casks.at(4, 7)).toBe(false);
    expect(cellarCasks(back)).toHaveLength(32);
  });

  it("gives an old save at the cellar tier its casks once on load", () => {
    const g = newGame();
    g.houseTier = 3;
    const old = JSON.parse(serialize(g));
    delete old.cellarStocked;
    old.casks = [];
    const back = deserialize(JSON.stringify(old))!;
    expect(cellarCasks(back)).toHaveLength(33);
    expect(back.cellarStocked).toBe(true);
  });

  it("gives a save below the cellar tier none", () => {
    const g = newGame();
    g.houseTier = 2;
    stockCellar(g);
    expect(g.casks.count).toBe(0);
    const back = deserialize(serialize(g))!;
    expect(back.casks.count).toBe(0);
    expect(back.cellarStocked).toBe(false);
  });
});
