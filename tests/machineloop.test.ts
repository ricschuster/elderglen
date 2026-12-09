import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import {
  checkMachineLoops,
  loadMachineLoops,
  loopFrame,
  loopLength,
  loopPhase,
  loopSpeed,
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
  it("is a good file for the five approved machines", () => {
    expect(checkMachineLoops(loops)).toEqual([]);
    expect(Object.keys(loops).sort()).toEqual([
      "bee-house",
      "cask",
      "dye-vat",
      "keg",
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
