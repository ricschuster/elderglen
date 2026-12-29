import type Phaser from "phaser";
import { isFarmMap } from "../core/farmtypes";
import { WOOD_CANOPY_DATA } from "./art-terrain";
import { artAnchor } from "./art-anchors";
import type { FarmScene } from "./FarmScene";
import { soilLayerOf } from "./soil-layer";

/** A picture at least this tall can hide a person, so it thins out while it does. */
const TALL_PX = 40;

/**
 * The farm as it stands, for a scene played on the farm the player is on (note 148): the beds and crops, the
 * greenhouse, trees, stones, weeds and whatever else was placed, copied from the farm's own pictures. A visitor
 * used to talk over an empty yard, and a new player thought the crops were gone. Undefined on any other map, where
 * the caller draws the trees alone.
 */
export function copyFarmPictures(
  scene: Phaser.Scene,
  mapId: string,
): Phaser.GameObjects.Image[] | undefined {
  const farm = scene.scene.get("farm") as FarmScene;
  if (!isFarmMap(mapId) || farm.mapId !== mapId || !farm.sprites.length)
    return undefined;
  soilLayerOf(scene)?.sync(
    [...farm.state.farm.each()].map(({ x, y, plot }) => ({
      x,
      y,
      wet: plot.wateredToday,
    })),
  );
  const out: Phaser.GameObjects.Image[] = [];
  for (const from of farm.sprites) {
    // A tree faded over the player is held at alpha 0 while its see-through copy shows.
    if (!from.active || !from.visible) continue;
    const image = scene.add
      .image(from.x, from.y, from.texture.key, from.frame.name)
      .setOrigin(from.originX, from.originY)
      .setScale(from.scaleX, from.scaleY)
      .setFlip(from.flipX, from.flipY)
      .setBlendMode(from.blendMode)
      .setAlpha(from.alpha || 1)
      .setDepth(from.depth);
    if (from.isTinted) image.setTint(from.tintTopLeft);
    if (from.originY === 1 && image.height >= TALL_PX)
      image.setData(
        WOOD_CANOPY_DATA,
        artAnchor(from.texture.key)?.[1] ?? image.height - 1,
      );
    out.push(image);
  }
  return out;
}
