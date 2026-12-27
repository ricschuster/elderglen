import { describe, expect, it } from "vitest";
import {
  bunchLitter,
  CLUMP_MAX,
  edgeDistance,
  type LitterGrid,
  type LitterItem,
} from "../src/core/litterbunch";
import { seeded } from "../src/core/rng";
import farm from "../src/content/maps/farm.json";
import { FarmMap, type TiledMapJson } from "../src/core/map";
import { treeTiles } from "../src/core/trees";

const W = 40;
const H = 30;

/**
 * A test field: a wall along the top, a path down column 20 (forbidden), an earth
 * patch at (4..9, 6..11), a pond at (30..34, 4..7) and open grass in the south half.
 */
function field(): LitterGrid {
  const feature = new Uint8Array(W * H);
  const forbidden = new Uint8Array(W * H);
  const set = (x: number, y: number, ban: boolean) => {
    feature[y * W + x] = 1;
    if (ban) forbidden[y * W + x] = 1;
  };
  for (let x = 0; x < W; x++) set(x, 0, true);
  for (let y = 0; y < 14; y++) set(20, y, true);
  for (let y = 6; y < 12; y++) for (let x = 4; x < 10; x++) set(x, y, false);
  for (let y = 4; y < 8; y++) for (let x = 30; x < 35; x++) set(x, y, true);
  return { width: W, height: H, feature, forbidden };
}

function scatter(n: number, seed: number): LitterItem[] {
  const r = seeded(seed);
  const kinds = ["twig", "weed", "stone"];
  const seen = new Set<number>();
  const out: LitterItem[] = [];
  while (out.length < n) {
    const x = Math.floor(r() * W);
    const y = Math.floor(r() * H);
    if (seen.has(y * W + x)) continue;
    seen.add(y * W + x);
    out.push({ x, y, kind: kinds[out.length % 3] as string });
  }
  return out;
}

const count = (items: LitterItem[]) =>
  items.reduce<Record<string, number>>(
    (c, t) => ({ ...c, [t.kind]: (c[t.kind] ?? 0) + 1 }),
    {},
  );

describe("litter bunched at edges (note 125 step 5a)", () => {
  const grid = field();
  const dist = edgeDistance(grid);
  const items = scatter(60, 7);
  const out = bunchLitter(grid, items, 125);

  it("is the same for the same seed and differs for another", () => {
    expect(bunchLitter(grid, items, 125)).toEqual(out);
    expect(bunchLitter(grid, items, 126)).not.toEqual(out);
  });

  it("keeps the count of each kind, one piece a tile", () => {
    expect(out).toHaveLength(items.length);
    expect(count(out)).toEqual(count(items));
    expect(new Set(out.map((t) => t.y * W + t.x)).size).toBe(out.length);
  });

  it("puts nothing on a forbidden tile or a feature", () => {
    for (const t of out) {
      expect(grid.forbidden[t.y * W + t.x]).toBe(0);
      expect(dist[t.y * W + t.x]).toBeGreaterThan(0);
    }
  });

  it("puts nearly every piece in the edge band, most on edge tiles", () => {
    const share = (d: number) =>
      out.filter((t) => (dist[t.y * W + t.x] as number) <= d).length /
      out.length;
    // Edge tiles touch a feature; a clump keeps to its edge tile level while any is free
    // (K3a), so nearly every piece touches an edge.
    expect(share(2)).toBeGreaterThan(0.95);
    expect(share(1)).toBeGreaterThan(0.9);
  });

  it("leaves the open grass in the south at rest", () => {
    const rest = out.filter((t) => t.y >= 18 && t.x >= 3 && t.x < W - 3);
    expect(scatter(60, 7).filter((t) => t.y >= 18).length).toBeGreaterThan(10);
    expect(rest).toEqual([]);
  });

  it("gathers pieces into small clumps", () => {
    const near = (a: LitterItem, b: LitterItem) =>
      a !== b && Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y)) <= 1;
    const alone = out.filter((t) => !out.some((u) => near(t, u))).length;
    expect(alone / out.length).toBeLessThan(0.2);
    // No run of touching pieces much longer than a clump (calm stretches between).
    const seen = new Set<LitterItem>();
    let biggest = 0;
    for (const t of out) {
      if (seen.has(t)) continue;
      const group = [t];
      seen.add(t);
      for (let k = 0; k < group.length; k++)
        for (const u of out)
          if (!seen.has(u) && near(group[k] as LitterItem, u)) {
            seen.add(u);
            group.push(u);
          }
      biggest = Math.max(biggest, group.length);
    }
    expect(biggest).toBeLessThanOrEqual(CLUMP_MAX * 4);
  });

  it("keeps every piece when the edges run out, next best tiles after", () => {
    const many = scatter(400, 3);
    const full = bunchLitter(grid, many, 1);
    expect(count(full)).toEqual(count(many));
    expect(new Set(full.map((t) => t.y * W + t.x)).size).toBe(full.length);
    for (const t of full) expect(grid.forbidden[t.y * W + t.x]).toBe(0);
  });

  it("leaves reserved ground as it was: its pieces stay, none move in", () => {
    const keep = new Uint8Array(W * H);
    for (let y = 1; y < 4; y++)
      for (let x = 0; x < 12; x++) keep[y * W + x] = 1;
    const kept = { ...grid, keep };
    const inKeep = (t: LitterItem) => keep[t.y * W + t.x] === 1;
    const before = items.filter(inKeep);
    const after = bunchLitter(kept, items, 125);
    expect(after.filter(inKeep)).toEqual(before);
  });
});

describe("the default farm's litter sits at edges (note 125 K3a)", () => {
  const map = FarmMap.fromTiled(farm as unknown as TiledMapJson);
  const { width: w, height: h } = map;
  const earth = (farm.layers.find((l) => l.name === "ground")!.data ??
    []) as number[];
  // The edge classes named by key frame 1: path and field earth (and the brick patch),
  // water (the pond rim), walls and the cottage footprint (blocked ground), trees.
  const feature = new Uint8Array(w * h);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const e = earth[y * w + x];
      if (
        map.isBlocked(x, y) ||
        map.isWater(x, y) ||
        map.isPath(x, y) ||
        e === 5 ||
        e === 2
      )
        feature[y * w + x] = 1;
    }
  for (const t of map.trees)
    for (const p of treeTiles(t)) feature[p.y * w + p.x] = 1;
  const within = (x: number, y: number, d: number) => {
    for (let dy = -d; dy <= d; dy++)
      for (let dx = -d; dx <= d; dx++) {
        const nx = x + dx;
        const ny = y + dy;
        if (nx >= 0 && ny >= 0 && nx < w && ny < h && feature[ny * w + nx])
          return true;
      }
    return false;
  };
  const pieces = [
    ...map.litter.weeds,
    ...map.litter.twigs,
    ...map.rocks.filter((r) => !r.boulder),
  ];

  // 300, 450 and 339, less the seven pieces that shut the short way to the house (note 148).
  it("keeps the counts of weeds, twigs and small stones", () => {
    expect(map.litter.weeds).toHaveLength(299);
    expect(map.litter.twigs).toHaveLength(447);
    expect(map.rocks.filter((r) => !r.boulder)).toHaveLength(336);
  });

  it("puts over 90 percent of it within 2 tiles of an edge, and most touching one", () => {
    const near = (d: number) =>
      pieces.filter((p) => within(p.x, p.y, d)).length / pieces.length;
    expect(near(2)).toBeGreaterThan(0.9);
    expect(near(1)).toBeGreaterThan(0.9);
  });
});
