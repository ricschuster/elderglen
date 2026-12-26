import type Phaser from "phaser";
import { POOL_WARM } from "../core/clock";

/** The round pool of warm light stamped into the light map (note 129). */
export const POOL_KEY = "night-pool";

/** Makes the pool's picture once. */
export function poolTexture(scene: Phaser.Scene): void {
  if (scene.textures.exists(POOL_KEY)) return;
  const n = 128;
  const c = scene.textures.createCanvas(POOL_KEY, n, n)!;
  const ctx = c.getContext();
  const img = ctx.createImageData(n, n);
  for (let y = 0; y < n; y++)
    for (let x = 0; x < n; x++) {
      const r = Math.hypot(x + 0.5 - n / 2, y + 0.5 - n / 2) / (n / 2);
      const t = Math.min(Math.max((r - 0.35) / 0.65, 0), 1);
      const v = 1 - t * t * (3 - 2 * t);
      const i = (y * n + x) * 4;
      img.data[i] = POOL_WARM[0] * v;
      img.data[i + 1] = POOL_WARM[1] * v;
      img.data[i + 2] = POOL_WARM[2] * v;
      img.data[i + 3] = 255;
    }
  ctx.putImageData(img, 0, 0);
  c.refresh();
}
