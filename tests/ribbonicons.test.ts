import { describe, expect, it } from "vitest";
// `core/items` sits in an import cycle that loads only when it is entered from here.
import "../src/core/save";
import { iconKey } from "../src/scenes/art";
import { fishKey } from "../src/scenes/art-fish";
import { isGiftRibbon } from "../src/scenes/art-ribbons";

describe("things called a ribbon", () => {
  it("the kelp ribbon is a fish with the fish's picture", () => {
    expect(isGiftRibbon("kelp-ribbon")).toBe(false);
    expect(iconKey("kelp-ribbon")).toBe(fishKey("kelp-ribbon"));
  });

  it("a heart ribbon is a gift ribbon, the Parade Ribbon is not", () => {
    expect(isGiftRibbon("alder-ribbon")).toBe(true);
    expect(isGiftRibbon("parade-ribbon")).toBe(false);
  });
});
