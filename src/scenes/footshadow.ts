import type Phaser from "phaser";
import type { Season } from "../core/calendar";
import { crownShadowSize } from "../core/shadow";
import { artAnchor } from "./art-sheets";
import { ensureWinterOval } from "./shadows";

/**
 * Foot shadows (note 119, decision 5): a soft dark oval on the ground under each big
 * tree and stump, drawn only with the glimpse art. One small texture per size, made the
 * first time it is asked for: two stepped alphas, a pale rim round a darker middle,
 * with crisp pixel edges (the game runs with `pixelArt`).
 */
export type ShadowSize = "tree" | "stump";

/** Size and the two alphas of each shadow; a stump's is a little darker, to show under its smaller oval. */
const SIZES: Record<
  ShadowSize,
  { w: number; h: number; rim: number; core: number }
> = {
  tree: { w: 40, h: 16, rim: 0.16, core: 0.3 },
  stump: { w: 28, h: 10, rim: 0.22, core: 0.4 },
};
const SHADE = "20, 30, 24";
/** How far below the trunk base the oval's centre sits, in pixels. */
export const SHADOW_DROP = 2;

/** The texture key of a foot shadow, made on first use. */
export function footShadowKey(
  scene: Phaser.Scene,
  size: ShadowSize,
  crownWidth?: number,
  season?: Season,
): string {
  if (season === "winter") {
    // Winter (note 120 package 33): a broad lilac oval about as wide as the crown.
    const { width, height } = crownShadowSize(
      crownWidth ?? (size === "tree" ? 48 : 20),
    );
    return ensureWinterOval(scene, width, height);
  }
  const key = `foot-shadow-${size}`;
  if (scene.textures.exists(key)) return key;
  const { w, h, rim, core: coreAlpha } = SIZES[size];
  const canvas = scene.textures.createCanvas(key, w, h);
  if (!canvas) return key;
  const ctx = canvas.getContext();
  const inside = (x: number, y: number, rx: number, ry: number) =>
    ((x + 0.5 - w / 2) / rx) ** 2 + ((y + 0.5 - h / 2) / ry) ** 2 <= 1;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      if (!inside(x, y, w / 2, h / 2)) continue;
      const core = inside(x, y, w * 0.34, h * 0.32);
      ctx.fillStyle = `rgba(${SHADE}, ${core ? coreAlpha : rim})`;
      ctx.fillRect(x, y, 1, 1);
    }
  canvas.refresh();
  return key;
}

/**
 * Where a big sprite's trunk base is, in world pixels, for an image drawn with origin
 * (0.5, 1): the sheet's anchor when it has one, else the bottom middle.
 */
export function trunkBase(
  image: Phaser.GameObjects.Image,
  key: string,
): { x: number; y: number } {
  const anchor = artAnchor(key);
  const left = image.x - image.displayWidth / 2;
  const top = image.y - image.displayHeight;
  if (!anchor) return { x: image.x, y: image.y - 1 };
  const ax = image.flipX ? image.width - 1 - anchor[0] : anchor[0];
  return { x: left + ax + 0.5, y: top + anchor[1] + 0.5 };
}
