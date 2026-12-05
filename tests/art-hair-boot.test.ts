import { describe, expect, it } from "vitest";
import { artSheets } from "../src/scenes/art-sheets";

// Note 121, package H1: the hairstyles beyond hair-short are exported to
// art/people/ but not loaded at boot until the hair choice is wired.
describe("people hair sheets at boot", () => {
  it("loads hair-short for every body and no other hairstyle", () => {
    const hair = artSheets()
      .map((s) => s.name)
      .filter((n) => n.startsWith("people-") && n.includes("-hair-"));
    expect(hair.length).toBe(20);
    expect(hair.every((n) => n.includes("-hair-short-"))).toBe(true);
  });
});
