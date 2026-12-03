import { describe, expect, it } from "vitest";
import { objectShadowWidth, shadowShape } from "../src/core/shadow";
import { stoneLookKey, twigLookKey } from "../src/core/clutterlook";
import { logLookKey, stumpLookKey } from "../src/core/clutterlook";
import objectSheet from "../art/objects/objects-spring.json";

// Note 119 step 12.17: soft shadows under boulders, every stump kind, the hollow log and
// the bin; none under small stones, pebbles, twigs, branches or weeds.

describe("object shadows", () => {
  it("gives the boulders, stumps, log and bin a foot width", () => {
    for (const k of ["a", "b"])
      expect(objectShadowWidth(`rock-boulder-spring-${k}`)).toBeGreaterThan(14);
    for (const k of [
      stumpLookKey(false, "spring"),
      stumpLookKey(true, "spring"),
      logLookKey("spring"),
      "stump-felled-birch-spring",
      "stump-felled-pine-spring",
      "stump-felled-yew-spring",
      "bin-spring",
    ])
      expect(objectShadowWidth(k)).toBeGreaterThan(0);
    expect(objectShadowWidth(stumpLookKey(true, "spring"))).toBeGreaterThan(
      objectShadowWidth(stumpLookKey(false, "spring")) ?? 99,
    );
  });

  it("gives small stones, pebbles, twigs, branches and weeds none", () => {
    for (let i = 0; i < 300; i++) {
      expect(objectShadowWidth(stoneLookKey(i, 7, false, "spring", true))).toBe(
        undefined,
      );
      expect(objectShadowWidth(twigLookKey(i, 7, "spring", true))).toBe(
        undefined,
      );
    }
    expect(objectShadowWidth("weed-spring-a")).toBe(undefined);
  });

  it("keeps every foot narrower than its picture's cell, shadow a little wider", () => {
    const cw = objectSheet.cell[0] ?? 0;
    for (const k of [
      "rock-boulder-spring-a",
      "stump-large-spring",
      "bin-spring",
    ]) {
      const w = objectShadowWidth(k)!;
      expect(w).toBeLessThan(cw);
      expect(shadowShape(w).width).toBeGreaterThan(w);
    }
  });
});
