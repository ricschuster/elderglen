import { describe, expect, it } from "vitest";
import { itemWords } from "../src/core/itemwords";

describe("an item's name inside a sentence", () => {
  it("goes small, but a person keeps their capital", () => {
    expect(itemWords("parsnip")).toBe("parsnip");
    expect(itemWords("oak-bed")).toBe("oak bed");
    expect(itemWords("oriel-trunk")).toBe("Oriel's trunk");
  });

  it("knows a trade from a person", () => {
    expect(itemWords("fisher-stew")).toMatch(/^fisher/);
  });
});
