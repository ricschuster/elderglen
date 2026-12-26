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
 * - **Second pass (step 12.1):** a patch has a ground tone of its own (`meadowZones`, the
 *   zone `ZONE_MEADOW`), taller grass tufts (`meadowTufts`) and more kinds of flower
 *   (`MEADOW_FLOWERS`, art-source/terrain/meadow-stamps.json), so it reads as a flowery
 *   patch at zoom 1 rather than speckle.
 *
 * Look only. Free of Phaser and the DOM; the same map gives the same meadows every run.
 */
import { stringSalt, variantHash } from "./dualgrid";
import { atOnce, type Work } from "./work";
import { isWildGround } from "./farmtypes";
import {
  cellPixels,
  deepBox,
  grassDecor,
  mixMaskWork,
  ZONE_NONE,
  ZONE_SUNLIT,
  type HasCell,
  type PlacedDecor,
} from "./grasstones";
import { edgeDistance } from "./litterbunch";
import { cellsKey, copyBytes, hashBytes, mapMemo } from "./mapcache";
import { seeded } from "./rng";
import decorRules from "../../art-source/terrain/dualgrid-rules.json";
import meadowStamps from "../../art-source/terrain/meadow-stamps.json";

/** Pixels to a tile edge. */
const CELL = 16;

/**
 * The flower stamps the meadow's own clumps pick from (file names, art-source/stamps/), in
 * the order of the sizes `meadowDecor` takes: the rules' six first (px's clumps index
 * them), then the meadows' own (step 12.1).
 */
export const MEADOW_FLOWERS: readonly string[] = Object.keys(
  meadowStamps.flowers,
);
/** The taller grass tufts (step 12.1), in the order of the sizes `meadowTufts` takes. */
export const MEADOW_TUFTS: readonly string[] = Object.keys(meadowStamps.tufts);

/** The meadow's own ground tone (step 12.1): a zone value after px's shade and sunlit. */
export const ZONE_MEADOW = 3;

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
  /**
   * Note 125 step 5b: a stray clump stays only within `strayReach` tiles of an edge (a tile
   * that is not open grass: path, wall, water, tree, building, field), kept with the chance
   * of its distance, 1 then 2. Open grass further out has none.
   */
  strayReach: 2,
  strayEdge: [0.1, 0.04],
  /** The meadow's own clumps: a square grid of this many pixels, kept by density times `chance`. */
  spacing: 8,
  chance: 1.5,
  /** Pixels two clumps may overlap by, so the middle of a patch fills in. */
  overlap: 2,
  /** Share of px's sunlit pixels a lawn keeps. */
  sunlitKeep: 0.45,
  /**
   * The ground tone (step 12.1): a grass pixel takes it when its density (between tile
   * middles) times `toneGain` beats a ragged noise, 0..1, so the middle is solid, the rim
   * ragged, and the patch has an outline rather than a thinning.
   */
  toneGain: 2.4,
  /** The tufts: a square grid of this many pixels, kept by density times `tuftChance`. */
  tuftSpacing: 5,
  tuftChance: 1.1,
  /** Pixels a tuft keeps inside the grass. */
  tuftDepth: 3,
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
export function* meadowDensityWork(
  map: MeadowMap,
  patches: readonly MeadowPatch[],
  seed: string,
): Work<Float32Array> {
  const { width, height } = map;
  const out = new Float32Array(width * height);
  const salt = stringSalt(`${seed}:meadow-rim`);
  for (let y = 0; y < height; y++) {
    if ((y & 3) === 0) yield;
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
  }
  return out;
}

export const meadowDensity = atOnce(meadowDensityWork);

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
 * picked and placed as px picks (the weights of `MEADOW_FLOWERS`, flip, offset by the
 * hash, salt map id + ':meadow'), at least px's `min_depth` inside the grass and overlapping another clump by at most
 * `overlap` pixels.
 * Sorted top to bottom, the draw order. `sizes` are the stamps' of `MEADOW_FLOWERS`.
 */
export function* meadowDecorWork(
  map: MeadowMap,
  mapId: string,
  sizes: readonly { width: number; height: number }[],
  density: Float32Array,
): Work<PlacedDecor[]> {
  return yield* decorMemo.work(placeKey(map, mapId, sizes, density), () =>
    computeMeadowDecor(map, mapId, sizes, density),
  );
}

export const meadowDecor = atOnce(meadowDecorWork);

/** What a placing step reads: the grass and farmland cells, the stamps' sizes, the density. */
function placeKey(
  map: MeadowMap,
  mapId: string,
  sizes: readonly { width: number; height: number }[],
  density: Float32Array,
): string {
  return [
    mapId,
    cellsKey(map.width, map.height, map.grass, map.farmland),
    sizes.map((s) => `${s.width}x${s.height}`).join(","),
    hashBytes(density),
  ].join("|");
}

const copyPlaced = (a: PlacedDecor[]): PlacedDecor[] =>
  a.map((d) => ({ ...d }));
const decorMemo = mapMemo<PlacedDecor[]>(4, copyPlaced);
const tuftMemo = mapMemo<PlacedDecor[]>(4, copyPlaced);
const softenMemo = mapMemo<Uint8Array>(2, copyBytes);
const toneMemo = mapMemo<Uint8Array>(2, copyBytes);

function* computeMeadowDecor(
  map: MeadowMap,
  mapId: string,
  sizes: readonly { width: number; height: number }[],
  density: Float32Array,
): Work<PlacedDecor[]> {
  const { width, height, grass } = map;
  const spec = decorRules.decor.grass;
  const strays = stringSalt(`${mapId}:meadow:stray`);
  const placed: PlacedDecor[] = [];
  // Tiles from the nearest non-grass tile, by the litter rule's own `edgeDistance`.
  const feature = new Uint8Array(width * height);
  for (let y = 0; y < height; y++)
    for (let x = 0; x < width; x++)
      if (!grass(x, y) || map.farmland?.(x, y)) feature[y * width + x] = 1;
  const edgeDist = edgeDistance({
    width,
    height,
    feature,
    forbidden: new Uint8Array(width * height),
  });
  for (const d of grassDecor(width, height, grass, mapId, sizes)) {
    const s = sizes[d.stamp]!;
    const inPatch = densityAt(density, width, d, s) > 0;
    const tx = Math.floor((d.x + s.width / 2) / CELL);
    const ty = Math.floor((d.y + s.height / 2) / CELL);
    const dist = Math.max(1, edgeDist[ty * width + tx] ?? 255);
    const chance =
      dist <= MEADOW.strayReach ? (MEADOW.strayEdge[dist - 1] ?? 0) : 0;
    const keep = inPatch || variantHash(d.x, d.y, strays) / 0xffffffff < chance;
    if (keep) placed.push(d);
  }
  const w = width * CELL;
  const h = height * CELL;
  const deep = deepBox(width, height, grass, spec.min_depth);
  // Only the stamps there are sizes for (the rules' six alone when the meadows' own are missing).
  const weights = Object.values(meadowStamps.flowers).slice(0, sizes.length);
  const sum = weights.reduce((a, b) => a + b, 0);
  let acc = 0;
  const cum = weights.map((wt) => (acc += wt) / sum);
  // The placed clumps by the bucket of their top left (note 128, MC3), so a new clump is
  // checked against the clumps near it, not all of them; the answer is the same.
  const B = 32;
  const cols = Math.ceil(w / B) + 1;
  const buckets = new Map<number, PlacedDecor[]>();
  const file = (d: PlacedDecor) => {
    const k =
      Math.floor(Math.max(0, d.y) / B) * cols +
      Math.floor(Math.max(0, d.x) / B);
    const list = buckets.get(k);
    if (list) list.push(d);
    else buckets.set(k, [d]);
  };
  placed.forEach(file);
  const reach =
    Math.max(0, ...sizes.map((s) => Math.max(s.width, s.height))) +
    Math.abs(MEADOW.overlap) +
    1;
  const touches = (
    x: number,
    y: number,
    s: { width: number; height: number },
  ) => {
    const bx0 = Math.floor(Math.max(0, x - reach) / B);
    const bx1 = Math.floor(Math.max(0, x + s.width + reach) / B);
    const by0 = Math.floor(Math.max(0, y - reach) / B);
    const by1 = Math.floor(Math.max(0, y + s.height + reach) / B);
    for (let by = by0; by <= by1; by++)
      for (let bx = Math.max(0, bx0); bx <= Math.min(cols - 1, bx1); bx++) {
        const list = buckets.get(by * cols + bx);
        if (!list) continue;
        for (const o of list) {
          const os = sizes[o.stamp]!;
          if (
            x + MEADOW.overlap < o.x + os.width &&
            o.x + MEADOW.overlap < x + s.width &&
            y + MEADOW.overlap < o.y + os.height &&
            o.y + MEADOW.overlap < y + s.height
          )
            return true;
        }
      }
    return false;
  };
  const salt = stringSalt(`${mapId}:meadow`);
  const sp = MEADOW.spacing;
  for (let gy = 0; gy < Math.ceil(h / sp); gy++) {
    if ((gy & 3) === 0) yield;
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
      if (!deep(x0, y0, size.width, size.height) || touches(x0, y0, size))
        continue;
      const d2 = { stamp, x: x0, y: y0, flip: spec.flip && hv >>> 31 === 1 };
      placed.push(d2);
      file(d2);
    }
  }
  return placed.sort((a, b) => a.y - b.y || a.x - b.x);
}

/**
 * Softer lawns: px's zones with only a clumped `keep` share of the sunlit pixels left
 * (the mix pattern, seeded by map id + ':lawn'), the rest back to no zone. A part step
 * up, as the shade is a part step down. Returns a new array.
 */
export function* softenSunlitWork(
  zones: Uint8Array,
  width: number,
  height: number,
  grass: HasCell,
  mapId: string,
  keep: number = MEADOW.sunlitKeep,
): Work<Uint8Array> {
  yield;
  return yield* softenMemo.work(
    `${mapId}|${keep}|${cellsKey(width, height, grass)}|${hashBytes(zones)}`,
    () => computeSoftenSunlit(zones, width, height, grass, mapId, keep),
  );
}

export const softenSunlit = atOnce(softenSunlitWork);

function* computeSoftenSunlit(
  zones: Uint8Array,
  width: number,
  height: number,
  grass: HasCell,
  mapId: string,
  keep: number,
): Work<Uint8Array> {
  const on = cellPixels(width, height, grass);
  yield;
  const mix = yield* mixMaskWork(width, height, `${mapId}:lawn`, on, keep);
  yield;
  const out = zones.slice();
  for (let i = 0; i < out.length; i++)
    if (out[i] === ZONE_SUNLIT && !mix[i]) out[i] = ZONE_NONE;
  return out;
}

/** The density at a pixel: the tiles' densities blended between their middles. */
function pixelDensity(
  density: Float32Array,
  width: number,
  height: number,
  px: number,
  py: number,
): number {
  const u = (px + 0.5) / CELL - 0.5;
  const v = (py + 0.5) / CELL - 0.5;
  const ix = Math.floor(u);
  const iy = Math.floor(v);
  const tx = u - ix;
  const ty = v - iy;
  const at = (x: number, y: number) =>
    density[
      Math.min(height - 1, Math.max(0, y)) * width +
        Math.min(width - 1, Math.max(0, x))
    ]!;
  const top = at(ix, iy) * (1 - tx) + at(ix + 1, iy) * tx;
  const bot = at(ix, iy + 1) * (1 - tx) + at(ix + 1, iy + 1) * tx;
  return top * (1 - ty) + bot * ty;
}

/**
 * The meadow's own ground tone (step 12.1): a copy of the zones with `ZONE_MEADOW` on the
 * grass pixels of the patches (over px's shade or sunlit there). A pixel takes it when its
 * blended density times `toneGain` beats a ragged noise (smooth value noise at half and a
 * fifth of a tile, plus a per pixel jitter, seeded by map id + ':meadow-tone'), so a
 * patch is solid in its middle and ragged at its rim.
 */
export function* meadowZonesWork(
  zones: Uint8Array,
  map: MeadowMap,
  density: Float32Array,
  mapId: string,
): Work<Uint8Array> {
  yield;
  return yield* toneMemo.work(
    `${placeKey(map, mapId, [], density)}|${hashBytes(zones)}`,
    () => computeMeadowZones(zones, map, density, mapId),
  );
}

export const meadowZones = atOnce(meadowZonesWork);

function* computeMeadowZones(
  zones: Uint8Array,
  map: MeadowMap,
  density: Float32Array,
  mapId: string,
): Work<Uint8Array> {
  const { width, height } = map;
  const w = width * CELL;
  // On a wild map the rim wanders by up to half a tile and runs on past the grass cells, so no
  // patch ends in a square corner (note 147): only grass colours take the tone, so a road does
  // not. The farms and the village keep the look they were judged with.
  const wild = isWildGround(mapId);
  const on = cellPixels(width, height, wild ? () => true : map.grass);
  yield;
  const salt = stringSalt(`${mapId}:meadow-tone`);
  const out = zones.slice();
  const wander = wild ? CELL : 0;
  const drift = (px: number, py: number, s: number) =>
    wander && (tileNoise(px / CELL, py / CELL, 0.8, s) - 0.5) * wander;
  for (let ty = 0; ty < height; ty++) {
    yield;
    for (let tx = 0; tx < width; tx++) {
      // Only tiles near a patch can take the tone.
      let near = false;
      for (let dy = -1; dy <= 1 && !near; dy++)
        for (let dx = -1; dx <= 1 && !near; dx++) {
          const x = tx + dx;
          const y = ty + dy;
          if (x >= 0 && y >= 0 && x < width && y < height)
            near = density[y * width + x]! > 0;
        }
      if (!near) continue;
      for (let py = ty * CELL; py < (ty + 1) * CELL; py++)
        for (let px = tx * CELL; px < (tx + 1) * CELL; px++) {
          const i = py * w + px;
          if (!on[i]) continue;
          const d = pixelDensity(
            density,
            width,
            height,
            px + drift(px, py, salt + 17),
            py + drift(px, py, salt + 23),
          );
          if (d <= 0) continue;
          const n =
            0.6 * tileNoise(px / CELL, py / CELL, 0.5, salt) +
            0.25 * tileNoise(px / CELL, py / CELL, 0.2, salt + 5) +
            0.15 * (variantHash(px, py, salt + 11) / 0xffffffff);
          if (d * MEADOW.toneGain > n) out[i] = ZONE_MEADOW;
        }
    }
  }
  return out;
}

/** Rows a season's taller tuft stamp rises above the spring stamp it grew from (note 120
 * package 11): draw it this far higher so its base stays where the spring tuft's is. */
export const tuftLift = (springHeight: number, height: number): number =>
  Math.max(0, height - springHeight);

/**
 * The meadow's taller grass tufts (step 12.1): one per `tuftSpacing` square kept with
 * `tuftChance` times the density under it (at most 1), so more towards a patch's middle;
 * the stamp by the weights of `MEADOW_TUFTS`, mirrored by the hash, at least `tuftDepth`
 * pixels inside the grass (salt map id + ':meadow-tuft'). No tuft outside a patch.
 * Sorted top to bottom. `sizes` are the stamps' of `MEADOW_TUFTS`.
 */
export function* meadowTuftsWork(
  map: MeadowMap,
  mapId: string,
  sizes: readonly { width: number; height: number }[],
  density: Float32Array,
): Work<PlacedDecor[]> {
  return yield* tuftMemo.work(placeKey(map, mapId, sizes, density), () =>
    computeMeadowTufts(map, mapId, sizes, density),
  );
}

export const meadowTufts = atOnce(meadowTuftsWork);

function* computeMeadowTufts(
  map: MeadowMap,
  mapId: string,
  sizes: readonly { width: number; height: number }[],
  density: Float32Array,
): Work<PlacedDecor[]> {
  const { width, height } = map;
  if (!sizes.length) return [];
  const w = width * CELL;
  const h = height * CELL;
  const deep = deepBox(width, height, map.grass, MEADOW.tuftDepth);
  const weights = Object.values(meadowStamps.tufts);
  const sum = weights.reduce((a, b) => a + b, 0);
  let acc = 0;
  const cum = weights.map((wt) => (acc += wt) / sum);
  const salt = stringSalt(`${mapId}:meadow-tuft`);
  const sp = MEADOW.tuftSpacing;
  const out: PlacedDecor[] = [];
  for (let gy = 0; gy < Math.ceil(h / sp); gy++) {
    if ((gy & 3) === 0) yield;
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
      if (d <= 0) continue;
      if ((hv & 0xff) / 255 >= Math.min(1, MEADOW.tuftChance * d)) continue;
      if (!deep(x0, y0, size.width, size.height)) continue;
      out.push({ stamp, x: x0, y: y0, flip: hv >>> 31 === 1 });
    }
  }
  return out.sort((a, b) => a.y - b.y || a.x - b.x);
}
