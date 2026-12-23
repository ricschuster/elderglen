// Lying in bed for the sleep and wake fades (note 134): the farmer stands behind a copy of the bed's lower
// part, so the head lies on the pillow under the cover. No pose of its own.
import type Phaser from "phaser";
import { furnitureById, footprintSize } from "../core/furniture";
import { furnitureFrame } from "../core/furnitureart";
import type { BedPiece } from "../core/homes";
import { sortDepth } from "./depth";

/** How high the cover reaches above the bed's foot, in pixels of each bed picture; the rest is pillow and head board. */
const COVER_PX: Record<string, number> = {
  "oak-bed": 23,
  "quilt-bed": 20,
  "stone-bed": 19,
  "canopy-bed": 17,
  "grown-bed": 22,
};
/** From the farmer's feet up to the chin, in pixels. */
const CHIN_PX = 12;

/** Where the farmer's feet go and the picture of the cover over them, or undefined for a bed with no picture. */
export function tuckIn(
  scene: Phaser.Scene,
  bed: BedPiece,
  ts: number,
):
  | { at: { x: number; y: number }; cover: Phaser.GameObjects.Image }
  | undefined {
  const def = furnitureById(bed.id);
  const frame =
    def &&
    furnitureFrame(def.id, bed.rot, (k) => scene.textures.exists(k), false);
  if (!def || !frame) return undefined;
  const pic = scene.textures.get(frame.key).getSourceImage();
  const foot = (bed.y + footprintSize(def, bed.rot)[1]) * ts;
  const top = foot - (COVER_PX[def.id] ?? 20);
  const cover = scene.add
    .image(bed.x * ts + pic.width / 2, foot, frame.key)
    .setOrigin(0.5, 1)
    .setFlipX(frame.flipX)
    .setCrop(0, top - (foot - pic.height), pic.width, foot - top)
    .setDepth(sortDepth(foot) + 0.05);
  return { at: { x: (bed.x + 0.5) * ts + 1, y: top + CHIN_PX }, cover };
}
