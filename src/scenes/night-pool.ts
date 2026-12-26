import Phaser from "phaser";
import {
  POOL_WARM,
  SNOW_POOL_REACH,
  SOFT_POOL,
  softPoolAlpha,
} from "../core/clock";
import type { Glow } from "../core/lights";

/** The round pool of warm light added to the light map (note 129). */
export const POOL_KEY = "night-pool";
/** The scenery's soft pool, white, tinted and laid over the light map (note 147 A6c). */
const SOFT_KEY = "night-pool-soft";
/** On a key: the same pool for snow, falling off from its very middle, so that no disc shows. */
const SNOW = "-snow";

/** Makes the two pools' pictures once. */
export function poolTexture(scene: Phaser.Scene): void {
  const pools = [
    [POOL_KEY, (v: number) => [...POOL_WARM.map((c) => c * v), 255]],
    [SOFT_KEY, (v: number) => [255, 255, 255, v * 255]],
  ] as const;
  for (const [key, colour, snow] of pools.flatMap(
    ([k, c]) =>
      [
        [k, c, false],
        [k + SNOW, c, true],
      ] as const,
  )) {
    if (scene.textures.exists(key)) continue;
    const n = 128;
    const c = scene.textures.createCanvas(key, n, n)!;
    const ctx = c.getContext();
    const img = ctx.createImageData(n, n);
    for (let y = 0; y < n; y++)
      for (let x = 0; x < n; x++) {
        const r = Math.hypot(x + 0.5 - n / 2, y + 0.5 - n / 2) / (n / 2);
        const from = snow ? 0 : 0.35;
        const t = Math.min(Math.max((r - from) / (1 - from), 0), 1);
        const v = 1 - t * t * (3 - 2 * t);
        img.data.set(colour(snow ? v ** 1.4 : v), (y * n + x) * 4);
      }
    ctx.putImageData(img, 0, 0);
    c.refresh();
  }
}

const hex = (colour: readonly number[]): number =>
  colour.reduce((out, v) => out * 256 + Math.round(255 * v), 0);

/** The arguments of `RenderTexture.stamp` for one light, at a night depth; `snow` when it lies on snow. */
export function poolStamp(
  light: Pick<Glow, "soft" | "colour" | "strength">,
  depth: number,
  x: number,
  y: number,
  size: number,
  snow = false,
): [string, undefined, number, number, Phaser.Types.Textures.StampConfig] {
  const scale = snow ? size * SNOW_POOL_REACH : size;
  const end = snow ? SNOW : "";
  return light.soft
    ? [
        SOFT_KEY + end,
        undefined,
        x,
        y,
        {
          scale,
          alpha: softPoolAlpha(depth) * (light.strength ?? 1),
          tint: hex(light.colour ?? SOFT_POOL),
        },
      ]
    : [
        POOL_KEY + end,
        undefined,
        x,
        y,
        { scale, blendMode: Phaser.BlendModes.ADD },
      ];
}
