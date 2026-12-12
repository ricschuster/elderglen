import { readFileSync } from "node:fs";
import { newGame } from "../src/core/save";
import { isLight } from "../src/core/lights";
import { isFarmDecor } from "../src/core/farmdecor";
import { placeableById } from "../src/core/placeables";
import { describe, expect, it } from "vitest";
import {
  checkMachineLoops,
  loadMachineLoops,
  loopFrame,
  loopLength,
  loopPhase,
  loopSpeed,
  machineWorking,
  particleAt,
  particlePool,
  workKey,
  lightWorkKey,
  tileHash,
  type MachineLoop,
} from "../src/core/machineloop";

const loops = loadMachineLoops(
  JSON.parse(readFileSync("src/content/machine-loops.json", "utf8")),
);
const loopOf = (id: string): MachineLoop => {
  const l = loops[id];
  if (!l) throw new Error(`no loop for ${id}`);
  return l;
};
const keg = loopOf("keg");
const sheet = JSON.parse(
  readFileSync("art/placed/placed-machines-working.json", "utf8"),
) as { cell: number[]; names: string[] };

/** Hash, keg phase and speed per tile, computed once by the Python tile_hash and tile_phase. */
const PYTHON: [number, number, number, number, number][] = [
  [3, 5, 863977332, 932, 0.9494117647058824],
  [10, 7, 3315531575, 1175, 1.1],
  [4, 5, 4097050110, 510, 0.903921568627451],
];

describe("tile hash, phase and speed", () => {
  it("match the Python review script on three tiles", () => {
    for (const [tx, ty, hash, phase, speed] of PYTHON) {
      expect(tileHash(tx, ty)).toBe(hash);
      expect(loopPhase(keg, tx, ty)).toBe(phase);
      expect(loopSpeed(tx, ty)).toBeCloseTo(speed, 12);
    }
  });

  it("keeps the speed in 0.9 to 1.1", () => {
    for (let tx = -20; tx < 60; tx++) {
      for (let ty = -5; ty < 40; ty++) {
        const s = loopSpeed(tx, ty);
        expect(s).toBeGreaterThanOrEqual(0.9);
        expect(s).toBeLessThanOrEqual(1.1);
      }
    }
  });

  it("puts neighbouring tiles out of step", () => {
    const k = keg;
    expect(loopPhase(k, 4, 5)).not.toBe(loopPhase(k, 5, 5));
    expect(loopPhase(k, 4, 5)).not.toBe(loopPhase(k, 4, 6));
    expect(loopPhase(k, 3, 5)).toBeLessThan(loopLength(k));
  });
});

describe("loopFrame", () => {
  const loop: MachineLoop = {
    frames: 3,
    order: [0, 2, 1, 0],
    durs: [100, 200, 300, 400],
    cellWidth: 20,
    particles: null,
  };

  it("advances through the order with the durations", () => {
    // Tile (0, 0) hashes to 0: phase 0, speed 0.9.
    const at = (ms: number) => loopFrame(loop, ms / 0.9, 0, 0);
    expect(at(0)).toBe(0);
    expect(at(99)).toBe(0);
    expect(at(101)).toBe(2);
    expect(at(299)).toBe(2);
    expect(at(301)).toBe(1);
    expect(at(599)).toBe(1);
    expect(at(601)).toBe(0);
    expect(at(1001)).toBe(0); // wraps
  });

  it("starts at the tile's phase", () => {
    const k = keg;
    let t = loopPhase(k, 3, 5);
    let i = 0;
    while (t >= (k.durs[i] ?? 0)) t -= k.durs[i++] ?? 0;
    expect(loopFrame(k, 0, 3, 5)).toBe(k.order[i]);
  });
});

describe("machine-loops.json", () => {
  it("is a good file for the approved machines", () => {
    expect(checkMachineLoops(loops)).toEqual([]);
    expect(Object.keys(loops).sort()).toEqual([
      "bee-house",
      "cask",
      "charcoal-kiln",
      "cheese-press",
      "crystalarium",
      "dehydrator",
      "dye-vat",
      "furnace",
      "geode-crusher",
      "keg",
      "loom",
      "mayonnaise-machine",
      "oil-maker",
      "preserves-jar",
      "recycler",
      "seed-maker",
      "worm-bin",
    ]);
    expect(checkMachineLoops([])).not.toEqual([]);
    expect(
      checkMachineLoops({
        a: { frames: 1, order: [1], durs: [100], cellWidth: 20 },
      }),
    ).not.toEqual([]);
  });

  it("lines up orders and durations, and every frame has a sheet name", () => {
    expect(sheet.cell).toEqual([20, 32]);
    for (const [id, l] of Object.entries(loops)) {
      expect(l.order).toHaveLength(l.durs.length);
      expect(l.cellWidth).toBe(sheet.cell[0]);
      for (const i of l.order) expect(i).toBeLessThan(l.frames);
      for (let i = 0; i < l.frames; i++) {
        expect(sheet.names).toContain(`machine-${id}-work-${i}`);
      }
    }
    const total = Object.values(loops).reduce((n, l) => n + l.frames, 0);
    expect(sheet.names).toHaveLength(total);
  });
});

describe("what plays, and the particles", () => {
  const work = (id: string, doneAt?: number) => ({
    x: 1,
    y: 1,
    id,
    job: doneAt === undefined ? undefined : { output: "x", count: 1, doneAt },
  });

  it("a machine plays only while a job runs", () => {
    const g = newGame();
    const now = (g.day.clock.day - 1) * 1600 + (g.day.clock.minutes - 360);
    expect(machineWorking(g, work("keg"))).toBe(false);
    expect(machineWorking(g, work("keg", now + 500))).toBe(true);
    expect(machineWorking(g, work("keg", now - 10))).toBe(false);
  });

  it("a bee house stays still in winter", () => {
    const g = newGame();
    g.day.clock.day = 28 * 3 + 1;
    expect(machineWorking(g, work("bee-house", 10 ** 9))).toBe(false);
    g.day.clock.day = 2;
    expect(machineWorking(g, work("bee-house", 10 ** 9))).toBe(true);
  });

  it("names working frames like the sheet", () => {
    expect(workKey("keg", 3)).toBe("machine-keg-work-3");
  });

  it("pools a particle per slot, each living its life", () => {
    const p = { life: 1200, every: 400, spawn: [[0, 0]] as [number, number][] };
    expect(particlePool(p)).toBe(4);
    expect(particleAt(p, 1000, 2, 4)).toEqual({ spawn: 0, age: 200 });
    expect(particleAt(p, 1000, 0, 4)).toEqual({ spawn: 0, age: 200 + 800 });
    expect(particleAt(p, 1000, 3, 4)).toBeNull();
    expect(particleAt(p, 100, 3, 4)).toBeNull();
    const live = [0, 1, 2, 3].filter((i) => particleAt(p, 5000, i, 4));
    expect(live).toHaveLength(3);
  });
});

describe("decor-loops.json (ID4a fire loops, ID6 and ID8c lamp and lantern glow)", () => {
  const fire = loadMachineLoops(
    JSON.parse(readFileSync("src/content/decor-loops.json", "utf8")),
  );
  const fireSheet = JSON.parse(
    readFileSync("art/placed/placed-decor-working.json", "utf8"),
  ) as { cell: number[]; names: string[] };

  it("passes the machine loop loader and matches the working sheet's names", () => {
    expect(Object.keys(fire).sort()).toEqual([
      "campfire",
      "gourd-lantern",
      "hollow-lantern",
      "iron-lamp-post",
      "keepsake-lantern",
      "stone-brazier",
      "torch",
      "wood-brazier",
      "wood-lamp-post",
    ]);
    expect(fireSheet.cell).toEqual([16, 32]);
    const names: string[] = [];
    for (const [id, l] of Object.entries(fire)) {
      expect(l.cellWidth).toBe(fireSheet.cell[0]);
      for (let i = 0; i < l.frames; i++) names.push(`light-${id}-work-${i}`);
    }
    expect(fireSheet.names).toEqual(names);
  });

  it("keys light frames as light-<id>-work-<n> and every loop is a light or decor lantern", () => {
    expect(lightWorkKey("campfire", 3)).toBe("light-campfire-work-3");
    expect(workKey("keg", 3)).toBe("machine-keg-work-3");
    for (const id of Object.keys(fire)) expect(isLight(id)).toBe(true);
  });

  it("makes the three lanterns lights that glow only at night (ID8d), with loops", () => {
    const radius = {
      "gourd-lantern": 10,
      "keepsake-lantern": 6,
      "hollow-lantern": 6,
    };
    for (const [id, r] of Object.entries(radius)) {
      expect(isLight(id)).toBe(true);
      expect(isFarmDecor(id)).toBe(false);
      expect(placeableById(id)?.light).toEqual({
        radius: r,
        onlyAtNight: true,
      });
      expect(fire[id]).toBeDefined();
    }
  });
});
