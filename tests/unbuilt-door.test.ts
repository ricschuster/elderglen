import { describe, expect, it } from "vitest";
import { isOpenGround, unbuiltDoor } from "../src/core/actions";
import { farmMapOf } from "../src/core/farmtypes";
import { newGame } from "../src/core/save";

describe("an unbuilt coop or barn door", () => {
  it("is plain ground until built, then a door again", () => {
    const g = newGame();
    const map = farmMapOf(g);
    for (const id of ["barn", "coop"] as const) {
      const door = map.exits.find((e) => e.id === id)!;
      const step = map.entry(`from_${id}`)!;
      for (const t of [door, step]) {
        g.rocks.remove?.(t.x, t.y);
        g.twigs.remove(t.x, t.y);
        g.weeds.remove?.(t.x, t.y);
      }
      expect(unbuiltDoor(g, door)).toBe(true);
      expect(isOpenGround(g, map, door.x, door.y)).toBe(true);
      expect(isOpenGround(g, map, step.x, step.y)).toBe(true);
      if (id === "barn") g.animals.barnBuilt = true;
      else g.animals.coopBuilt = true;
      expect(unbuiltDoor(g, door)).toBe(false);
      expect(isOpenGround(g, map, door.x, door.y)).toBe(false);
      expect(isOpenGround(g, map, step.x, step.y)).toBe(false);
    }
  });
});
