import type Phaser from "phaser";
import {
  baseShadowSize,
  GROUND_SHADOW,
  stripShadowMask,
  ovalShadowMask,
} from "../core/shadow";
import { DEPTH } from "./depth";

/**
 * Soft ground shadows (note 119 step 12.20; step 12.17 puts the same under boulders,
 * stumps and the bin; note 120 package 33b makes them one look in every season). A
 * translucent dark violet blue laid over whatever ground is below, so it reads dark green
 * on grass and lilac grey on snow. Trees get an oval with a ragged edge, buildings and
 * big objects a strip fading from the wall. One small canvas picture per size, made
 * once; it draws flat on the ground and under every standing thing.
 */

/** Draw a winter mask into a canvas texture: blue grey, translucent by the cell's strength. */
function shadowTexture(
  scene: Phaser.Scene,
  key: string,
  mask: ReturnType<typeof ovalShadowMask>,
): string {
  const tex = scene.textures.createCanvas(key, mask.width, mask.height);
  if (!tex) return key;
  const ctx = tex.getContext();
  const rgb = GROUND_SHADOW.rgb.join(", ");
  mask.rows.forEach((row, y) =>
    row.forEach((v, x) => {
      if (v <= 0) return;
      ctx.fillStyle = `rgba(${rgb}, ${(v * GROUND_SHADOW.alpha).toFixed(3)})`;
      ctx.fillRect(x, y, 1, 1);
    }),
  );
  tex.refresh();
  return key;
}

/** Make the oval of `width` by `height` (blue grey, ragged rim); returns its key. */
export function ensureShadowOval(
  scene: Phaser.Scene,
  width: number,
  height: number,
): string {
  const key = `shadow-ground-oval-${width}x${height}`;
  if (scene.textures.exists(key)) return key;
  return shadowTexture(scene, key, ovalShadowMask(width, height));
}

/** Make the strip of `width` by `height` (fades away from the wall); returns its key. */
function ensureShadowStrip(
  scene: Phaser.Scene,
  width: number,
  height: number,
): string {
  const key = `shadow-ground-strip-${width}x${height}`;
  if (scene.textures.exists(key)) return key;
  return shadowTexture(scene, key, stripShadowMask(width, height));
}

function ensureStripShadow(scene: Phaser.Scene, footWidth: number): string {
  const { width, height } = baseShadowSize(footWidth);
  return ensureShadowStrip(scene, width, height);
}

/**
 * A soft shadow under a thing: `cx` the world x of its foot's middle, `footY` the world y
 * of its foot line (its sort line), `footWidth` how wide the foot is. The strip is
 * centred on the foot line, so its upper half hides behind the thing and the lower half
 * shows below it. Whole pixels; returns the image for the caller to adopt (keep off the
 * interface camera, and destroy with the rest of the map's pictures).
 */
export function footShadow(
  scene: Phaser.Scene,
  cx: number,
  footY: number,
  footWidth: number,
): Phaser.GameObjects.Image {
  const { width, height } = baseShadowSize(footWidth);
  return scene.add
    .image(
      Math.round(cx - width / 2),
      Math.round(footY - height / 2),
      ensureStripShadow(scene, footWidth),
    )
    .setOrigin(0, 0)
    .setDepth(DEPTH.decal + 0.5);
}
