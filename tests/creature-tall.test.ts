import { describe, expect, it } from "vitest";
import { swingTargets, WEAPONS } from "../src/core/combat";
import { creatureById, newCreature } from "../src/core/creatures";

const sling = WEAPONS.find((w) => w.family === "sling")!;
const blade = WEAPONS.find((w) => w.family === "blade")!;
const player = { x: 100, y: 100 };

describe("a tall body (note 141)", () => {
  it("is only the Old Digger", () => {
    expect(creatureById("old-digger")?.tall).toBe(true);
  });

  it("is hit by a shot at its head, where a small one is missed", () => {
    // The shot flies along y = 94; the feet are 14 pixels below it.
    const digger = newCreature(1, "old-digger", 140, 114);
    const small = newCreature(2, "pebbleback", 140, 114);
    const aim = { x: 1, y: 0 };
    expect(swingTargets(sling, "right", player, [digger], 16, aim)).toEqual([
      digger,
    ]);
    expect(swingTargets(sling, "right", player, [small], 16, aim)).toEqual([]);
  });

  it("is reached by a blade at its upper body, where a small one is not", () => {
    const y = player.y + blade.reach * 16 + 14;
    const digger = newCreature(1, "old-digger", 100, y);
    const small = newCreature(2, "pebbleback", 100, y);
    expect(swingTargets(blade, "down", player, [digger])).toEqual([digger]);
    expect(swingTargets(blade, "down", player, [small])).toEqual([]);
  });
});
