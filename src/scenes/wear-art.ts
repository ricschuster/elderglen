/**
 * Pictures of hats and clothes for the grids (note 167): the hat and the garment cut out of the
 * sheets the farmer is drawn with, so a cell shows what will be worn.
 */
import type Phaser from "phaser";
import type { PieceKind } from "../core/clothes";
import { DEFAULT_LOOK, tintHex, type PlayerLook } from "../core/look";
import { wearDef, wearParts } from "../core/hats";
import { paintFigure, setWearIcons } from "./art";
import { BODY_H, BODY_W, playerBody } from "./art-body";
import { clothIconKey, wornHat } from "./art-hats";

export interface Picture {
  key: string;
  frame: string;
  /** The tint to draw it with; white for a picture that has its own colours. */
  tint: number;
}

const FRAME = "tight";

type Px = Uint8ClampedArray;

function pixels(
  scene: Phaser.Scene,
  key: string,
  w: number,
  h: number,
): Px | undefined {
  const canvas = document.createElement("canvas");
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext("2d");
  if (!ctx) return undefined;
  ctx.drawImage(
    scene.textures.get(key).getSourceImage() as CanvasImageSource,
    0,
    0,
  );
  return ctx.getImageData(0, 0, w, h).data;
}

/** The box round every pixel that `on` takes. */
function bounds(w: number, h: number, on: (i: number) => boolean) {
  let [x0, y0, x1, y1] = [w, h, -1, -1];
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++)
      if (on((y * w + x) * 4)) {
        x0 = Math.min(x0, x);
        y0 = Math.min(y0, y);
        x1 = Math.max(x1, x);
        y1 = Math.max(y1, y);
      }
  return x1 < 0
    ? { x: 0, y: 0, w, h }
    : { x: x0, y: y0, w: x1 - x0 + 1, h: y1 - y0 + 1 };
}

/** The picture to draw over a figure for a hat, facing the viewer. */
export function hatSheet(
  scene: Phaser.Scene,
  id: string,
  colour: string,
  body: string,
): { key: string; tint: number } {
  return wornHat(scene, id, colour, body as PlayerLook["body"], "down", 0);
}

/** A hat alone: its own icon, or the worn picture cut to its own box. */
export function hatPicture(
  scene: Phaser.Scene,
  id: string,
  colour: string,
  body: string,
): Picture {
  const icon = clothIconKey(scene, "hat", id, colour);
  if (icon) return { key: icon, frame: "__BASE", tint: 0xffffff };
  const { key, tint } = hatSheet(scene, id, colour, body);
  const texture = scene.textures.get(key);
  if (!texture.has(FRAME)) {
    const { width, height } = texture.getSourceImage();
    const data = pixels(scene, key, width, height);
    if (!data) return { key, frame: "__BASE", tint };
    const b = bounds(width, height, (i) => data[i + 3]! > 0);
    texture.add(FRAME, 0, b.x, b.y, b.w, b.h);
    // Phaser draws a texture's first added frame when none is named. Keep that the whole cell, or the
    // worn hat is drawn as the crop, down at the farmer's feet (owner, 2027-01-01).
    texture.firstFrame = "__BASE";
  }
  return { key, frame: FRAME, tint };
}

/**
 * A shirt or a pair of trousers alone: the icon of the piece `id`, or for one without an icon the pixels of the standing figure that change with its
 * colour, with the dark outline next to them.
 */
export function garmentPicture(
  scene: Phaser.Scene,
  kind: PieceKind,
  colour: string,
  look: PlayerLook,
  id?: string,
): Picture {
  const icon = id && clothIconKey(scene, "wear", id, colour);
  if (icon) return { key: icon, frame: "__BASE", tint: 0xffffff };
  const key = `garment-${kind}-${colour}-${look.body}`;
  const picture = { key, frame: FRAME, tint: 0xffffff };
  if (scene.textures.exists(key)) return picture;
  const paint = (temp: string, c: string) => {
    paintFigure(scene, temp, { ...look, cut: undefined, [kind]: c });
    return pixels(scene, temp, BODY_W, BODY_H);
  };
  const a = paint("garment-a", colour);
  const other = paint(
    "garment-b",
    colour === "#20c040" ? "#c020a0" : "#20c040",
  );
  if (!a || !other) return picture;
  const changed = (i: number) =>
    a[i + 3]! > 0 &&
    (a[i] !== other[i] ||
      a[i + 1] !== other[i + 1] ||
      a[i + 2] !== other[i + 2]);
  const keep = new Uint8Array(BODY_W * BODY_H);
  for (let y = 0; y < BODY_H; y++)
    for (let x = 0; x < BODY_W; x++) {
      const at = y * BODY_W + x;
      const i = at * 4;
      const dark = a[i + 3]! > 0 && a[i]! + a[i + 1]! + a[i + 2]! < 180;
      const beside = () =>
        [
          x > 0 ? at - 1 : -1,
          x < BODY_W - 1 ? at + 1 : -1,
          at - BODY_W,
          at + BODY_W,
        ].some((n) => n >= 0 && n < keep.length && changed(n * 4));
      if (changed(i) || (dark && beside())) keep[at] = 1;
    }
  const tex = scene.textures.createCanvas(key, BODY_W, BODY_H);
  if (!tex) return picture;
  const ctx = tex.getContext();
  const out = ctx.createImageData(BODY_W, BODY_H);
  keep.forEach((k, at) => {
    if (k) out.data.set(a.subarray(at * 4, at * 4 + 4), at * 4);
  });
  ctx.putImageData(out, 0, 0);
  const b = bounds(BODY_W, BODY_H, (i) => out.data[i + 3]! > 0);
  tex.add(FRAME, 0, b.x, b.y, b.w, b.h);
  tex.refresh();
  return picture;
}

/** A picture at the largest whole multiple that fits a square of `box`, centred on (x, y). */
export function pictureImage(
  scene: Phaser.Scene,
  x: number,
  y: number,
  p: Picture,
  box: number,
): Phaser.GameObjects.Image {
  const image = scene.add.image(x, y, p.key, p.frame).setTint(p.tint);
  const { width, height } = image.frame;
  return image.setScale(Math.max(1, Math.floor(box / Math.max(width, height))));
}

/** The 16 by 16 pack picture of a wear item: the hat or garment in its colour, made the first time it is asked for. */
function wearIconKey(scene: Phaser.Scene, item: string): string | undefined {
  const parts = wearParts(item);
  if (!parts) return undefined;
  const body = playerBody();
  const key = `wear-icon-${item}-${body}`;
  if (scene.textures.exists(key)) return key;
  const { kind, id, tint } = parts;
  const colour = tint ? tintHex(tint) : wearDef(kind, id)!.color;
  const p =
    kind === "hat"
      ? hatPicture(scene, id, colour, body)
      : garmentPicture(scene, kind, colour, { ...DEFAULT_LOOK, body }, id);
  const frame = scene.textures.getFrame(p.key, p.frame);
  const tex = scene.textures.createCanvas(key, 16, 16);
  if (!frame || !tex) return undefined;
  const k = Math.min(1, 16 / frame.cutWidth, 16 / frame.cutHeight);
  const w = Math.max(1, Math.round(frame.cutWidth * k));
  const h = Math.max(1, Math.round(frame.cutHeight * k));
  const x = (16 - w) >> 1;
  const y = (16 - h) >> 1;
  const ctx = tex.getContext();
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(
    frame.source.image as CanvasImageSource,
    frame.cutX,
    frame.cutY,
    frame.cutWidth,
    frame.cutHeight,
    x,
    y,
    w,
    h,
  );
  // The tint a sprite would be drawn with is multiplied into the pixels, so any image can show the icon.
  if (p.tint !== 0xffffff) {
    const out = ctx.getImageData(0, 0, 16, 16);
    const by = [p.tint >> 16, (p.tint >> 8) & 255, p.tint & 255];
    for (let i = 0; i < out.data.length; i += 4)
      for (let c = 0; c < 3; c++)
        out.data[i + c] = (out.data[i + c]! * by[c]!) / 255;
    ctx.putImageData(out, 0, 0);
  }
  tex.refresh();
  return key;
}

/** Once at boot, after the sheets: let `iconKey` picture hats and clothes. */
export function makeWearIcons(scene: Phaser.Scene): void {
  setWearIcons((item) => wearIconKey(scene, item));
}
