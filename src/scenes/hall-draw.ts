import {
  HALL_PLAQUE,
  HALL_REGIONS,
  HALL_WINDOWS,
  hallFronts,
  hallLamps,
  hallMarkKey,
  hallRegionKey,
  hallRegionStates,
  hallSeams,
  regionRect,
  SHARED_REGION,
} from "../core/hall-art";
import type { Hall } from "../core/bundles";
import { DEPTH, sortDepth } from "./depth";

/**
 * The village hall from its baked key frames (note 136 V6s1): each region's restored or ruined
 * picture by `Hall.completedRooms`, the seams, the fronts sorted by foot, the plaque's marks and,
 * when asked, the lit lamps. Used by the farm scene and by the story scene stage (note 144), so
 * `add` places one picture at a top left pixel and says nothing about which camera sees it.
 */

/** Over the ground layer's canvas (layer 0), under the next map layer (`mapart.ts`, 0.01 a layer). */
const HALL_PICTURE_DEPTH = 0.005;
/** The top of the south wall at the way out, in map pixels. */
const DOOR_WALL = 34 * 16;

type Add = (
  x: number,
  y: number,
  key: string,
  depth: number,
) => Phaser.GameObjects.Image | undefined;

export function paintHall(
  hall: Hall,
  lamps: boolean,
  add: Add,
  night?: (glass: Phaser.GameObjects.Image) => void,
): void {
  const states = hallRegionStates(
    new Set(hall.completedRooms.map((r) => r.id)),
  );
  // "shared" first (its picture has the room rects clear), the rooms over it, between the map's layers
  for (const r of [
    SHARED_REGION,
    ...HALL_REGIONS.filter((n) => n !== SHARED_REGION),
  ]) {
    const [x0, y0] = regionRect(r);
    add(x0!, y0!, hallRegionKey(r, states[r]!), DEPTH.map + HALL_PICTURE_DEPTH);
  }
  for (const s of hallSeams(states))
    add(s.x, s.y, s.key, DEPTH.map + HALL_PICTURE_DEPTH + 0.001);
  for (const f of hallFronts(states))
    add(f.x, f.y, f.key, sortDepth(f.foot - 4));
  // The door case over the way out (note 144, the lintel): a sill that cuts the south wall
  // open under the feet, and posts and a carved beam that are walked under. Drawn here so
  // the hall's story scenes show it too. The way out is tile (27, 33).
  add(429, DOOR_WALL, "carve-threshold-spring", DEPTH.decal);
  add(417, DOOR_WALL - 50, "carve-lintel-spring", sortDepth(DOOR_WALL + 6));
  if (night)
    for (const w of HALL_WINDOWS) {
      const glass = add(
        w.x,
        w.y,
        "int-kingdom-window-night",
        DEPTH.decal + 0.4,
      );
      if (glass) night(glass);
    }
  hall.rooms.slice(0, HALL_PLAQUE.spots.length).forEach((room, i) => {
    const [x, y] = HALL_PLAQUE.spots[i]!;
    add(
      x!,
      y!,
      hallMarkKey(i, hall.roomComplete(room.id)),
      DEPTH.map + HALL_PICTURE_DEPTH + 0.002,
    );
  });
  if (!lamps) return;
  for (const l of hallLamps(states))
    add(l.x, l.y, "int-kingdom-lamp-lit", DEPTH.decal + 0.45)?.setFlipX(l.flip);
}
