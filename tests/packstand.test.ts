import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import roomData from "../src/content/interior-rooms.json";
import { BACKPACK_SIZES } from "../src/core/inventory";
import { nextBackpack, PACK_STAND } from "../src/core/upgrades";
import { startGame } from "../src/core/toolbar";

describe("the store's pack display (note 146 G10)", () => {
  const map = maps.get("general-store");
  const stand = map.services.find((s) => s.kind === PACK_STAND)!;

  it("stands solid on its own spot, drawn there", () => {
    expect(map.isBlocked(stand.x, stand.y)).toBe(true);
    expect(roomData.maps["general-store"].builtins).toContainEqual([
      "pack-stand",
      stand.x,
      stand.y,
    ]);
  });

  it("can be reached from below", () => {
    expect(map.isBlocked(stand.x, stand.y + 1)).toBe(false);
  });

  it("has nothing more to offer at the biggest size", () => {
    const g = startGame();
    g.inventory.grow(BACKPACK_SIZES.at(-1)!);
    expect(nextBackpack(g.inventory)).toBeUndefined();
  });
});
