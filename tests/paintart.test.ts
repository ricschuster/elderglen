import { describe, expect, it } from "vitest";
import { ArtStore, Missing } from "../src/core/paintart";

describe("the pictures of a painter in a worker", () => {
  it("knows a named picture before it has it, and asks for it by name", () => {
    const store = new ArtStore<{ w: number }>();
    store.name(["grass"]);
    expect(store.exists("grass")).toBe(true);
    expect(store.exists("sand")).toBe(false);
    expect(() => store.get("grass")).toThrow(Missing);
    try {
      store.get("grass");
    } catch (e) {
      expect((e as Missing).key).toBe("grass");
    }
  });

  it("gives a picture out, and its name back", () => {
    const store = new ArtStore<{ w: number }>();
    const picture = { w: 16 };
    store.put("grass", picture);
    store.name(["grass", "sand"]);
    expect(store.get("grass").getSourceImage()).toBe(picture);
    expect(store.get("grass").source[0]).toBe(picture);
    expect(store.keyOf(picture)).toBe("grass");
    expect(store.keyOf({ w: 16 })).toBeUndefined();
    expect(store.getTextureKeys()).toEqual(["grass", "sand"]);
  });
});
