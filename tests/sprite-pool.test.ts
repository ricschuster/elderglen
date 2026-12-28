import { describe, expect, it } from "vitest";
import { SpritePool, spriteSignature } from "../src/scenes/sprite-pool";

describe("the signature rule of a redraw", () => {
  it("is the picture and the place", () => {
    const one = spriteSignature(8, 16, "rock");
    expect(spriteSignature(8, 16, "rock")).toBe(one);
    expect(spriteSignature(8, 16, "rock-cracked")).not.toBe(one);
    expect(spriteSignature(9, 16, "rock")).not.toBe(one);
    expect(spriteSignature(8, 17, "rock")).not.toBe(one);
  });

  it("hands each kept item out once, first kept first", () => {
    const pool = new SpritePool<string>();
    pool.keep("a", "first");
    pool.keep("a", "second");
    expect(pool.take("a")).toBe("first");
    expect(pool.take("a")).toBe("second");
    expect(pool.take("a")).toBeUndefined();
    expect(pool.take("b")).toBeUndefined();
  });

  it("drains what nobody took, last kept first", () => {
    const pool = new SpritePool<string>();
    pool.keep("a", "one");
    pool.keep("b", "two");
    pool.keep("c", "three");
    pool.take("b");
    expect(pool.drain()).toEqual(["three", "one"]);
    expect(pool.drain()).toEqual([]);
  });
});
