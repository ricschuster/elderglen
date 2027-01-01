import { describe, expect, it } from "vitest";
import content from "../src/content/runaway-cart.json";
import lamplighter from "../src/content/lamplighter.json";
import {
  cartBoard,
  keepCartGame,
  loadCartBox,
  mergeCartBox,
  newCartBox,
  saveCartBox,
} from "../src/core/cartbox";
import { CartGame, newCartSave } from "../src/core/cartgame";

describe("the box of the cart", () => {
  it("saves nothing while untouched", () => {
    expect(saveCartBox(newCartBox())).toBeUndefined();
    expect(saveCartBox({ ...newCartBox(), seen: true })!.seen).toBe(true);
  });

  it("loads whatever it is given", () => {
    for (const raw of [undefined, null, 3, "x", [], { standard: 4, best: -1 }])
      expect(loadCartBox(raw)).toEqual(newCartBox());
    const run = { ...newCartSave(false), post: "a", time: -3, lost: [1, "b"] };
    expect(loadCartBox({ easier: run }).easier).toMatchObject({
      easy: true,
      post: -1,
      time: 0,
      lost: [1],
    });
    expect(loadCartBox({ standard: { ...run, lives: 0 } }).standard).toBeNull();
  });

  it("keeps one run for each setting", () => {
    const box = newCartBox();
    keepCartGame(box, new CartGame({ ...newCartSave(false), ride: 2 }));
    keepCartGame(box, new CartGame({ ...newCartSave(true), ride: 4 }));
    const back = loadCartBox(JSON.parse(JSON.stringify(box)));
    expect([back.standard!.ride, back.easier!.ride]).toEqual([2, 4]);
    expect(back).toEqual(box);
  });

  it("never takes back a win, the feast or the best score", () => {
    const old = { ...newCartBox(), won: true, feast: true, best: 500 };
    expect(mergeCartBox(old, { best: 20 })).toMatchObject({
      won: true,
      feast: true,
      best: 500,
    });
    expect(mergeCartBox(newCartBox(), { best: 20 }).best).toBe(20);
  });

  it("has a board of its own from the same villagers", () => {
    const names = (b: { name: string }[]) => b.map((e) => e.name);
    expect([...names(content.board)].sort()).toEqual(
      [...names(lamplighter.board)].sort(),
    );
    expect(names(content.board)).not.toEqual(names(lamplighter.board));
    expect(cartBoard(99999)[0]).toMatchObject({ name: "You", you: true });
  });
});
