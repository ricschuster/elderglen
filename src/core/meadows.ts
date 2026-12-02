/**
 * Meadow patches and softer lawns (note 119 step 11.6): a game layer over the px port in
 * `grasstones.ts`, which stays as px draws it (its tests pin it to px).
 *
 * - **Meadows:** irregular patches seeded from the map (its edges, its ponds and its
 *   trees, a few in open grass), denser towards their middle. `meadowDecor` keeps px's
 *   wildflower clumps inside the patches, a rare stray outside, and adds clumps of its own
 *   inside, more towards each patch's middle.
 * - **Lawns:** `softenSunlit` keeps only a clumped share of px's sunlit pixels, so a sunlit
 *   patch is a part step up and reads less pale at zoom 1.
 *
 * Look only. Free of Phaser and the DOM; the same map gives the same meadows every run.
 */
import { stringSalt, variantHash } from "./dualgrid";
import {
  cellPixels,
  deepPixels,
  grassDecor,
  mixMask,
  ZONE_NONE,
  ZONE_SUNLIT,
  type HasCell,
  type PlacedDecor,
} from "./grasstones";
import { seeded } from "./rng";
import decorRules from "../../art-source/terrain/dualgrid-rules.json";

/** Pixels to a tile edge. */
const CELL = 16;

/** What the meadows are seeded from: the map's grass and what lies round it. */
export interface MeadowMap {
  width: number;
  height: number;
  /** Grass cells: the only cells a meadow covers. */
  grass: HasCell;
  /** Cells that make a farm edge: the edge woods, walls and the cliff. Off the map counts too. */
  edge: HasCell;
  water: HasCell;
  /** Tree cells (trunk tiles). */
  trees: readonly { x: number; y: number }[];
  /** Farmland (the tillable flag): a meadow thins there, so most of it sits off the field. */
  farmland?: HasCell;
}

export type MeadowKind = "edge" | "pond" | "tree" | "open";

/** One patch: its middle and its mean radius, in tiles. */
export interface MeadowPatch {
  kind: MeadowKind;
  x: number;
  y: number;
  r: number;
}

/** Grass tiles per patch, and the share of patches of each kind. */
export const MEADOW = {
  tilesPerPatch: 210,
  shares: { edge: 0.4, pond: 0.2, tree: 0.27, open: 0.13 },
  minRadius: 3,
  maxRadius: 5.5,
  /** How far an edge, a pond or a tree reaches, in tiles (Chebyshev). */
  near: { edge: 2, pond: 2, tree: 1 },
  /** How much the outline bends: the radius times 1 - bend .. 1 + bend by noise. */
  bend: 0.3,
  /** Density kept on farmland. */
  farmland: 0.6,
  /** A px clump outside every patch is kept with this chance: the rare stray flower. */
  stray: 0.06,
  /** The meadow's own clumps: a square grid of this many pixels, kept by density times `chance`. */
  spacing: 8,
  chance: 1.5,
  /** Pixels two clumps may overlap by, so the middle of a patch fills in. */
  overlap: 2,
  /** Share of px's sunlit pixels a lawn keeps. */
  sunlitKeep: 0.45,
} as const;

/** Which kind a grass cell is a candidate for: the first that fits, open last. */
function kindOf(map: MeadowMap, x: number, y: number, trees: Set<number>) {
  const { width, height } = map;
  const near = (r: number, hit: (x: number, y: number) => boolean) => {
    for (let dy = -r; dy <= r; dy++)
      for (let dx = -r; dx <= r; dx++) if (hit(x + dx, y + dy)) return true;
    return false;
  };
  const off = (a: number, b: number) =>
    a < 0 || b < 0 || a >= width || b >= height;
  if (near(MEADOW.near.edge, (a, b) => off(a, b) || map.edge(a, b)))
    return "edge";
  if (near(MEADOW.near.pond, (a, b) => !off(a, b) && map.water(a, b)))
    return "pond";
  if (near(MEADOW.near.tree, (a, b) => trees.has(b * width + a))) return "tree";
  return "open";
}

/**
 * The meadow patches of a map: a count by its grass area, split between the kinds by
 * `MEADOW.shares`, each a grass cell of that kind picked by the seeded generator, kept
 * apart from the others (no two overlap by more than a little). Open grass patches go on
 * cells off the farmland when there are any.
 */
export function meadowPatches(map: MeadowMap, seed: string): MeadowPatch[] {
  const { width, height } = map;
  const trees = new Set(map.trees.map((t) => t.y * width + t.x));
  const cands: Record<MeadowKind, [number, number][]> = {
    edge: [],
    pond: [],
    tree: [],
    open: [],
  };
  let grassCount = 0;
  for (let y = 0; y < height; y++)
    for (let x = 0; x < width; x++) {
      if (!map.grass(x, y)) continue;
      grassCount++;
      const kind = kindOf(map, x, y, trees);
      if (kind === "open" && map.farmland?.(x, y)) continue;
      cands[kind].push([x, y]);
    }
  if (!cands.open.length)
    for (let y = 0; y < height; y++)
      for (let x = 0; x < width; x++)
        if (map.grass(x, y) && kindOf(map, x, y, trees) === "open")
          cands.open.push([x, y]);
  const total = Math.max(1, Math.round(grassCount / MEADOW.tilesPerPatch));
  const rand = seeded(stringSalt(`${seed}:meadows`));
  const out: MeadowPatch[] = [];
  const kinds: MeadowKind[] = ["pond", "tree", "open", "edge"];
  let left = total;
  kinds.forEach((kind, k) => {
    const want =
      k === kinds.length - 1
        ? left
        : Math.min(left, Math.round(total * MEADOW.shares[kind]));
    left -= want;
    const list = cands[kind];
    for (let got = 0, tries = 0; got < want && tries < 400; tries++) {
      if (!list.length) break;
      const [x, y] = list[Math.floor(rand() * list.length)]!;
      const r =
        MEADOW.minRadius + rand() * (MEADOW.maxRadius - MEADOW.minRadius);
      const clash = out.some(
        (p) => Math.hypot(p.x - x, p.y - y) < (p.r + r) * 0.9,
      );
      if (clash) continue;
      out.push({ kind, x, y, r });
      got++;
    }
  });
  return out;
}

/** Smooth value noise at a tile, 0..1, on a lattice of `size` tiles. */
function tileNoise(x: number, y: number, size: number, salt: number): number {
  const u = x / size;
  const v = y / size;
  const ix = Math.floor(u);
  const iy = Math.floor(v);
  const s = (t: number) => t * t * (3 - 2 * t);
  const tx = s(u - ix);
  const ty = s(v - iy);
  const h = (a: number, b: number) => variantHash(a, b, salt) / 0xffffffff;
  const top = h(ix, iy) * (1 - tx) + h(ix + 1, iy) * tx;
  const bot = h(ix, iy + 1) * (1 - tx) + h(ix + 1, iy + 1) * tx;
  return top * (1 - ty) + bot * ty;
}

/**
 * The meadow density of every tile, 0..1, row major: per patch 1 at its middle falling
 * off straight to 0 at its rim, the rim bent in and out by noise so the patch is
 * irregular, the most of any patch; 0 off the grass, thinned on farmland.
 */
export function meadowDensity(
  map: MeadowMap,
  patches: readonly MeadowPatch[],
  seed: string,
): Float32Array {
  const { width, height } = map;
  const out = new Float32Array(width * height);
  const salt = stringSalt(`${seed}:meadow-rim`);
  for (let y = 0; y < height; y++)
    for (let x = 0; x < width; x++) {
      if (!map.grass(x, y)) continue;
      const bent =
        1 +
        MEADOW.bend *
          (2 *
            (0.7 * tileNoise(x, y, 3, salt) +
              0.3 * tileNoise(x, y, 1.5, salt + 7)) -
            1);
      let d = 0;
      for (const p of patches) {
        const t = Math.hypot(p.x - x, p.y - y) / (p.r * bent);
        if (t < 1) d = Math.max(d, 1 - t);
      }
      if (d && map.farmland?.(x, y)) d *= MEADOW.farmland;
      out[y * width + x] = d;
    }
  return out;
}

/** The density under a clump: the tile under its middle. */
function densityAt(
  density: Float32Array,
  width: number,
  d: PlacedDecor,
  size: { width: number; height: number },
): number {
  const tx = Math.floor((d.x + size.width / 2) / CELL);
  const ty = Math.floor((d.y + size.height / 2) / CELL);
  return density[ty * width + tx] ?? 0;
}

/**
 * The wildflower clumps with meadows: px's clumps (`grassDecor`) kept inside a patch, and
 * outside one only with the `stray` chance; then the meadow's own clumps, one per
 * `spacing` square kept with `chance` times the density, at most 1 (so more towards the middle),
 * picked and placed as px picks (weights, flip, offset by the hash, salt map id +
 * ':meadow'), at least px's `min_depth` inside the grass and overlapping another clump by at most
 * `overlap` pixels.
 * Sorted top to bottom, the draw order.
 */
export function meadowDecor(
  map: MeadowMap,
  mapId: string,
  sizes: readonly { width: number; height: number }[],
  density: Float32Array,
): PlacedDecor[] {
  const { width, height, grass } = map;
  const spec = decorRules.decor.grass;
  const strays = stringSalt(`${mapId}:meadow:stray`);
  const placed: PlacedDecor[] = [];
  for (const d of grassDecor(width, height, grass, mapId, sizes)) {
    const inPatch = densityAt(density, width, d, sizes[d.stamp]!) > 0;
    const keep =
      inPatch || variantHash(d.x, d.y, strays) / 0xffffffff < MEADOW.stray;
    if (keep) placed.push(d);
  }
  const w = width * CELL;
  const h = height * CELL;
  const deep = deepPixels(
    cellPixels(width, height, grass),
    w,
    h,
    spec.min_depth,
  );
  const weights = Object.values(spec.stamps);
  const sum = weights.reduce((a, b) => a + b, 0);
  let acc = 0;
  const cum = weights.map((wt) => (acc += wt) / sum);
  const touches = (
    x: number,
    y: number,
    s: { width: number; height: number },
  ) =>
    placed.some((o) => {
      const os = sizes[o.stamp]!;
      return (
        x + MEADOW.overlap < o.x + os.width &&
        o.x + MEADOW.overlap < x + s.width &&
        y + MEADOW.overlap < o.y + os.height &&
        o.y + MEADOW.overlap < y + s.height
      );
    });
  const salt = stringSalt(`${mapId}:meadow`);
  const sp = MEADOW.spacing;
  for (let gy = 0; gy < Math.ceil(h / sp); gy++)
    for (let gx = 0; gx < Math.ceil(w / sp); gx++) {
      const hv = variantHash(gx, gy, salt);
      const r = ((hv >>> 8) & 0xff) / 256;
      let stamp = cum.findIndex((c) => c > r);
      if (stamp < 0) stamp = cum.length - 1;
      const size = sizes[stamp]!;
      const x0 = gx * sp + Math.floor((((hv >>> 16) & 0xff) * sp) / 256);
      const y0 = gy * sp + Math.floor((((hv >>> 24) & 0x7f) * sp) / 128);
      if (x0 + size.width > w || y0 + size.height > h) continue;
      const d = densityAt(
        density,
        width,
        { stamp, x: x0, y: y0, flip: false },
        size,
      );
      if ((hv & 0xff) / 255 >= Math.min(1, MEADOW.chance * d)) continue;
      let ok = true;
      for (let y = y0; y < y0 + size.height && ok; y++)
        for (let x = x0; x < x0 + size.width && ok; x++)
          ok = deep[y * w + x] === 1;
      if (!ok || touches(x0, y0, size)) continue;
      placed.push({ stamp, x: x0, y: y0, flip: spec.flip && hv >>> 31 === 1 });
    }
  return placed.sort((a, b) => a.y - b.y || a.x - b.x);
}

/**
 * Softer lawns: px's zones with only a clumped `keep` share of the sunlit pixels left
 * (the mix pattern, seeded by map id + ':lawn'), the rest back to no zone. A part step
 * up, as the shade is a part step down. Returns a new array.
 */
export function softenSunlit(
  zones: Uint8Array,
  width: number,
  height: number,
  grass: HasCell,
  mapId: string,
  keep: number = MEADOW.sunlitKeep,
): Uint8Array {
  const on = cellPixels(width, height, grass);
  const mix = mixMask(width, height, `${mapId}:lawn`, on, keep);
  const out = zones.slice();
  for (let i = 0; i < out.length; i++)
    if (out[i] === ZONE_SUNLIT && !mix[i]) out[i] = ZONE_NONE;
  return out;
}
