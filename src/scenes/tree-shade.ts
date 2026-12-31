/**
 * Tree shade on a painted map (note 164): the floor's tint, and the pools under the free
 * standing trees, which come and go with the trees.
 *
 * What a caller must do:
 * 1. Every tree that may ever cast a pool is a `PoolSite` of the floor (`fieldClumps` in
 *    `art-terrain.ts`). A tree that is no site never gets one.
 * 2. The painter keeps the unshaded pixels round the sites (`keepUnshaded`) before it lays
 *    the floor on a canvas, and names that canvas (`addShadeTarget`) once it is on screen.
 * 3. Whoever draws the living trees calls `syncTreeShade` with them, after the map is
 *    painted and after any of them changes. It costs nothing while they stand as before.
 */

import type Phaser from "phaser";
import { SHADOW_TINTS } from "../core/shadow";
import {
  deepNear,
  deepTrees,
  poolBoxes,
  poolClumps,
  standingSites,
  type PoolSite,
} from "../core/treeshade";
import type { Tree } from "../core/trees";
import {
  clumpSteps,
  FLOOR_ALPHA,
  WOODS_FLOOR,
  type FloorBox,
} from "../core/woodsfloor";

/**
 * The woods floor's strength (note 125 step 4, K6) over the map and its margin, in pixels
 * of the margin canvas: the map starts at (`ox`, `oy`).
 */
export interface FloorField {
  /** The strength in `WOODS_FLOOR.steps` steps as the map is painted, and which cells hold any. */
  steps: Uint8Array;
  /** The same without any clump's pool. */
  under: Uint8Array;
  cells: Uint8Array;
  w: number;
  h: number;
  ox: number;
  oy: number;
  /** Where pools may lie, which of them the map is painted with, and the dapple's seed. */
  sites: PoolSite[];
  painted: boolean[];
  seed: number;
}

/**
 * The floor's tint worked out once: for each kind of ground, each step of strength, each
 * channel and each value of it. A multiply by the tint at the floor's strength: the grass
 * keeps its own grain and saturation, darkening toward the tint's hue.
 */
const FLOOR_LUT = (() => {
  const table = (kind: "grass" | "dirt" | "snow") => {
    const out = new Uint8Array(WOODS_FLOOR.steps * 768);
    for (let s = 1; s <= WOODS_FLOOR.steps; s++) {
      const a = Math.fround(s / WOODS_FLOOR.steps) * FLOOR_ALPHA[kind];
      const rgb = SHADOW_TINTS[kind].rgb;
      for (let c = 0; c < 3; c++)
        for (let v = 0; v < 256; v++)
          out[(s - 1) * 768 + c * 256 + v] = Math.round(
            v * (1 - a + (a * rgb[c]!) / 255),
          );
    }
    return out;
  };
  return { grass: table("grass"), dirt: table("dirt"), snow: table("snow") };
})();

/**
 * Writes into `to` at byte `i` the pixel of `from` there under a floor step `s` (0 to
 * `WOODS_FLOOR.steps`), toward the K8 tint of the ground it shows.
 */
export function tintPixel(
  to: Uint8ClampedArray,
  from: Uint8ClampedArray,
  i: number,
  s: number,
  snow: boolean,
): void {
  const r = from[i]!;
  const g = from[i + 1]!;
  const b = from[i + 2]!;
  if (s === 0) {
    to[i] = r;
    to[i + 1] = g;
    to[i + 2] = b;
    return;
  }
  const lut = FLOOR_LUT[snow ? "snow" : g >= r ? "grass" : "dirt"];
  const at = (s - 1) * 768;
  to[i] = lut[at + r]!;
  to[i + 1] = lut[at + 256 + g]!;
  to[i + 2] = lut[at + 512 + b]!;
}

/**
 * The pixels of one canvas round one clump of sites, before the floor was laid on them.
 * An alpha under 255 marks a pixel the floor leaves alone.
 */
export interface Patch {
  /** In the floor's pixels. */
  box: FloorBox;
  sites: number[];
  base: Uint8ClampedArray;
}

/**
 * Keeps the patches of a canvas whose (0, 0) is the floor's (`left`, `top`), before the
 * floor is laid on it. `skip` (in map cells) leaves water or another canvas's pixels alone.
 */
export function keepUnshaded(
  ctx: CanvasRenderingContext2D,
  floor: FloorField,
  left: number,
  top: number,
  ts: number,
  skip: (cx: number, cy: number) => boolean,
  w: number,
  h: number,
): Patch[] {
  const out: Patch[] = [];
  for (const { box, sites } of poolBoxes(floor.sites, floor.w, floor.h)) {
    const x = Math.max(box.x, left);
    const y = Math.max(box.y, top);
    const bw = Math.min(box.x + box.w, left + w) - x;
    const bh = Math.min(box.y + box.h, top + h) - y;
    if (bw <= 0 || bh <= 0) continue;
    const base = ctx.getImageData(x - left, y - top, bw, bh).data;
    let any = false;
    for (let py = 0, i = 3; py < bh; py++)
      for (let px = 0; px < bw; px++, i += 4) {
        const cx = Math.floor((x + px - floor.ox) / ts);
        const cy = Math.floor((y + py - floor.oy) / ts);
        if (skip(cx, cy)) base[i] = 0;
        else if (base[i] === 255) any = true;
      }
    if (any) out.push({ box: { x, y, w: bw, h: bh }, sites, base });
  }
  return out;
}

interface Target {
  texture: Phaser.Textures.CanvasTexture;
  floor: FloorField;
  left: number;
  top: number;
  snow: boolean;
  patches: Patch[];
  /** The sites' standing as the canvas shows it now. */
  shown: boolean[];
  /** By patch, the pixels nothing was drawn over after the floor: only these are repainted. */
  open: Uint8Array[];
}

/** The painted canvases of the map on each scene that have pools on them. */
const targets = new WeakMap<Phaser.Scene, Target[]>();

/** A new map is being painted on this scene: the old canvases are gone. */
export function resetTreeShade(scene: Phaser.Scene): void {
  targets.delete(scene);
}

/** A map canvas on screen whose (0, 0) is the floor's (`left`, `top`). */
export function addShadeTarget(
  scene: Phaser.Scene,
  target: Omit<Target, "shown" | "open">,
): void {
  if (target.patches.length === 0) return;
  let list = targets.get(scene);
  if (!list) targets.set(scene, (list = []));
  list.push({ ...target, shown: target.floor.painted, open: [] });
}

/** Which pixels of a patch still show the floor as painted, so nothing lies over them. */
function openPixels(t: Target, p: Patch): Uint8Array {
  const { x, y, w, h } = p.box;
  const now = t.texture
    .getContext()
    .getImageData(x - t.left, y - t.top, w, h).data;
  const want = new Uint8ClampedArray(4);
  const out = new Uint8Array(w * h);
  for (let py = 0, k = 0; py < h; py++) {
    let f = (y + py) * t.floor.w + x;
    for (let px = 0; px < w; px++, k++, f++) {
      const i = k * 4;
      if (p.base[i + 3] !== 255) continue;
      tintPixel(want, p.base.subarray(i, i + 3), 0, t.floor.steps[f]!, t.snow);
      if (
        now[i] === want[0] &&
        now[i + 1] === want[1] &&
        now[i + 2] === want[2]
      )
        out[k] = 1;
    }
  }
  return out;
}

const overlap = (a: FloorBox, b: FloorBox) =>
  a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;

/**
 * Sends one repainted box of a map canvas to the GPU. `refresh` would send the whole
 * canvas, 20 to 30 ms for a wild map: a hitch in the middle of chopping.
 */
function upload(
  scene: Phaser.Scene,
  texture: Phaser.Textures.CanvasTexture,
  x: number,
  y: number,
  img: ImageData,
): void {
  const renderer = scene.sys.renderer as Phaser.Renderer.WebGL.WebGLRenderer;
  const gl = renderer.gl as WebGLRenderingContext | undefined;
  const wrapper = texture.source[0]!.glTexture;
  // The canvas renderer draws from the canvas itself.
  if (!gl || !wrapper) return;
  renderer.glTextureUnits.bind(wrapper, 0);
  renderer.glWrapper.updateTexturing({
    texturing: { flipY: wrapper.flipY, premultiplyAlpha: wrapper.pma },
  });
  const up = wrapper.flipY ? texture.height - y - img.height : y;
  gl.texSubImage2D(gl.TEXTURE_2D, 0, x, up, gl.RGBA, gl.UNSIGNED_BYTE, img);
}

/**
 * Lays the pools of the trees that stand now on the map painted on this scene: only the
 * boxes round clumps that changed since it was last shown.
 */
export function syncTreeShade(
  scene: Phaser.Scene,
  trees: { at(x: number, y: number): Tree | undefined },
): void {
  for (const t of targets.get(scene) ?? []) {
    const { floor } = t;
    const stands = standingSites(floor.sites, trees);
    const changed = t.patches.flatMap((p, n) =>
      p.sites.some((s) => stands[s] !== t.shown[s]) ? [n] : [],
    );
    t.shown = stands;
    if (changed.length === 0) continue;
    // Read before the first write on them, while they still show the map as painted: a
    // patch's pixels are written only with it or with a patch that overlaps it.
    for (const n of changed)
      t.patches.forEach((p, m) => {
        if (overlap(p.box, t.patches[n]!.box)) t.open[m] ??= openPixels(t, p);
      });
    const clumps = poolClumps(floor.sites, stands);
    const deep = deepTrees(floor.sites, stands);
    const ctx = t.texture.getContext();
    for (const n of changed) {
      const { box, base } = t.patches[n]!;
      const open = t.open[n]!;
      const pool = clumpSteps(box, clumps, floor.seed, deepNear(deep, box));
      const img = ctx.getImageData(box.x - t.left, box.y - t.top, box.w, box.h);
      for (let py = 0, k = 0; py < box.h; py++) {
        let f = (box.y + py) * floor.w + box.x;
        for (let px = 0; px < box.w; px++, k++, f++)
          if (open[k])
            tintPixel(
              img.data,
              base,
              k * 4,
              Math.max(floor.under[f]!, pool[k]!),
              t.snow,
            );
      }
      ctx.putImageData(img, box.x - t.left, box.y - t.top);
      upload(scene, t.texture, box.x - t.left, box.y - t.top, img);
    }
  }
}
