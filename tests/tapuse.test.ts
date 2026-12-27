import { describe, expect, it } from "vitest";
import { FarmMap, type TiledMapJson } from "../src/core/map";
import { heldAt, startGame, TOOLS, type Held } from "../src/core/toolbar";
import { tapPick, tapUse } from "../src/core/tapuse";
import { useHeld } from "../src/core/tools";

const layer = (name: string, data: number[]) => ({
  name,
  type: "tilelayer",
  data,
});

/** A 3x1 map: tillable, tillable, hard ground. */
function map(): FarmMap {
  const json: TiledMapJson = {
    width: 3,
    height: 1,
    tilewidth: 16,
    tileheight: 16,
    layers: [
      layer("collision", [0, 0, 0]),
      layer("soil", [1, 1, 0]),
      {
        name: "objects",
        type: "objectgroup",
        objects: [{ name: "start", class: "entry", x: 0, y: 0 }],
      },
    ],
  };
  return FarmMap.fromTiled(json);
}

const hoe: Held = { kind: "tool", tool: "hoe" };
const can: Held = { kind: "tool", tool: "can" };
const axe: Held = { kind: "tool", tool: "axe" };

describe("tapUse", () => {
  it("the hoe fits diggable ground, not tilled or hard ground", () => {
    const g = startGame();
    const m = map();
    expect(tapUse(g, m, hoe, 0, 0)).toBe("use");
    expect(tapUse(g, m, hoe, 2, 0)).toBe("walk");
    useHeld(g, m, hoe, 0, 0);
    expect(tapUse(g, m, hoe, 0, 0)).toBe("walk");
  });

  it("the can fits tilled soil that is dry, not bare or watered ground", () => {
    const g = startGame();
    const m = map();
    expect(tapUse(g, m, can, 0, 0)).toBe("walk");
    useHeld(g, m, hoe, 0, 0);
    expect(tapUse(g, m, can, 0, 0)).toBe("use");
    useHeld(g, m, can, 0, 0);
    expect(tapUse(g, m, can, 0, 0)).toBe("walk");
  });

  it("a chest is set down from afar on open ground, path or soil; a torch is not", () => {
    const g = startGame();
    const m = map();
    const chest: Held = { kind: "item", id: "chest", count: 1 };
    expect(tapUse(g, m, chest, 1, 0)).toBe("use");
    expect(tapUse(g, m, chest, 2, 0)).toBe("use");
    // Taken: the old rule, so a tap beside it still opens or explains.
    g.chests.add("farm", 1, 0, "chest");
    expect(tapUse(g, m, chest, 1, 0, "farm")).toBe("other");
    // In the village a tap with a chest in hand is a walk.
    expect(tapUse(g, m, chest, 2, 0, "hearthwell")).toBe("other");
    expect(tapUse(g, m, { kind: "item", id: "torch", count: 1 }, 2, 0)).toBe(
      "other",
    );
  });

  it("seeds fit empty tilled soil only", () => {
    const g = startGame();
    const m = map();
    const seeds = heldAt(g, TOOLS.length);
    expect(tapUse(g, m, seeds, 0, 0)).toBe("walk");
    useHeld(g, m, hoe, 0, 0);
    expect(tapUse(g, m, seeds, 0, 0)).toBe("use");
    useHeld(g, m, seeds, 0, 0);
    expect(tapUse(g, m, seeds, 0, 0)).toBe("walk");
  });

  it("a tap that only walks costs nothing", () => {
    const g = startGame();
    const m = map();
    const before = g.day.energy.current;
    tapUse(g, m, hoe, 2, 0);
    expect(g.day.energy.current).toBe(before);
  });

  it("the axe is not judged: the scene keeps its rule", () => {
    expect(tapUse(startGame(), map(), axe, 0, 0)).toBe("other");
  });
});

describe("tapPick", () => {
  it("a ripe crop is picked by hand, a growing one or bare soil is not", () => {
    const g = startGame();
    const m = map();
    useHeld(g, m, hoe, 0, 0);
    expect(tapPick(g, m, 0, 0)).toBe(false);
    g.farm.plant(0, 0, "parsnip", "spring");
    expect(tapPick(g, m, 0, 0)).toBe(false);
    g.farm.plotAt(0, 0)!.crop!.daysGrown = 99;
    expect(tapPick(g, m, 0, 0)).toBe(true);
    // A ripe crop is a harvest first: the can would not water it by tap.
    expect(tapPick(g, m, 1, 0)).toBe(false);
  });

  it("a forage item is picked by hand", () => {
    const g = startGame();
    const m = map();
    expect(tapPick(g, m, 2, 0)).toBe(false);
    g.forage.respawn("spring", [{ x: 2, y: 0 }], () => 0);
    expect(tapPick(g, m, 2, 0)).toBe(!!g.forage.itemAt(2, 0));
  });
});
