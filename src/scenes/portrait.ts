import Phaser from "phaser";
import { portraitOrigin, PORTRAIT_CROP } from "../core/portrait";
import { paintVillagers } from "./art-body";
import { VILLAGER_IDLE_FRAME, villagerKey } from "./art-people";
import { COLOR, portraitWell } from "./ui-kit";

/**
 * A crude villager portrait (note 102): the head and shoulders of the
 * villager's sprite, scaled up with nearest-neighbour filtering, in a frame.
 * Unmet people get a flat dark silhouette. Returns every object it made so
 * the caller can track and destroy them.
 */
export function addPortrait(
  scene: Phaser.Scene,
  id: string,
  x: number,
  y: number,
  boxPx: number,
  met: boolean,
): Phaser.GameObjects.GameObject[] {
  const key = villagerKey(id);
  // Textures are global, but the farm scene may not have painted them yet.
  if (!scene.textures.exists(key)) paintVillagers(scene);
  scene.textures.get(key).setFilter(Phaser.Textures.FilterMode.NEAREST);
  // The well's frame is drawn at 2 units per art pixel in small boxes (list rows) and 4 in big ones,
  // and the sprite crop fits the inside, so the frame never covers the face.
  const unit = boxPx >= 80 ? 4 : 2;
  const { well: bg, inner } = portraitWell(scene, x, y, boxPx, unit);
  const edge = (boxPx - inner) / 2;
  const o = portraitOrigin(x + edge, y + edge, inner);
  const img = scene.add
    .image(o.x, o.y, key, VILLAGER_IDLE_FRAME)
    .setOrigin(0)
    .setScale(o.scale)
    .setCrop(
      PORTRAIT_CROP.x,
      PORTRAIT_CROP.y,
      PORTRAIT_CROP.w,
      PORTRAIT_CROP.h,
    );
  if (!met) img.setTint(COLOR.ink).setTintMode(Phaser.TintModes.FILL);
  return [bg, img];
}
