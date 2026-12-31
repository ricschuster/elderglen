import Phaser from "phaser";
import { rainLayers } from "../core/clock";
import { DEPTH } from "./depth";

/** The grey cast of a rainy day (note 129): a multiply and an additive rectangle, under the night layer. */
export type RainCast = readonly Phaser.GameObjects.Rectangle[];

/** The two rectangles, hidden until `showRainCast`. */
export function makeRainCast(scene: Phaser.Scene): RainCast {
  const { mul, add } = rainLayers();
  const layer = (c: number[], mode: number, depth: number) =>
    scene.add
      .rectangle(0, 0, 16, 16, (c[0]! << 16) | (c[1]! << 8) | c[2]!)
      .setOrigin(0)
      .setBlendMode(mode)
      .setVisible(false)
      .setDepth(depth);
  return [
    layer(
      mul.map((m) => Math.round(255 * m)),
      Phaser.BlendModes.MULTIPLY,
      DEPTH.night - 2,
    ),
    layer(add, Phaser.BlendModes.ADD, DEPTH.night - 1),
  ];
}

/** Lay the cast over `view`, the world rectangle the camera shows, or hide it. */
export function showRainCast(
  cast: RainCast,
  view: { x: number; y: number; width: number; height: number },
  on: boolean,
): void {
  for (const r of cast) {
    r.setVisible(on);
    if (on)
      r.setPosition(Math.floor(view.x) - 1, Math.floor(view.y) - 1).setSize(
        Math.ceil(view.width) + 2,
        Math.ceil(view.height) + 2,
      );
  }
}
