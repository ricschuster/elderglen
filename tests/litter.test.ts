import { describe, expect, it } from "vitest";
import { leafLitter, LITTER_STAMPS, type LitterMap } from "../src/core/litter";
import type { TreeArt } from "../src/core/treeart";

const sizes = LITTER_STAMPS.map(() => ({ width: 7, height: 4 }));

const map = (
  trees: { x: number; y: number; art: TreeArt }[],
  path: (x: number, y: number) => boolean = () => false,
): LitterMap => ({
  width: 30,
  height: 20,
  ground: () => true,
  path,
  trees,
});

const oaks = map([
  { x: 5, y: 5, art: "oak" },
  { x: 20, y: 12, art: "birch" },
]);

describe("leafLitter", () => {
  it("is deterministic", () => {
    const a = leafLitter(oaks, "fall", "farm", sizes);
    expect(a.length).toBeGreaterThan(0);
    expect(leafLitter(oaks, "fall", "farm", sizes)).toEqual(a);
    expect(leafLitter(oaks, "fall", "other", sizes)).not.toEqual(a);
  });

  it("lies only in fall", () => {
    for (const season of ["spring", "summer", "winter"] as const)
      expect(leafLitter(oaks, season, "farm", sizes)).toEqual([]);
  });

  it("lies under no pine or yew", () => {
    const evergreens = map([
      { x: 5, y: 5, art: "pine" },
      { x: 20, y: 12, art: "yew" },
    ]);
    expect(leafLitter(evergreens, "fall", "farm", sizes)).toEqual([]);
  });

  it("is denser near the trunk than far from it", () => {
    let near = 0;
    let far = 0;
    for (const seed of ["a", "b", "c", "d", "e", "f"])
      for (const p of leafLitter(oaks, "fall", seed, sizes)) {
        const cx = p.x + 3.5;
        const cy = p.y + 2;
        const d = Math.min(
          Math.hypot(cx - 5.5 * 16, cy - 5.8 * 16),
          Math.hypot(cx - 20.5 * 16, cy - 12.8 * 16),
        );
        if (d < 12) near++;
        else if (d >= 12 && d < 24) far++;
      }
    // Per unit area: the inner disc is a third of the outer ring's area.
    expect(near * 3).toBeGreaterThan(far);
    expect(near).toBeGreaterThan(0);
  });

  it("is sparse along paths and keeps off other ground", () => {
    const paths = map([], (_x, y) => y === 10);
    const p = leafLitter(paths, "fall", "farm", sizes);
    expect(p.length).toBeGreaterThan(0);
    expect(p.length).toBeLessThan(30);
    const blocked = { ...oaks, ground: () => false };
    expect(leafLitter(blocked, "fall", "farm", sizes)).toEqual([]);
  });
});
