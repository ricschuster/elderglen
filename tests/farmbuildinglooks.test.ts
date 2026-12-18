import { describe, expect, it } from "vitest";
import {
  barnLookKey,
  cabinLookKey,
  coopLookKey,
  siloLookKey,
  siteLookKey,
  stableLookKey,
} from "../src/core/farmbuildinglooks";
import { glimpseKey } from "../src/core/artseason";

describe("farm building look keys", () => {
  it("names coops and barns by tier and open state", () => {
    expect(coopLookKey("coop", false)).toBe("building-coop-spring");
    expect(coopLookKey("big", true)).toBe("building-coop-big-open-spring");
    expect(barnLookKey("deluxe", false)).toBe("building-barn-deluxe-spring");
    expect(barnLookKey("barn", true)).toBe("building-barn-open-spring");
  });
  it("names silo, stable, cabins and sites", () => {
    expect(siloLookKey()).toBe("building-silo-spring");
    expect(stableLookKey()).toBe("building-stable-spring");
    expect(cabinLookKey("log", 0)).toBe("building-cabin-log-spring");
    expect(cabinLookKey("stone", 1)).toBe("building-cabin-stone-t1-spring");
    expect(cabinLookKey("plank", 3)).toBe("building-cabin-plank-t2-spring");
    expect(siteLookKey("barn")).toBe("site-barn-spring");
  });
  it("swaps the season through glimpseKey", () => {
    expect(glimpseKey(coopLookKey("big", true), "winter")).toBe(
      "building-coop-big-open-winter",
    );
    expect(coopLookKey("coop", false, "fall")).toBe("building-coop-fall");
  });
});
