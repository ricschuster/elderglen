import type Phaser from "phaser";
import { crownShadowSize } from "../core/shadow";
import { artAnchor } from "./art-anchors";
import { ensureShadowOval, tintAt } from "./shadows";

/**
 * Foot shadows (note 119 decision 5, note 120 package 33b): a translucent dark oval on the
 * ground under each big tree and stump, the same in every season. One small texture per
 * size, made the first time it is asked for, with a solid ragged edge.
 */
export type ShadowSize = "tree" | "stump";

/** How far below the trunk base the oval's centre sits, in pixels. */
export const SHADOW_DROP = 2;

/** The texture key of a foot shadow, made on first use; about as wide as the crown. */
export function footShadowKey(
  scene: Phaser.Scene,
  size: ShadowSize,
  crownWidth?: number,
  at?: { x: number; y: number },
): string {
  const { width, height } = crownShadowSize(
    crownWidth ?? (size === "tree" ? 48 : 20),
  );
  return ensureShadowOval(
    scene,
    width,
    height,
    at ? tintAt(at.x, at.y) : "grass",
  );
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
