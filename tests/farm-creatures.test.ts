import { describe, expect, it, vi } from "vitest";
import { move } from "../src/core/movement";
import { PLAYER } from "../src/scenes/farm-consts";
import { walkAmongCreatures } from "../src/scenes/farm-creatures";
import type { FarmScene } from "../src/scenes/FarmScene";

// The walk with a creature in the way (note 140 A4c), on an open floor with one animal on tile (6, 2).
const asked = vi.hoisted(() => {
  // farm-consts reads the page address when it loads.
  vi.stubGlobal("location", { search: "" });
  return [] as number[];
});
vi.mock("../src/scenes/farm-animals", () => ({
  animalTiles: () => [{ id: 7, x: 6, y: 2 }],
  moveAnimalAside: (_farm: unknown, id: number) => {
    asked.push(id);
    return "ok";
  },
}));
vi.mock("../src/scenes/farm-pet", () => ({
  petTiles: () => [],
  movePetAside: () => "ok",
}));

describe("walking into a creature", () => {
  it("counts the push from where the creature stops the farmer, not from where it is seen ahead", () => {
    const farm = {
      pos: { x: 24, y: 43 },
      facing: "right",
      mapId: "barn",
      map: { tileSize: 16 },
      tapPath: [],
      tileBlocked: () => false,
      walkBlocked: () => false,
      rocks: () => undefined,
      actionPrompt: () => undefined,
    } as unknown as FarmScene;
    const delta = { x: 4, y: 0 };
    let stopped = 0;
    for (let i = 0; i < 60 && !asked.length; i++) {
      const free = move(farm.pos, delta, PLAYER, 16, () => false);
      farm.pos = walkAmongCreatures(farm, 50, { x: 1, y: 0 }, delta);
      if (farm.pos.x < free.x) stopped += 50;
    }
    expect(asked).toEqual([7]);
    // PUSH_MS: the creature is asked aside after 0.3 s of standing against it.
    expect(stopped).toBe(300);
  });
});
