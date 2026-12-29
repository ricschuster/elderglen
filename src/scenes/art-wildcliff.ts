import { hasGlimpseArt } from "../core/artseason";
import { inFenceBox } from "../core/fenceart";
import { isFarmMap } from "../core/farmtypes";
import { wildCliffs, type CliffDraw } from "../core/cliffshape";
import {
  topPiece,
  WILD_CLIFF_TOP_PERIOD,
  wildCliffKey,
  wildCliffMass,
  wildCliffPieces,
  wildCliffRock,
  wildCliffSpan,
  WILD_CLIFF_HEIGHTS,
  type WildCliffFace,
  type WildCliffHeight,
} from "../core/wildcliff";
import { BLOCK, PixelBlocks, type Pixels } from "../core/pixelblocks";
import type { Season } from "../core/calendar";
import { artAnchor } from "./art-anchors";
import { woodMarginOf } from "./art-terrain";
import { pictureLotAt } from "./art-village";
import { sortDepth } from "./depth";
import { mapCanvas, TILE, type MapArtEnv } from "./mapart";

/** The soft tones over a bend and on the ground under a foot. */
const SHADES = {
  lit: [255, 232, 184, 0.09],
  dim: [28, 18, 34, 0.14],
  dark: [28, 18, 34, 0.24],
  foot: [28, 18, 34, 0.24],
} as const;

/** The pixels of every piece of a season, and where each one's own corner lies in them. */
interface CliffPixels {
  season: Season;
  sheet: Pixels;
  corners: ReadonlyMap<string, readonly [number, number]>;
  /** The bare top's pattern, `WILD_CLIFF_TOP_PERIOD` tiles wide and high. */
  top: HTMLCanvasElement;
}
let pixels: CliffPixels | undefined;

/** Read a season's pieces once: they are copied on one canvas and taken from it in one go. */
function cliffPixels(scene: Phaser.Scene, season: Season): CliffPixels {
  if (pixels?.season === season) return pixels;
  const [w, h, across] = [32, 84, 32];
  const keys = (["brown", "grey"] as const).flatMap((rock) =>
    wildCliffPieces(rock).map((piece) => ({ rock, piece })),
  );
  const canvas = document.createElement("canvas");
  canvas.width = across * w;
  canvas.height = Math.ceil(keys.length / across) * h;
  const to = canvas.getContext("2d", { willReadFrequently: true })!;
  const corners = new Map<string, readonly [number, number]>();
  keys.forEach(({ rock, piece }, i) => {
    const key = wildCliffKey(piece, season, rock);
    const source = scene.textures
      .get(key)
      .getSourceImage() as HTMLCanvasElement;
    const [x, y] = [(i % across) * w, Math.floor(i / across) * h];
    to.drawImage(source, x, y);
    const face = /^(low|short|tall)-(.*)$/.exec(piece);
    const [ax, ay] = artAnchor(key) ?? [source.width / 2, source.height - 1];
    corners.set(
      `${rock}-${piece}`,
      face
        ? [
            x + ax - 8 * wildCliffSpan(face[2] as WildCliffFace),
            y + ay + 1 - WILD_CLIFF_HEIGHTS[face[1] as WildCliffHeight].px,
          ]
        : [x, y],
    );
  });
  const read = (from: CanvasRenderingContext2D): Pixels => {
    const { width, height } = from.canvas;
    const { data } = from.getImageData(0, 0, width, height);
    return { data: new Uint32Array(data.buffer), width };
  };
  const n = WILD_CLIFF_TOP_PERIOD;
  const top = document.createElement("canvas");
  top.width = top.height = n * 16;
  const onTop = top.getContext("2d")!;
  for (let y = 0; y < n; y++)
    for (let x = 0; x < n; x++) {
      const [sx, sy] = corners.get(`grey-${topPiece(x, y)}`)!;
      onTop.drawImage(canvas, sx, sy, 16, 16, x * 16, y * 16, 16, 16);
    }
  return (pixels = { season, sheet: read(to), corners, top });
}

/** Draw the filled blocks of a picture, by way of one canvas that holds them all. */
function drawBlocks(to: CanvasRenderingContext2D, from: PixelBlocks): void {
  const across = 8;
  const sheet = document.createElement("canvas");
  sheet.width = across * BLOCK;
  sheet.height = Math.ceil(from.blocks.size / across) * BLOCK;
  const on = sheet.getContext("2d", { willReadFrequently: true })!;
  const places = [...from.blocks].map(([key, data], i) => {
    const [x, y] = [(i % across) * BLOCK, Math.floor(i / across) * BLOCK];
    const bytes = new Uint8ClampedArray(data.buffer as ArrayBuffer);
    on.putImageData(new ImageData(bytes, BLOCK, BLOCK), x, y);
    const column = key % from.columns;
    return [x, y, column, (key - column) / from.columns] as const;
  });
  for (const [x, y, column, row] of places)
    to.drawImage(
      sheet,
      x,
      y,
      BLOCK,
      BLOCK,
      column * BLOCK,
      row * BLOCK,
      BLOCK,
      BLOCK,
    );
}

/** The cells of a layer (this one when not given) that draw as cliff. */
function massOf(
  env: MapArtEnv,
  claimed: (x: number, y: number) => boolean,
  layer = env.layer,
): Set<string> {
  return wildCliffMass(
    env.width,
    env.height,
    (x, y) => env.tile(x, y, layer) === TILE.wall && !claimed(x, y),
    claimed,
    (x, y) => {
      const id = env.tile(x, y, layer);
      return (id === TILE.roof || id === TILE.door) && !claimed(x, y);
    },
  );
}

/**
 * The cliffs of the wild maps (note 147 E2): the wall cells of an outdoor map past the farm and
 * the village as raised rock, from the pieces `core/cliffshape.ts` places along bent lines. Everything lies on the
 * layer's canvas, under the figures: nobody walks inside a mass, so whoever stands south of a face
 * or on a top is in front of it. Only what reaches over the open ground north of a thin mass is
 * a picture of its own, sorted so that it hides the feet of a figure there. `claimed` holds the
 * cells other pictures drew. Returns the cells drawn here. Look only.
 */
export function paintWildCliffs(
  env: MapArtEnv,
  claimed: ReadonlySet<string>,
): Set<string> {
  const none = new Set<string>();
  if (isFarmMap(env.mapId) || env.mapId === "hearthwell") return none;
  if (!hasGlimpseArt(env.season)) return none;
  if (!env.layer.data?.includes(TILE.wall)) return none;
  const { ctx, ts, scene, season, width, height } = env;
  const own = massOf(env, (x, y) => claimed.has(`${x},${y}`));
  if (own.size === 0) return none;
  // A conditional layer's rock (the rockfall) closes a gap in the standing cliffs: it is placed
  // together with them, and draws its own columns and the ones it joins.
  const base = env.json.layers.find((l) => l.name === "objects");
  const mass = new Set(own);
  if (base && base !== env.layer)
    for (const cell of massOf(
      env,
      (x, y) => pictureLotAt(env.mapId, x, y) || inFenceBox(env.mapId, x, y),
      base,
    ))
      mass.add(cell);
  const mine = (x: number, y: number) =>
    [x - 1, x, x + 1].some((q) => own.has(`${q},${y}`)) ||
    own.has(`${x},${y + 1}`) ||
    own.has(`${x},${y - 1}`);
  const ready = (["brown", "grey"] as const).every((rock) =>
    wildCliffPieces(rock).every((p) =>
      scene.textures.exists(wildCliffKey(p, season, rock)),
    ),
  );
  if (!ready) return none;
  const ground = env.json.layers.find((l) => l.name === "ground");
  const water = (x: number, y: number): boolean =>
    ground !== undefined && env.tile(x, y, ground) === TILE.water;
  const rocky = new Uint8Array(width * height);
  for (const cell of mass) {
    const comma = cell.indexOf(",");
    rocky[+cell.slice(comma + 1) * width + +cell.slice(0, comma)] = 1;
  }
  const plan = wildCliffs(
    width,
    height,
    (x, y) => rocky[y * width + x] === 1,
    (x, y) => wildCliffRock(env.mapId, x, y),
    (x, y, salt) => env.rand(x, y, salt),
    (x, y) => claimed.has(`${x},${y}`),
    water,
    // Where woods are drawn past the edge the camera shows the rock's end.
    (woodMarginOf(scene)?.left ?? 0) > 0,
  );
  const { sheet, corners, top } = cliffPixels(scene, season);
  // `left` and `up` are the map pixel at the picture's corner.
  const draw = (to: PixelBlocks, d: CliffDraw, left = 0, up = 0): void => {
    const [x, y] = [d.dx - left, d.dy - up];
    if (d.kind === "top") return;
    if (d.kind === "cut") {
      const [cx, cy] = corners.get(`${d.rock}-${d.piece}`)!;
      to.blit(sheet, cx + d.sx, cy + d.sy, d.w, d.h, x, y, d.flip);
    } else if (d.tone !== "foot" || !water(d.x, d.y))
      to.shade(SHADES[d.tone], x, y, d.w, d.h);
  };
  const draws =
    own.size === mass.size
      ? plan.draws
      : plan.draws.filter((d) => mine(d.x, d.y));
  // A stream on a brown top runs over its back edge to the fall: no rim across the water.
  const wet = (d: CliffDraw): boolean =>
    d.kind === "cut" && d.piece.startsWith("back") && water(d.x, d.y);
  // The bare tops lie under all the rest: one fill of a repeating picture each.
  ctx.fillStyle = ctx.createPattern(top, "repeat")!;
  for (const d of draws)
    if (d.kind === "top") ctx.fillRect(d.dx, d.dy, d.w, d.h);
  const picture = new PixelBlocks(width * ts, height * ts);
  for (const d of draws) if (!wet(d)) draw(picture, d);
  drawBlocks(ctx, picture);

  // The lips over open ground, one picture a run. 3 px more at each end for the rough edges.
  const EDGE = 3;
  const faces = plan.over.length
    ? plan.draws.filter((d) => d.kind !== "top" && d.face)
    : [];
  for (const o of plan.over) {
    const cells = Array.from({ length: o.w }, (_, i) => o.x + i);
    if (!cells.some((x) => own.has(`${x},${o.top}`))) continue;
    const texture = mapCanvas(scene, o.w * ts + EDGE * 2, o.px);
    const to = texture.getContext();
    to.imageSmoothingEnabled = false;
    const left = o.x * ts - EDGE;
    const line = o.top * ts;
    const from = line - o.px;
    const lip = new PixelBlocks(o.w * ts + EDGE * 2, o.px);
    for (const d of faces)
      if (
        d.x >= o.x &&
        d.x < o.x + o.w &&
        d.dy < line &&
        d.dy + d.h > from &&
        d.y >= o.top
      )
        draw(lip, d, left, from);
    drawBlocks(to, lip);
    texture.refresh();
    env.add(
      scene.add
        .image(left, from, texture)
        .setOrigin(0)
        .setDepth(sortDepth(line + 4)),
    );
  }
  return own;
}
