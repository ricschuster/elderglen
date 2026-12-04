import "../src/core/items";
import { describe, expect, it } from "vitest";
import { POND_SPECIES, agedRoeOf, roeOf } from "../src/core/pondspecies";
import { roeIconKey } from "../src/scenes/art-shell";

describe("roe art keys", () => {
  it("gives every roe and aged roe a picture key, aged ones different", () => {
    for (const s of POND_SPECIES) {
      expect(roeIconKey(roeOf(s.id)), s.id).toBeDefined();
      expect(roeIconKey(agedRoeOf(s.id)), s.id).toBeDefined();
      expect(roeIconKey(roeOf(s.id))).not.toBe(roeIconKey(agedRoeOf(s.id)));
    }
    expect(roeIconKey("carp")).toBeUndefined();
  });
});
