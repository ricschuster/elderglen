// The beach ring on the farm (note 113): toadstools edged with shells (note 143 A1).
import type Phaser from "phaser";
import { DEPTH } from "./depth";

/** Draw the ring around a tile's middle; it lies flat, under everyone. */
export function drawRing(
  scene: Phaser.Scene,
  tile: { x: number; y: number },
  ts: number,
  season: string,
): Phaser.GameObjects.Image | undefined {
  const winter = "story-prop-fairyring-winter";
  const key =
    season === "winter" && scene.textures.exists(winter)
      ? winter
      : "story-prop-fairyring";
  if (!scene.textures.exists(key)) return undefined;
  return scene.add
    .image((tile.x + 0.5) * ts, (tile.y + 0.5) * ts, key)
    .setDepth(DEPTH.decal);
}
