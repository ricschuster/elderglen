import { describe, expect, it } from "vitest";
import {
  cellPixels,
  GRASS_DECOR_STAMPS,
  grassDecor,
  grassZones,
  ZONE_NONE,
  ZONE_SHADE,
  ZONE_SUNLIT,
} from "../src/core/grasstones";
import {
  MEADOW,
  MEADOW_FLOWERS,
  MEADOW_TUFTS,
  meadowDecor,
  meadowDensity,
  meadowPatches,
  meadowTufts,
  meadowZones,
  softenSunlit,
  ZONE_MEADOW,
  tuftLift,
  type MeadowMap,
} from "../src/core/meadows";
import { edgeDistance } from "../src/core/litterbunch";
import farmJson from "../src/content/maps/farm.json";
import meadowSheet from "../art/ground/ground-meadow-spring.json";

// The flower stamps' sizes in the rules' order (as in grasstones.test.ts).
const SIZES = [
  [8, 6],
  [7, 6],
  [7, 6],
  [6, 6],
  [8, 7],
  [5, 4],
].map(([width, height]) => ({ width: width!, height: height! }));

/** A meadow stamp's size from the exported sheet's name file (step 12.1). */
const sheetSize = (f: string) => {
  const sizes = meadowSheet.sizes as Record<string, number[]>;
  const [width, height] =
    sizes["ground-meadow-spring-" + f.replace(".png", "")]!;
  return { width: width!, height: height! };
};
/** All the meadow flowers' sizes, in `MEADOW_FLOWERS` order: the rules' six, then the new. */
const FLOWER_SIZES = [
  ...SIZES,
  ...MEADOW_FLOWERS.slice(SIZES.length).map(sheetSize),
];
const TUFT_SIZES = MEADOW_TUFTS.map(sheetSize);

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

  it("keeps stray clumps within 2 tiles of an edge, patches unchanged", () => {
    const decor = meadowDecor(map, "farm", SIZES, density);
    const feature = new Uint8Array(map.width * map.height);
    for (let y = 0; y < map.height; y++)
      for (let x = 0; x < map.width; x++)
        if (!map.grass(x, y) || map.farmland?.(x, y))
          feature[y * map.width + x] = 1;
    const dist = edgeDistance({
      width: map.width,
      height: map.height,
      feature,
      forbidden: new Uint8Array(map.width * map.height),
    });
    const tile = (d: (typeof decor)[number]) => {
      const s = SIZES[d.stamp]!;
      return (
        Math.floor((d.y + s.height / 2) / 16) * map.width +
        Math.floor((d.x + s.width / 2) / 16)
      );
    };
    const strays = decor.filter((d) => !(density[tile(d)]! > 0));
    expect(strays.length).toBeGreaterThan(0);
    for (const d of strays) expect(dist[tile(d)]!).toBeLessThanOrEqual(2);
    // px's clumps inside a patch are all kept.
    const px = grassDecor(map.width, map.height, map.grass, "farm", SIZES);
    const kept = new Set(decor.map((d) => `${d.x},${d.y},${d.stamp}`));
    for (const d of px)
      if (density[tile(d)]! > 0)
        expect(kept.has(`${d.x},${d.y},${d.stamp}`)).toBe(true);
    expect(meadowDecor(map, "farm", SIZES, density)).toEqual(decor);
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

describe("meadows, second pass (note 119 step 12.1)", () => {
  const map = farmMeadowMap();
  const patches = meadowPatches(map, "farm");
  const density = meadowDensity(map, patches, "farm");
  const W = map.width * 16;
  const tileOf = (x: number, y: number) =>
    Math.floor(y / 16) * map.width + Math.floor(x / 16);

  it("has more kinds of flower than px's six, the six first in the rules' order", () => {
    expect(MEADOW_FLOWERS.slice(0, GRASS_DECOR_STAMPS.length)).toEqual([
      ...GRASS_DECOR_STAMPS,
    ]);
    expect(MEADOW_FLOWERS.length).toBeGreaterThan(GRASS_DECOR_STAMPS.length);
    expect(MEADOW_TUFTS.length).toBeGreaterThanOrEqual(3);
    // The new stamps vary in size.
    const areas = new Set(FLOWER_SIZES.map((s) => s.width * s.height));
    expect(areas.size).toBeGreaterThanOrEqual(6);
  });

  it("the meadow clumps use the new flowers too, and px's clumps only the six", () => {
    const decor = meadowDecor(map, "farm", FLOWER_SIZES, density);
    const used = new Set(decor.map((d) => d.stamp));
    expect(used.size).toBe(MEADOW_FLOWERS.length);
    const px = grassDecor(map.width, map.height, map.grass, "farm", SIZES);
    for (const d of px) expect(d.stamp).toBeLessThan(SIZES.length);
  });

  it(
    "gives a patch a ground tone of its own: solid in the middle, ragged at the rim, none outside",
    {
      timeout: 20000,
    },
    () => {
      const zones = softenSunlit(
        grassZones(map.width, map.height, map.grass, "farm"),
        map.width,
        map.height,
        map.grass,
        "farm",
      );
      const toned = meadowZones(zones, map, density, "farm");
      expect(meadowZones(zones, map, density, "farm")).toEqual(toned);
      const on = cellPixels(map.width, map.height, map.grass);
      const near = density.map((_, t) => {
        const tx = t % map.width;
        const ty = (t - tx) / map.width;
        for (let dy = -1; dy <= 1; dy++)
          for (let dx = -1; dx <= 1; dx++) {
            const x = tx + dx;
            const y = ty + dy;
            if (x < 0 || y < 0 || x >= map.width || y >= map.height) continue;
            if (density[y * map.width + x]! > 0) return 1;
          }
        return 0;
      });
      const mid = [0, 0];
      const rim = [0, 0];
      let offGrass = 0;
      let farOff = 0;
      let changed = 0;
      for (let i = 0; i < toned.length; i++) {
        const x = i % W;
        const y = (i - x) / W;
        const t = tileOf(x, y);
        if (toned[i] === ZONE_MEADOW) {
          if (!on[i]) offGrass++;
          if (!near[t]) farOff++;
        } else if (toned[i] !== zones[i]) changed++;
        if (!on[i]) continue;
        const d = density[t]!;
        const bucket = d > 0.6 ? mid : d > 0 && d < 0.2 ? rim : undefined;
        if (!bucket) continue;
        bucket[1]!++;
        if (toned[i] === ZONE_MEADOW) bucket[0]!++;
      }
      // Only on grass near a patch; every other pixel keeps px's zone.
      expect([offGrass, farOff, changed]).toEqual([0, 0, 0]);
      expect(mid[0]! / mid[1]!).toBeGreaterThan(0.9);
      expect(rim[0]! / rim[1]!).toBeLessThan(0.75);
      expect(rim[0]! / rim[1]!).toBeGreaterThan(0.1);
      expect(toned.includes(ZONE_NONE)).toBe(true);
    },
  );

  it("grows taller tufts inside the patches, denser in the middle", () => {
    const tufts = meadowTufts(map, "farm", TUFT_SIZES, density);
    expect(meadowTufts(map, "farm", TUFT_SIZES, density)).toEqual(tufts);
    expect(meadowTufts(map, "farm", [], density)).toEqual([]);
    expect(tufts.length).toBeGreaterThan(300);
    const per = new Map<number, number>();
    for (let i = 0; i < tufts.length; i++) {
      const p = tufts[i]!;
      const s = TUFT_SIZES[p.stamp]!;
      const t = tileOf(p.x + s.width / 2, p.y + s.height / 2);
      expect(density[t]).toBeGreaterThan(0);
      expect(map.grass(Math.floor(p.x / 16), Math.floor(p.y / 16))).toBe(true);
      expect(
        map.grass(
          Math.floor((p.x + s.width - 1) / 16),
          Math.floor((p.y + s.height - 1) / 16),
        ),
      ).toBe(true);
      if (i) expect(p.y).toBeGreaterThanOrEqual(tufts[i - 1]!.y);
      per.set(t, (per.get(t) ?? 0) + 1);
    }
    let mid = 0;
    let midTiles = 0;
    let rim = 0;
    let rimTiles = 0;
    density.forEach((v, t) => {
      if (v > 0.5) {
        mid += per.get(t) ?? 0;
        midTiles++;
      } else if (v > 0) {
        rim += per.get(t) ?? 0;
        rimTiles++;
      }
    });
    expect(mid / midTiles).toBeGreaterThan((rim / rimTiles) * 1.5);
  });
});

it("a taller summer tuft lifts by the rows it grew, never down", () => {
  expect(tuftLift(6, 10)).toBe(4);
  expect(tuftLift(6, 6)).toBe(0);
});
