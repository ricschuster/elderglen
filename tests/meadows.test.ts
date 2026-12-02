import { describe, expect, it } from "vitest";
import {
  grassDecor,
  grassZones,
  ZONE_SHADE,
  ZONE_SUNLIT,
} from "../src/core/grasstones";
import {
  MEADOW,
  meadowDecor,
  meadowDensity,
  meadowPatches,
  softenSunlit,
  type MeadowMap,
} from "../src/core/meadows";
import farmJson from "../src/content/maps/farm.json";

// The flower stamps' sizes in the rules' order (as in grasstones.test.ts).
const SIZES = [
  [8, 6],
  [7, 6],
  [7, 6],
  [6, 6],
  [8, 7],
  [5, 4],
].map(([width, height]) => ({ width: width!, height: height! }));

/** The farm as the painter reads it (`meadowMapOf` in `art-terrain.ts`). */
function farmMeadowMap(): MeadowMap {
  const { width, height } = farmJson;
  const layer = (name: string) =>
    farmJson.layers.find((l) => l.name === name)! as {
      data?: number[];
      objects?: { type?: string; x: number; y: number }[];
    };
  const ground = layer("ground").data!;
  const objects = layer("objects").data!;
  const soil = layer("soil").data!;
  const at = (d: number[], x: number, y: number) =>
    x < 0 || y < 0 || x >= width || y >= height ? 0 : d[y * width + x]!;
  return {
    width,
    height,
    grass: (x, y) => [1, 2].includes(at(ground, x, y)) && !at(objects, x, y),
    edge: (x, y) => [6, 7].includes(at(objects, x, y)),
    water: (x, y) => at(ground, x, y) === 4,
    trees: layer("markers")
      .objects!.filter((o) => o.type === "tree")
      .map((o) => ({ x: Math.floor(o.x / 16), y: Math.floor(o.y / 16) })),
    farmland: (x, y) => at(soil, x, y) !== 0,
  };
}

describe("meadows and lawns (note 119 step 11.6)", () => {
  const map = farmMeadowMap();
  const patches = meadowPatches(map, "farm");
  const density = meadowDensity(map, patches, "farm");

  it("seeds the same patches every time", () => {
    expect(meadowPatches(map, "farm")).toEqual(patches);
    expect(meadowPatches(map, "town")).not.toEqual(patches);
  });

  it("puts most patches by the edges, the ponds and the trees, a few in open grass", () => {
    const count = (k: string) => patches.filter((p) => p.kind === k).length;
    expect(patches.length).toBeGreaterThanOrEqual(12);
    expect(count("edge")).toBeGreaterThanOrEqual(count("open") * 2);
    expect(count("pond")).toBeGreaterThanOrEqual(2);
    expect(count("tree")).toBeGreaterThanOrEqual(2);
    expect(count("open")).toBeGreaterThanOrEqual(1);
    for (const p of patches) expect(map.grass(p.x, p.y)).toBe(true);
  });

  it("is denser towards a patch's middle and empty off the grass", () => {
    for (let y = 0; y < map.height; y++)
      for (let x = 0; x < map.width; x++)
        if (!map.grass(x, y)) expect(density[y * map.width + x]).toBe(0);
    for (const p of patches) {
      const mid = density[p.y * map.width + p.x]!;
      expect(mid).toBeGreaterThan(0.5 * MEADOW.farmland);
      // Two tiles out is thinner than the middle, whichever way.
      for (const [dx, dy] of [
        [2, 0],
        [-2, 0],
        [0, 2],
        [0, -2],
      ]) {
        const v = density[(p.y + dy!) * map.width + p.x + dx!] ?? 0;
        expect(v).toBeLessThanOrEqual(mid + 0.15);
      }
    }
    // Meadows cover a part of the grass, not all of it.
    let grass = 0;
    let meadow = 0;
    for (let y = 0; y < map.height; y++)
      for (let x = 0; x < map.width; x++) {
        if (!map.grass(x, y)) continue;
        grass++;
        if (density[y * map.width + x]! > 0) meadow++;
      }
    expect(meadow / grass).toBeGreaterThan(0.1);
    expect(meadow / grass).toBeLessThan(0.35);
  });

  it("gathers the flowers into the meadows, with a rare stray outside", () => {
    const decor = meadowDecor(map, "farm", SIZES, density);
    expect(meadowDecor(map, "farm", SIZES, density)).toEqual(decor);
    const inside = (d: (typeof decor)[number]) => {
      const s = SIZES[d.stamp]!;
      const tx = Math.floor((d.x + s.width / 2) / 16);
      const ty = Math.floor((d.y + s.height / 2) / 16);
      return density[ty * map.width + tx]! > 0;
    };
    const strays = decor.filter((d) => !inside(d)).length;
    const px = grassDecor(map.width, map.height, map.grass, "farm", SIZES);
    expect(strays).toBeGreaterThan(0);
    expect(strays).toBeLessThan(px.length * 0.12);
    expect(decor.length - strays).toBeGreaterThan(px.length * 0.4);
    // On grass, inside the map, drawn top to bottom.
    for (let i = 0; i < decor.length; i++) {
      const d = decor[i]!;
      const s = SIZES[d.stamp]!;
      expect(map.grass(Math.floor(d.x / 16), Math.floor(d.y / 16))).toBe(true);
      expect(
        map.grass(
          Math.floor((d.x + s.width - 1) / 16),
          Math.floor((d.y + s.height - 1) / 16),
        ),
      ).toBe(true);
      if (i) expect(d.y).toBeGreaterThanOrEqual(decor[i - 1]!.y);
    }
  });

  it("denser in a patch's middle than at its rim", () => {
    const decor = meadowDecor(map, "farm", SIZES, density);
    let mid = 0;
    let midTiles = 0;
    let rim = 0;
    let rimTiles = 0;
    const per = new Map<number, number>();
    for (const d of decor) {
      const s = SIZES[d.stamp]!;
      const t =
        Math.floor((d.y + s.height / 2) / 16) * map.width +
        Math.floor((d.x + s.width / 2) / 16);
      per.set(t, (per.get(t) ?? 0) + 1);
    }
    density.forEach((v, t) => {
      if (v > 0.5) {
        mid += per.get(t) ?? 0;
        midTiles++;
      } else if (v > 0) {
        rim += per.get(t) ?? 0;
        rimTiles++;
      }
    });
    expect(mid / midTiles).toBeGreaterThan((rim / rimTiles) * 1.3);
  });

  it("softens the sunlit lawns and keeps the shade as px draws it", () => {
    const W = 20;
    const H = 14;
    const grass = () => true;
    const zones = grassZones(W, H, grass, "farm");
    const soft = softenSunlit(zones, W, H, grass, "farm");
    let sun = 0;
    let kept = 0;
    for (let i = 0; i < zones.length; i++) {
      if (zones[i] === ZONE_SHADE) expect(soft[i]).toBe(ZONE_SHADE);
      if (soft[i] === ZONE_SUNLIT) expect(zones[i]).toBe(ZONE_SUNLIT);
      if (zones[i] === ZONE_SUNLIT) sun++;
      if (soft[i] === ZONE_SUNLIT) kept++;
    }
    expect(sun).toBeGreaterThan(0);
    expect(kept / sun).toBeGreaterThan(MEADOW.sunlitKeep - 0.15);
    expect(kept / sun).toBeLessThan(MEADOW.sunlitKeep + 0.15);
  });
});
