import { describe, expect, it } from "vitest";
import { ALL_CROPS, cropById } from "../src/core/crops";
import { growthPicture, stagesFor } from "../src/core/cropstage";

const ks = (id: string, days: number[]) =>
  days.map((d) => {
    const p = growthPicture(cropById(id)!, d, false);
    return p.kind === "grow" ? p.k : p.kind;
  });

describe("crop growth pictures", () => {
  it("every crop has the stage count its grow days give", () => {
    for (const c of ALL_CROPS)
      expect(c.stages, c.id).toBe(stagesFor(c.growDays));
  });
  it("parsnip, 3 stages over 4 days", () => {
    expect(ks("parsnip", [0, 1, 2, 3, 4])).toEqual(["sown", 1, 2, 3, 3]);
    expect(growthPicture(cropById("parsnip")!, 4, true)).toEqual({
      kind: "ripe",
    });
  });
  it("cauliflower, 5 stages over 12 days", () => {
    expect(ks("cauliflower", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])).toEqual([
      1, 1, 2, 2, 3, 3, 3, 4, 4, 5, 5, 5,
    ]);
  });
  it("a regrown tomato shows its last stage", () => {
    expect(growthPicture(cropById("tomato")!, 7, false, true)).toEqual({
      kind: "grow",
      k: 5,
    });
  });
});
