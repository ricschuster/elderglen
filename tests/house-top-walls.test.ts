import { describe, expect, it } from "vitest";
import { mapFiles } from "../src/content/maps";
import { HOUSE_MAP } from "../src/core/house";

// Every farm house room has a top wall of at least 3 rows, at every tier and in every
// renovation layer on its own (note 133 ruling 1 and 5).

const json = mapFiles[HOUSE_MAP]!;
const W = json.width;
const H = json.height;
const WALL = 7;
const tierOf = (n: string) => Number(/-t(\d+)$/.exec(n)?.[1] ?? 0);
const grounds = json.layers.filter(
  (l) => l.type === "tilelayer" && /^ground/.test(l.name),
);
const conditional = (l: { properties?: { name: string }[] }) =>
  (l.properties ?? []).some((p) => p.name === "when");

/** The picture of a tier with the named layers on top of the always-on ones. */
function picture(tier: number, extra: string[]): number[] {
  const out = new Array<number>(W * H).fill(0);
  for (const l of grounds)
    if (
      tierOf(l.name) <= tier &&
      (!conditional(l) || extra.includes(l.name) || extra.includes("*"))
    )
      l.data!.forEach((v, i) => {
        if (v) out[i] = v;
      });
  return out;
}

/** A layer that only exists on top of others. */
const NEEDS: Record<string, string[]> = {
  "ground-reno-dining-open-t2": ["ground-reno-dining-t2"],
  "ground-corner-stairs-t2": [
    "ground-reno-corner-t2",
    "ground-spouse-t1",
    "ground-spouse-t2",
  ],
};

describe("house top walls", () => {
  const variants: [string, number, string[]][] = [];
  for (const tier of [0, 1, 2]) {
    variants.push([`tier ${tier}`, tier, []]);
    variants.push([`tier ${tier} with every conditional layer`, tier, ["*"]]);
    for (const l of grounds.filter(
      (g) => conditional(g) && tierOf(g.name) <= tier,
    ))
      variants.push([
        `tier ${tier} with ${l.name}`,
        tier,
        [l.name, ...(NEEDS[l.name] ?? [])],
      ]);
  }
  it.each(variants)(
    "%s: every floor has 3 wall rows above it",
    (_n, tier, extra) => {
      const pic = picture(tier, extra);
      const bad: string[] = [];
      for (let y = 0; y < H; y++)
        for (let x = 0; x < W; x++) {
          const v = pic[y * W + x]!;
          if (v === 0 || v === WALL) continue;
          let k = 0;
          while (y - k - 1 >= 0 && pic[(y - k - 1) * W + x] === WALL) k++;
          const above = y - k - 1 >= 0 ? pic[(y - k - 1) * W + x]! : 0;
          // Floor straight above floor is no wall; a wall run under void or under another floor needs 3.
          if (k === 0 && above !== 0) continue;
          if (k < 3) bad.push(`${x},${y} has ${k}`);
        }
      expect(bad.slice(0, 12)).toEqual([]);
    },
  );
});
