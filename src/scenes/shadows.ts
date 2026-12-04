import type Phaser from "phaser";
import type { Season } from "../core/calendar";
import {
  baseShadowSize,
  shadowShape,
  SHADOW,
  WINTER_SHADOW,
  winterShadowMask,
} from "../core/shadow";
import { DEPTH } from "./depth";

/**
 * Soft ground shadows (note 119 step 12.20; step 12.17 puts the same under boulders,
 * stumps and the bin). One small canvas picture per foot width, made once: a flat ellipse
 * in two bands of one dark tone. It draws flat on the ground, over the soil and under
 * every standing thing, so a figure or a picture always draws over it.
 */

const SHADOW_COLOUR = "20, 12, 34";

/** The texture key of the shadow for a foot width. */
export const shadowKey = (footWidth: number): string =>
  `shadow-${shadowShape(footWidth).width}`;

/** Make the shadow picture for `footWidth` if it is not there yet; returns its key. */
export function ensureShadow(scene: Phaser.Scene, footWidth: number): string {
  const key = shadowKey(footWidth);
  if (scene.textures.exists(key)) return key;
  const shape = shadowShape(footWidth);
  const tex = scene.textures.createCanvas(key, shape.width, shape.height);
  if (!tex) return key;
  const ctx = tex.getContext();
  shape.rows.forEach((row, y) => {
    ctx.fillStyle = `rgba(${SHADOW_COLOUR}, ${SHADOW.outerAlpha})`;
    ctx.fillRect(row.outer[0], y, row.outer[1] - row.outer[0] + 1, 1);
    if (row.inner) {
      ctx.fillStyle = `rgba(${SHADOW_COLOUR}, ${SHADOW.innerAlpha})`;
      ctx.fillRect(row.inner[0], y, row.inner[1] - row.inner[0] + 1, 1);
    }
  });
  tex.refresh();
  return key;
}

/** Make the winter oval of `width` by `height` (lilac grey, dithered rim); returns its key. */
export function ensureWinterOval(
  scene: Phaser.Scene,
  width: number,
  height: number,
): string {
  const key = `shadow-winter-${width}x${height}`;
  if (scene.textures.exists(key)) return key;
  const mask = winterShadowMask(width, height);
  const tex = scene.textures.createCanvas(key, width, height);
  if (!tex) return key;
  const ctx = tex.getContext();
  ctx.fillStyle = `rgb(${WINTER_SHADOW.rgb.join(", ")})`;
  mask.rows.forEach((row, y) =>
    row.forEach((on, x) => {
      if (on) ctx.fillRect(x, y, 1, 1);
    }),
  );
  tex.refresh();
  return key;
}

function ensureWinterShadow(scene: Phaser.Scene, footWidth: number): string {
  const { width, height } = baseShadowSize(footWidth);
  return ensureWinterOval(scene, width, height);
}

/**
 * A soft shadow under a thing: `cx` the world x of its foot's middle, `footY` the world y
 * of its foot line (its sort line), `footWidth` how wide the foot is. The ellipse is
 * centred on the foot line, so its far half hides behind the thing and the near half
 * shows below it. Whole
 * pixels; returns the image for the caller to adopt (keep off the interface camera, and
 * destroy with the rest of the map's pictures).
 */
export function footShadow(
  scene: Phaser.Scene,
  cx: number,
  footY: number,
  footWidth: number,
  season?: Season,
): Phaser.GameObjects.Image {
  if (season === "winter") {
    const key = ensureWinterShadow(scene, footWidth);
    const { width, height } = baseShadowSize(footWidth);
    return scene.add
      .image(Math.round(cx - width / 2), Math.round(footY - height / 2), key)
      .setOrigin(0, 0)
      .setDepth(DEPTH.decal + 0.5);
  }
  const key = ensureShadow(scene, footWidth);
  const { width, height } = shadowShape(footWidth);
  return scene.add
    .image(Math.round(cx - width / 2), Math.round(footY - height / 2), key)
    .setOrigin(0, 0)
    .setDepth(DEPTH.decal + 0.5);
}
