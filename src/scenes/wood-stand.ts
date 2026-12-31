import type Phaser from "phaser";
import { woodLook } from "../core/edgewoods";
import type { FarmMap } from "../core/map";
import { tileKey } from "../core/tilekey";

/**
 * A tree of the map's on a cell of the opened woods (note 165) stands as the woods drew it: off
 * the cell's middle and half of them mirrored, so no rows line up. A planted tree stands square.
 */
export function standAsWoods(
  image: Phaser.GameObjects.Image,
  map: FarmMap,
  x: number,
  y: number,
  planted?: boolean,
): Phaser.GameObjects.Image {
  if (planted || !map.openWoods.has(tileKey(x, y))) return image;
  const look = woodLook(x, y);
  image.x += look.dx;
  image.y += look.dy;
  return image.setFlipX(look.flip);
}
