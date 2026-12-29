import { describe, expect, it } from "vitest";
import { canHaveQuality } from "../src/core/hasquality";
import { FISH } from "../src/core/fishing";
import { MACHINES } from "../src/core/processing";

describe("canHaveQuality", () => {
  it("is true for goods that play gives a quality", () => {
    for (const id of ["parsnip", "salmonberry", "egg", "wool", "truffle"])
      expect(canHaveQuality(id), id).toBe(true);
    for (const id of ["cheese", "goat-cheese", "mead", "pale-ale"])
      expect(canHaveQuality(id), id).toBe(true);
    for (const f of FISH) expect(canHaveQuality(f.id), f.id).toBe(true);
  });

  it("is false for machines and other things without one", () => {
    for (const m of MACHINES) expect(canHaveQuality(m.id), m.id).toBe(false);
    for (const id of [
      "parsnip-seed",
      "wood",
      "stone",
      "coal",
      "cloth",
      "torch",
    ])
      expect(canHaveQuality(id), id).toBe(false);
  });
});
