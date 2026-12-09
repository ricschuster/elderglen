import type Phaser from "phaser";
import { fitSize } from "../core/artsheets";

/**
 * Show texture `key` on an icon image so it fits a square slot of `box` pixels:
 * scaled to fit whole, keeping aspect, centred on the image's origin (icon images
 * are centred). Any non-square picture fits, such as a 16 by 32 machine. The
 * game renders textures crisp (`pixelArt`), so the scale stays nearest.
 */
export function fitIcon(
  image: Phaser.GameObjects.Image,
  key: string,
  box: number,
): Phaser.GameObjects.Image {
  image.setTexture(key);
  const { w, h } = fitSize(image.frame.realWidth, image.frame.realHeight, box);
  return image.setDisplaySize(w, h);
}
