import Phaser from "phaser";
import {
  headTop,
  portraitKey,
  portraitOrigin,
  portraitPicture,
} from "../core/portrait";
import { bareBody, BODY_H, BODY_W, paintVillagers } from "./art-body";
import { villagerLook } from "../core/villager-look";
import { VILLAGER_IDLE_FRAME, villagerKey } from "./art-people";
import { COLOR, portraitWell } from "./ui-kit";

/**
 * The row a villager's skull starts on, measured on the bare body: hair and hats stand
 * higher by different amounts, and the face must not move with them.
 */
export function skullTop(scene: Phaser.Scene, id: string): number {
  const look = villagerLook(id);
  const image = look && bareBody(scene, look.body);
  const canvas = document.createElement("canvas");
  canvas.width = BODY_W;
  canvas.height = BODY_H;
  const ctx = canvas.getContext("2d", { willReadFrequently: true })!;
  if (image) ctx.drawImage(image, 0, 0);
  return headTop(ctx.getImageData(0, 0, BODY_W, BODY_H).data, BODY_W);
}

/**
 * A villager's portrait in a frame: their drawn 64x64 picture (note 15), or, for
 * those who have none yet, the head and shoulders of their sprite (note 102),
 * scaled up with nearest-neighbour filtering.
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
  const drawn = scene.textures.exists(portraitKey(id));
  const key = drawn ? portraitKey(id) : villagerKey(id);
  // Textures are global, but the farm scene may not have painted them yet.
  if (!scene.textures.exists(key)) paintVillagers(scene);
  scene.textures.get(key).setFilter(Phaser.Textures.FilterMode.NEAREST);
  // The well's frame is drawn at 1 unit per art pixel in small boxes (list rows), to leave room for the head,
  // and 4 in big ones. The crop fits the inside, so the frame never covers the face.
  const unit = boxPx >= 80 ? 4 : 1;
  const { well: bg, inner } = portraitWell(scene, x, y, boxPx, unit);
  const edge = (boxPx - inner) / 2;
  const { crop } = portraitPicture(id, inner, drawn, () => skullTop(scene, id));
  const o = portraitOrigin(x + edge, y + edge, inner, crop);
  const img = scene.add
    .image(o.x, o.y, key, drawn ? undefined : VILLAGER_IDLE_FRAME)
    .setOrigin(0)
    .setScale(o.scale)
    .setCrop(crop.x, crop.y, crop.w, crop.h);
  if (!met) img.setTint(COLOR.ink).setTintMode(Phaser.TintModes.FILL);
  return [bg, img];
}
