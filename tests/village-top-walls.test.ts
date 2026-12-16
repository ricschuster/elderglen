import { describe, expect, it } from "vitest";
import { mapFiles } from "../src/content/maps";

// Every top wall in the thirteen village interiors is at least 3 rows (48 px) tall, as the farm
// house's is (note 133 ruling 1, note 136 V0; the house has its own test for its layers).

const MAPS = [
  "general-store",
  "smithy",
  "hatter",
  "inn",
  "sawmill",
  "burrow-gardener",
  "burrow-retired",
  "burrow-young",
  "healer",
  "library",
  "outpost",
  "outpost-rooms",
  "hall",
];
const WALL = 7;
const DOOR = 9;

describe("village interior top walls", () => {
  it.each(MAPS)("%s: every floor has 3 wall rows above it", (id) => {
    const json = mapFiles[id]!;
    const W = json.width;
    const H = json.height;
    const pic = new Array<number>(W * H).fill(0);
    for (const l of json.layers)
      if (l.type === "tilelayer" && /^ground/.test(l.name))
        l.data!.forEach((v, i) => {
          if (v) pic[i] = v;
        });
    const bad: string[] = [];
    for (let y = 0; y < H; y++)
      for (let x = 0; x < W; x++) {
        const v = pic[y * W + x]!;
        if (v === 0 || v === WALL) continue;
        let k = 0;
        while (y - k - 1 >= 0 && pic[(y - k - 1) * W + x] === WALL) k++;
        const above = y - k - 1 >= 0 ? pic[(y - k - 1) * W + x]! : 0;
        if (k === 0 && above !== 0) continue;
        // A doorway in an inner partition (the steward's rooms at 11,13) has only its lintel
        // above it with floor beyond: that is not a top wall.
        if (v === DOOR && above !== 0 && above !== WALL) continue;
        if (k < 3) bad.push(`${x},${y} has ${k}`);
      }
    expect(bad.slice(0, 12)).toEqual([]);
  });
});
