import { describe, expect, it } from "vitest";
import { mapFiles } from "../src/content/maps";

// Every top wall in the thirteen village interiors, and in the outside ones whose plan is
// settled, is at least 3 rows (48 px) tall, as the farm house's is (note 133 ruling 1, note 136 V0,
// note 142 N0 and N3a; the house has its own test for its layers).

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
  "fisher-hut",
  "fisher-loft",
  "forest-farmstead",
  "beach-elf-house",
  "mine",
  "forge",
  "hermit-tower",
  "mine-room",
  "quarry-tent",
];
// Blocked ground tiles that are not floor a player stands on: the tops of the hall's tank and
// board bays (one deep, below the great hall) and the two room scrolls set in the wall row
// (note 40 decision 9), and Maren's rock step.
const SKIP: Record<string, string[]> = {
  hall: ["21,19", "32,19", "14,20", "39,20"],
  // The one tile step at the east end of Maren's cut rock room (approved plan, note 142).
  "mine-room": ["12,8"],
};
const WALL = 7;
const DOOR = 9;

describe("interior top walls", () => {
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
        if (SKIP[id]?.includes(`${x},${y}`)) continue;
        if (k < 3) bad.push(`${x},${y} has ${k}`);
      }
    expect(bad.slice(0, 12)).toEqual([]);
  });
});
