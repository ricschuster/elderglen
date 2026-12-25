import { describe, expect, it } from "vitest";
import { chop } from "../src/core/actions";
import { dropGoods } from "../src/core/ground";
import { deserialize, newGame, serialize } from "../src/core/save";
import { MATURE_STAGE } from "../src/core/trees";

const total = (g: ReturnType<typeof newGame>, id: string) =>
  g.inventory.count(id) +
  g.ground
    .each()
    .filter((p) => p.id === id)
    .reduce((n, p) => n + p.count, 0);

function fell() {
  const g = newGame();
  g.trees.add(5, 5, MATURE_STAGE);
  for (let i = 0; i < 30 && !g.ground.count; i++) chop(g, 5, 5, () => 0.5);
  return g;
}

describe("goods bursting out (note 146, G19)", () => {
  it("lie on the ground at once, with a burst from the tree", () => {
    const g = fell();
    const wood = total(g, "wood");
    expect(wood).toBeGreaterThan(0);
    expect(g.inventory.count("wood")).toBe(0);
    const bursts = g.ground.takeBursts();
    expect(bursts.find((b) => b.id === "wood")).toMatchObject({
      from: { x: 5, y: 5 },
      count: wood,
    });
    expect(g.ground.takeBursts()).toEqual([]);
    expect(total(g, "wood")).toBe(wood);
  });

  it("are counted once when saved in the air", () => {
    const g = fell();
    const wood = total(g, "wood");
    const loaded = deserialize(serialize(g))!;
    expect(total(loaded, "wood")).toBe(wood);
    expect(loaded.ground.takeBursts()).toEqual([]);
  });

  it("move to the pack once, pile by pile", () => {
    const g = newGame();
    dropGoods(g, undefined, 1, 1, "wood", 3);
    expect(g.ground.take(g.inventory, 1, 1, "wood")).toBe(3);
    expect(g.ground.take(g.inventory, 1, 1, "wood")).toBe(0);
    expect(total(g, "wood")).toBe(3);
  });

  it("stay lying when the pack has no room", () => {
    const g = newGame();
    dropGoods(g, undefined, 1, 1, "stone", 2);
    g.inventory.room = () => 0;
    expect(g.ground.take(g.inventory, 1, 1, "stone")).toBe(0);
    expect(g.ground.at(1, 1)).toMatchObject([{ count: 2 }]);
  });
});
