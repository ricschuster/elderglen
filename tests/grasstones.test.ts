import { describe, expect, it } from "vitest";
import {
  deepPixels,
  GRASS_DECOR_STAMPS,
  grassDecor,
  grassZones,
  quantileSorted,
  ZONE_SHADE,
  ZONE_SUNLIT,
  zoneNoise,
} from "../src/core/grasstones";
import rules from "../art-source/terrain/dualgrid-rules.json";

// A small map; `g` and `f` are grass, the rest not. The expected numbers come from px
// (`art-source/tools/px.py`: zone_noise, zone_masks and decor_paint's loop) on the same
// rows with map id "farm", so the game draws what px draws.
const ROWS = [
  "gggggggggggggggggggg",
  "gggggggggggggggggggg",
  "gggggeeeeggggggggggg",
  "ggggeeeeeegggfgggggg",
  "gggggeeeggggggpppppp",
  "gggggggggggggggggggg",
  "gggggggggg~~~ggggggg",
  "ggggfgggg~~~~ggggggg",
  "gggggggggg~~gggggggg",
  "gggggggggggggggggggg",
  "ggggggggggggggggeeee",
  "ggggggggggggggggeeee",
  "gggggggggggggggggggg",
  "gggggggggggggggggggg",
];
const W = 20;
const H = 14;
const grass = (x: number, y: number) => "gf".includes(ROWS[y]![x]!);
// The stamps' sizes in the rules' order (art-source/stamps/flowers-*.png).
const SIZES = [
  [8, 6],
  [7, 6],
  [7, 6],
  [6, 6],
  [8, 7],
  [5, 4],
].map(([width, height]) => ({ width: width!, height: height! }));

describe("grass tone zones and wildflowers (note 116, note 119 step 10.2)", () => {
  it("makes the same value noise as px", () => {
    const n = zoneNoise(W, H, "farm", rules.zones.octaves);
    const at = (y: number, x: number) => n[y * W * 16 + x]!;
    expect(at(0, 0)).toBeCloseTo(0.700763990424, 10);
    expect(at(17, 33)).toBeCloseTo(0.808414089696, 10);
    expect(at(200, 301)).toBeCloseTo(0.862517312208, 10);
    expect(zoneNoise(W, H, "town", rules.zones.octaves)[0]).not.toBe(at(0, 0));
  });

  it("takes numpy's linear quantile", () => {
    expect(quantileSorted([1, 2, 3, 4], 0.5)).toBe(2.5);
    expect(quantileSorted([1, 2, 3, 4], 0)).toBe(1);
    expect(quantileSorted([1, 2, 3, 4], 1)).toBe(4);
  });

  it("picks the same shade and sunlit pixels as px", () => {
    const z = grassZones(W, H, grass, "farm");
    let shade = 0;
    let sunlit = 0;
    let check = 0;
    z.forEach((c, i) => {
      if (c === ZONE_SHADE) shade++;
      if (c === ZONE_SUNLIT) sunlit++;
      check = (check + i * c) % 1000003;
    });
    expect({ shade, sunlit, check }).toEqual({
      shade: 4615,
      sunlit: 16306,
      check: 491379,
    });
  });

  it("gives no zones on a map without grass", () => {
    expect(grassZones(4, 3, () => false, "farm").every((c) => c === 0)).toBe(
      true,
    );
  });

  it("keeps a pixel deep inside a mask only past min steps from its edge", () => {
    // One 16 by 16 block in a 32 by 16 picture: the edge pixels replicate, so only the
    // inner side (x = 15) is an edge; depth 5 starts 4 steps in from it.
    const w = 32;
    const m = new Uint8Array(w * 16);
    for (let y = 0; y < 16; y++) m.fill(1, y * w + 16, y * w + 32);
    const d = deepPixels(m, w, 16, 5);
    expect(d[8 * w + 19]).toBe(0);
    expect(d[8 * w + 20]).toBe(1);
  });

  it("places the same wildflower clumps as px", () => {
    expect(GRASS_DECOR_STAMPS).toEqual(Object.keys(rules.decor.grass.stamps));
    const got = grassDecor(W, H, grass, "farm", SIZES).map((d) => [
      d.stamp,
      d.x,
      d.y,
      d.flip,
    ]);
    expect(got).toEqual([
      [4, 17, 13, true],
      [2, 55, 20, false],
      [0, 65, 7, false],
      [2, 89, 19, true],
      [1, 130, 11, false],
      [0, 217, 8, true],
      [2, 263, 22, true],
      [1, 294, 4, true],
      [1, 52, 54, false],
      [0, 196, 51, true],
      [3, 272, 31, false],
      [2, 288, 37, false],
      [0, 5, 80, true],
      [2, 28, 56, true],
      [0, 194, 77, true],
      [0, 201, 56, false],
      [0, 19, 107, false],
      [2, 43, 94, true],
      [0, 127, 108, true],
      [1, 253, 96, false],
      [1, 307, 92, true],
      [0, 53, 123, true],
      [5, 57, 122, false],
      [4, 225, 124, false],
      [1, 267, 124, true],
      [5, 34, 158, true],
      [3, 83, 162, false],
      [0, 120, 167, false],
      [0, 161, 167, false],
      [2, 223, 149, false],
      [2, 230, 164, false],
      [3, 79, 187, true],
      [1, 104, 177, false],
      [3, 164, 178, true],
      [4, 234, 170, true],
      [2, 14, 216, true],
      [2, 34, 218, false],
      [1, 63, 201, false],
      [2, 133, 205, true],
      [0, 245, 216, true],
    ]);
  });
});
