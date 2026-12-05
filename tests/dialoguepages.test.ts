import { describe, expect, it } from "vitest";
import { pages, typed } from "../src/core/dialoguepages";

describe("pages", () => {
  it("gives one empty page for empty text", () => {
    expect(pages("", 20, 3)).toEqual([""]);
  });
  it("wraps on words and never splits one", () => {
    expect(pages("the quick brown fox", 10, 5)).toEqual([
      "the quick\nbrown fox",
    ]);
  });
  it("starts a new page after the line limit", () => {
    expect(pages("aa bb cc dd", 5, 2)).toEqual(["aa bb\ncc dd"]);
    expect(pages("aa bb cc dd ee", 5, 2)).toEqual(["aa bb\ncc dd", "ee"]);
  });
  it("breaks words longer than a line", () => {
    expect(pages("abcdefghij", 4, 5)).toEqual(["abcd\nefgh\nij"]);
  });
  it("honours explicit newlines", () => {
    expect(pages("one\ntwo", 20, 5)).toEqual(["one\ntwo"]);
    expect(pages("one\n\nthree", 20, 5)).toEqual(["one\n\nthree"]);
  });
  it("keeps every word", () => {
    const text = "It is a fine morning and the geese are loud again today.";
    const got = pages(text, 14, 2).join(" ").split(/\s+/).join(" ");
    expect(got).toBe(text);
  });
});

describe("typed", () => {
  it("reveals the prefix at the given rate", () => {
    expect(typed("hello", 0, 40)).toBe("");
    expect(typed("hello", 50, 40)).toBe("he");
    expect(typed("hello", 1000, 40)).toBe("hello");
    expect(typed("hello", -5, 40)).toBe("");
  });
});
