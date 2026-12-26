import Phaser from "phaser";
import { POOL_WARM, SOFT_POOL, softPoolAlpha } from "../core/clock";
import type { Glow } from "../core/lights";

/** The round pool of warm light added to the light map (note 129). */
export const POOL_KEY = "night-pool";
/** The scenery's soft pool, white, tinted and laid over the light map (note 147 A6c). */
const SOFT_KEY = "night-pool-soft";

/** Makes the two pools' pictures once. */
export function poolTexture(scene: Phaser.Scene): void {
  const pools = [
    [POOL_KEY, (v: number) => [...POOL_WARM.map((c) => c * v), 255]],
    [SOFT_KEY, (v: number) => [255, 255, 255, v * 255]],
  ] as const;
  for (const [key, colour] of pools) {
    if (scene.textures.exists(key)) continue;
    const n = 128;
    const c = scene.textures.createCanvas(key, n, n)!;
    const ctx = c.getContext();
    const img = ctx.createImageData(n, n);
    for (let y = 0; y < n; y++)
      for (let x = 0; x < n; x++) {
        const r = Math.hypot(x + 0.5 - n / 2, y + 0.5 - n / 2) / (n / 2);
        const t = Math.min(Math.max((r - 0.35) / 0.65, 0), 1);
        img.data.set(colour(1 - t * t * (3 - 2 * t)), (y * n + x) * 4);
      }
    ctx.putImageData(img, 0, 0);
    c.refresh();
  }
}

const hex = (colour: readonly number[]): number =>
  colour.reduce((out, v) => out * 256 + Math.round(255 * v), 0);

/** The arguments of `RenderTexture.stamp` for one light, at a night depth. */
export function poolStamp(
  light: Pick<Glow, "soft" | "colour">,
  depth: number,
  x: number,
  y: number,
  scale: number,
): [string, undefined, number, number, Phaser.Types.Textures.StampConfig] {
  return light.soft
    ? [
        SOFT_KEY,
        undefined,
        x,
        y,
        {
          scale,
          alpha: softPoolAlpha(depth),
          tint: hex(light.colour ?? SOFT_POOL),
        },
      ]
    : [POOL_KEY, undefined, x, y, { scale, blendMode: Phaser.BlendModes.ADD }];
}
