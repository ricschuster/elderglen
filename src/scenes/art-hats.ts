/**
 * The hat on a head (notes 150 and 170): its own picture where it has one, else the shared straw
 * shape in its colour. Every picture stands in for the 16 by 36 body cell, so a hat sprite takes the
 * body's place and origin whatever the hat's size. Made on first use and kept.
 */
import type Phaser from "phaser";
import {
  type BodyDir,
  type DrawnBodyId,
  type HairTrim,
  lookTones,
  recolourPixels,
  sheetCell,
} from "../core/body";
import { hatById } from "../core/hats";
import { dyeSharedHat, hatPlace, hatTrim } from "../core/wearpic";
import { isGiftRibbon } from "./art-ribbons";
import { type WholeCell, wholeCell } from "./art-sheets";

/** The body cell, as in `art-body.ts`, which imports this file. */
const W = 16;
const H = 36;
/** Rows kept above the body cell: a tall hat on a tall elf goes over its top. */
const ABOVE = 12;
const WHITE = 0xffffff;

export interface HatDrawn {
  key: string;
  flip: boolean;
  /** White for a picture that has its own colours. */
  tint: number;
}

/** The picture a hat is worn with: the heart ribbons all share the Parade Ribbon's, each in its colour. */
const pictureId = (id: string) => (isGiftRibbon(id) ? "parade-ribbon" : id);

/** A hat's own cell for a direction. Left is the side view mirrored, unless the hat has a left view. */
function ownCell(
  scene: Phaser.Scene,
  id: string,
  dir: BodyDir,
): { cell: WholeCell; flip: boolean } | undefined {
  const name = `hat-${pictureId(id)}`;
  const cell = wholeCell(scene, `${name}-${dir}`);
  if (cell || dir !== "left") return cell && { cell, flip: false };
  const side = wholeCell(scene, `${name}-right`);
  return side && { cell: side, flip: true };
}

/** What to draw for a hat on a body. With no id it is the shared shape in that colour. */
export function wornHat(
  scene: Phaser.Scene,
  id: string | undefined,
  colour: string,
  body: DrawnBodyId,
  dir: BodyDir,
  frame: number,
): HatDrawn {
  const { key, flip } = sheetCell({ dir, frame, name: "" }, "hat", body);
  const tint = parseInt(colour.slice(1), 16);
  if (id === undefined) return { key, flip, tint };
  const own = ownCell(scene, id, dir);
  if (own)
    return {
      key: ownHatKey(scene, own.cell, colour, body, frame),
      flip: own.flip,
      tint: WHITE,
    };
  // Undyed, the shared shape is tinted as it always was; a tint would spoil a dye's colour.
  const def = hatById(id);
  return def && def.color !== colour
    ? { key: dyedHatKey(scene, colour, key), flip, tint: WHITE }
    : { key, flip, tint };
}

function ownHatKey(
  scene: Phaser.Scene,
  cell: WholeCell,
  colour: string,
  body: DrawnBodyId,
  frame: number,
): string {
  const key = `worn-${cell.name}-${colour}-${body}-${frame % 2}`;
  if (scene.textures.exists(key)) return key;
  const at = hatPlace(cell.file.fit!, body, frame);
  const tex = scene.textures.createCanvas(key, cell.w, ABOVE + H);
  if (!tex) return key;
  const ctx = tex.getContext();
  drawCell(ctx, cell, 0, ABOVE + at.y);
  recolour(ctx, cell, colour);
  tex.refresh();
  // The sprite counts as the body cell, and the picture reaches out of it on three sides.
  tex.get("__BASE").setTrim(W, H, at.x, -ABOVE, cell.w, ABOVE + H);
  return key;
}

function dyedHatKey(scene: Phaser.Scene, colour: string, from: string): string {
  const key = `dyed-${from}-${colour}`;
  if (scene.textures.exists(key)) return key;
  const src = scene.textures.get(from).getSourceImage() as HTMLCanvasElement;
  const tex = scene.textures.createCanvas(key, src.width, src.height);
  if (!tex) return from;
  const ctx = tex.getContext();
  ctx.drawImage(src, 0, 0);
  const data = ctx.getImageData(0, 0, src.width, src.height);
  dyeSharedHat(data.data, colour);
  ctx.putImageData(data, 0, 0);
  tex.refresh();
  return key;
}

const drawCell = (
  ctx: CanvasRenderingContext2D,
  c: WholeCell,
  x: number,
  y: number,
) => ctx.drawImage(c.image, c.x, c.y, c.w, c.h, x, y, c.w, c.h);

/** The sheet's ramp to a colour, all over a canvas. Trims are on other ramps and stay. */
function recolour(
  ctx: CanvasRenderingContext2D,
  cell: WholeCell,
  colour: string,
): void {
  const { width, height } = ctx.canvas;
  const data = ctx.getImageData(0, 0, width, height);
  const { tones, ramp } = cell.file;
  recolourPixels(data.data, tones ?? [], lookTones(colour, ramp));
  ctx.putImageData(data, 0, 0);
}

/**
 * Draw a hat's own picture into a scratch body cell, for trimming the hair under it, and give how it
 * trims. Left is drawn as the right side, which the body painter mirrors. Nothing for a hat without one.
 */
export function drawHatForTrim(
  scene: Phaser.Scene,
  ctx: CanvasRenderingContext2D,
  id: string,
  body: DrawnBodyId,
  dir: BodyDir,
  frame: number,
): HairTrim | undefined {
  const own = ownCell(scene, id, dir);
  if (!own) return undefined;
  const fit = own.cell.file.fit!;
  const at = hatPlace(fit, body, frame);
  ctx.save();
  if (dir === "left" && !own.flip) {
    ctx.translate(W, 0);
    ctx.scale(-1, 1);
  }
  drawCell(ctx, own.cell, at.x, at.y);
  ctx.restore();
  return {
    ...hatTrim(fit, pictureId(id), body, frame),
    side: dir === "left" || dir === "right",
  };
}

/**
 * A piece's own 16 by 16 icon in a colour, if it has one. A heart ribbon's is drawn in its own
 * colours, so a dyed one has none and shows the ribbon as it is worn.
 */
export function clothIconKey(
  scene: Phaser.Scene,
  kind: "hat" | "wear",
  id: string,
  colour: string,
): string | undefined {
  if (kind === "hat" && isGiftRibbon(id))
    return colour === hatById(id)?.color && scene.textures.exists(`icon-${id}`)
      ? `icon-${id}`
      : undefined;
  const name = `icon-${kind}-${id}`;
  const key = `${name}-${colour}`;
  if (scene.textures.exists(key)) return key;
  const cell = wholeCell(scene, name);
  const tex = cell && scene.textures.createCanvas(key, cell.w, cell.h);
  if (!tex) return undefined;
  const ctx = tex.getContext();
  drawCell(ctx, cell, 0, 0);
  recolour(ctx, cell, colour);
  tex.refresh();
  return key;
}
