import { describe, expect, it } from "vitest";
import { layout, pages, typed } from "../src/core/dialoguepages";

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

describe("layout with notes", () => {
  it("puts notes under the words when they fit", () => {
    expect(layout("Hello there", 30, ["One.", "Two."])).toEqual([
      { body: "Hello there", note: "One.\nTwo.", noteAt: 1 },
    ]);
  });
  it("gives them their own page when they do not", () => {
    const text = "Aaaa bbbb cccc dddd eeee ffff gggg";
    const list = layout(text, 10, ["A note of three lines"]);
    expect(list.at(-1)).toMatchObject({ body: "", noteAt: 0 });
    expect(list.at(-1)!.note.replace(/\n/g, " ")).toBe("A note of three lines");
    expect(list.slice(0, -1).every((p) => p.note === "")).toBe(true);
  });
  it("keeps the first letter with its word", () => {
    expect(layout("They took to you", 30)[0]!.body).toBe("They took to you");
  });
  it("holds as many lines a page as the box has room for", () => {
    const text = "one two three four five six seven";
    expect(layout(text, 5)).toHaveLength(2);
    expect(layout(text, 5, [], 7)).toHaveLength(1);
  });
});
