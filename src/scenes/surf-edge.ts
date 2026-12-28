import type Phaser from "phaser";
import { stringSalt, variantHash } from "../core/dualgrid";
import { type Work } from "../core/work";
import { dropCanvas, flushed } from "./canvas-work";
import { scatter, SWELL_STAMPS } from "../core/grounddetail";
import {
  SHORE_LAND_ROWS,
  SHORE_ROWS,
  shoreNoise,
  type Shore,
} from "../core/shore";
import { DEPTH } from "./depth";
import { mapCanvas, type MapArtEnv } from "./mapart";
import type { DrawLayer } from "./pond-edge";

/** How long one frame of the surf shows, in ms, and how many there are. */
const SURF_MS = 320;
export const SURF_FRAMES = 4;
/** The surf's moving pictures are cut into squares of this many pixels. */
const CHUNK = 128;
/** The sand rim between a lawn and the sea, in pixels: its least width and how much it wanders. */
const RIM = [9, 9] as const;

/** A square of the shore with surf on it: its frames side by side on one canvas. */
export interface SurfChunk {
  x: number;
  y: number;
  frames: HTMLCanvasElement;
}

/** The finished sea of one shore: the picture under the surf, and the surf. */
export interface ShorePicture {
  shore: Shore;
  still: HTMLCanvasElement;
  chunks: SurfChunk[];
}

/** How much sea it takes for the first tint of shallow water, for the second and for all of it. */
const MOUTH_MIX = [0.04, 0.2, 0.36] as const;
/** Taken off at the river's end, so its water gives way in tongues, not along one line. */
const MOUTH_BIAS = 0.3;
/** Pixels from the bank within which a river's mouth keeps shallow water. */
const MOUTH_SHALLOWS = 26;

/** What a shore is painted from. The layers run on unbroken under the whole box. */
export interface ShoreSheets {
  deep: DrawLayer;
  shallow: DrawLayer;
  sand: DrawLayer;
  sandLip: DrawLayer;
  /** The strip along the shore under the surf, and the surf's frames. */
  shallows: ImageData;
  surf: readonly ImageData[];
  swell: (name: string) => HTMLCanvasElement;
}

/** What the shore painter asks of a map cell. */
export interface ShoreGround {
  grass: (tx: number, ty: number) => boolean;
  /** A pier: the water runs under it and nothing is painted over it. */
  deck: (tx: number, ty: number) => boolean;
}

/**
 * The sea's edge (note 147 E4), laid by distance to the smoothed outline: open water, the
 * shallows and four frames of surf, on the sand's own wet edge. Where a lawn meets the sea a
 * narrow rim of sand with a ragged outer edge lies between them. Where a river runs in, the
 * surf thins out and the river's water turns to the sea's over a few tiles.
 */
export function* paintShoreWork(
  shore: Shore,
  ts: number,
  sheets: ShoreSheets,
  ground: ShoreGround,
  seed: string,
): Work<ShorePicture> {
  const { x0, y0, w, h, dist, along, sea } = shore;
  const salt = stringSalt(seed + ":shore");
  const layer = function* (
    draw: DrawLayer,
    over?: (c: CanvasRenderingContext2D) => void,
  ): Work<Uint8ClampedArray> {
    const c = blank(w, h);
    yield* flushed(c, draw(c, x0, y0));
    yield;
    over?.(c);
    const { data } = c.getImageData(0, 0, w, h);
    dropCanvas(c.canvas);
    return data;
  };
  const deep = yield* layer(sheets.deep, (c) => {
    const size = (n: string) => sheets.swell(n);
    const open = (x: number, y: number) =>
      dist[(y - y0) * w + x - x0]! > SHORE_ROWS &&
      sea[(y - y0) * w + x - x0] === 255;
    for (const s of scatter(
      shore,
      [72, 40],
      0.5,
      seed + ":swell",
      SWELL_STAMPS,
      size,
      (x, y, sw, sh) =>
        open(x, y) &&
        open(x + sw - 1, y) &&
        open(x, y + sh - 1) &&
        open(x + sw - 1, y + sh - 1),
    ))
      c.drawImage(sheets.swell(s.name), s.x - x0, s.y - y0);
  });
  const shallow = yield* layer(sheets.shallow);
  const sand = yield* layer(sheets.sand);
  const lip = yield* layer(sheets.sandLip);
  const stillCx = blank(w, h);
  const still = stillCx.createImageData(w, h);
  const cols = Math.ceil(w / CHUNK);
  const chunks = new Map<number, ImageData>();
  const put = (
    to: ImageData,
    j: number,
    from: ArrayLike<number>,
    i: number,
  ) => {
    for (let n = 0; n < 4; n++) to.data[j + n] = from[i + n]!;
  };
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    for (let x = 0; x < w; x++) {
      const i = y * w + x;
      const much = sea[i]! / 255;
      if (much === 0) continue;
      const d = dist[i]!;
      const row = d + SHORE_LAND_ROWS - 1;
      const mx = x + x0;
      const my = y + y0;
      const tx = Math.floor(mx / ts);
      const ty = Math.floor(my / ts);
      if (row < -RIM[0] - RIM[1] || ground.deck(tx, ty)) continue;
      // At a mouth the river's water, shallow sea and open sea meet in long streaks, as currents
      // do. Open sea never comes up to the bank there, where no surf covers it.
      const mixed =
        much === 1
          ? 1
          : much +
            0.5 * (shoreNoise(mx * 0.3, my, 9, salt) - 0.5) +
            0.16 * (shoreNoise(mx * 0.4, my, 3, salt + 3) - 0.5) -
            MOUTH_BIAS * (1 - much) ** 2;
      if (d > 0) {
        if (much === 1 || (mixed > 0.7 && d > MOUTH_SHALLOWS))
          put(still, i * 4, deep, i * 4);
        else if (mixed > MOUTH_MIX[0]) {
          put(still, i * 4, shallow, i * 4);
          // The river's water shows through, in two steps.
          if (mixed < MOUTH_MIX[1]) still.data[i * 4 + 3] = 85;
          else if (mixed < MOUTH_MIX[2]) still.data[i * 4 + 3] = 170;
        }
      } else if (ground.grass(tx, ty)) {
        const rim =
          (RIM[0] + RIM[1] * shoreNoise(along[i]!, 0, 26, salt + 1)) * much;
        const over = rim + d;
        const tip = variantHash(mx, my, salt + 2) % 12;
        if (over > 3 || (over > 1 && tip > 2)) put(still, i * 4, sand, i * 4);
        else if (over > 0 && tip > 4) put(still, i * 4, lip, i * 4);
      }
      if (row < 0 || row >= SHORE_ROWS || mixed < 0.5) continue;
      const strip = (row * sheets.shallows.width + (along[i]! & 63)) * 4;
      if (sheets.shallows.data[strip + 3])
        put(still, i * 4, sheets.shallows.data, strip);
      const at = Math.floor(y / CHUNK) * cols + Math.floor(x / CHUNK);
      for (let f = 0; f < SURF_FRAMES; f++) {
        const surf = sheets.surf[f]!.data;
        if (!surf[strip + 3]) continue;
        let to = chunks.get(at);
        if (!to)
          chunks.set(at, (to = new ImageData(CHUNK * SURF_FRAMES, CHUNK)));
        const j = (y % CHUNK) * to.width + (x % CHUNK) + f * CHUNK;
        put(to, j * 4, surf, strip);
      }
    }
  }
  stillCx.putImageData(still, 0, 0);
  return {
    shore,
    still: stillCx.canvas,
    chunks: [...chunks].map(([at, img]) => {
      const c = blank(img.width, img.height);
      c.putImageData(img, 0, 0);
      return {
        x: x0 + (at % cols) * CHUNK,
        y: y0 + Math.floor(at / cols) * CHUNK,
        frames: c.canvas,
      };
    }),
  };
}

function blank(w: number, h: number): CanvasRenderingContext2D {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const cx = c.getContext("2d", { willReadFrequently: true })!;
  cx.imageSmoothingEnabled = false;
  return cx;
}

/** Lays the still sea on a canvas whose pixel (`ox`, `oy`) is map pixel (0, 0). */
export function drawShore(
  ctx: CanvasRenderingContext2D,
  picture: ShorePicture,
  ox: number,
  oy: number,
): void {
  ctx.save();
  ctx.resetTransform();
  ctx.drawImage(picture.still, ox + picture.shore.x0, oy + picture.shore.y0);
  ctx.restore();
}

/**
 * The surf over the finished ground: one sprite a square, all its frames uploaded once, so a
 * step of the surf only picks another part of each texture.
 */
export function addSurf(env: MapArtEnv, chunks: readonly SurfChunk[]): void {
  if (chunks.length === 0) return;
  const { scene } = env;
  const images = chunks.map((c): Phaser.GameObjects.Image => {
    const texture = mapCanvas(scene, c.frames.width, c.frames.height);
    texture.getContext().drawImage(c.frames, 0, 0);
    texture.refresh();
    for (let f = 0; f < SURF_FRAMES; f++)
      texture.add(f, 0, f * CHUNK, 0, CHUNK, CHUNK);
    return env.add(
      scene.add
        .image(c.x, c.y, texture, 0)
        .setOrigin(0)
        .setDepth(DEPTH.map + env.index * 0.01 + 0.002),
    );
  });
  let frame = 0;
  const timer = scene.time.addEvent({
    delay: SURF_MS,
    loop: true,
    callback: () => {
      frame = (frame + 1) % SURF_FRAMES;
      for (const image of images) image.setFrame(frame);
    },
  });
  images[0]!.once("destroy", () => timer.remove());
}
