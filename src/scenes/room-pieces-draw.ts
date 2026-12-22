import type Phaser from "phaser";
import {
  pieceKey,
  roomsOf,
  type RoomSetDef,
  type RoomsPlan,
} from "../core/interior-rooms";
import {
  lyingSortY,
  overlap,
  placePieces,
  type Box,
  type PlacedPiece,
} from "../core/room-pieces";
import { sortDepth } from "./depth";

/** The picture of a loaded texture, undefined when there is none. */
export const pictureOf = (
  scene: Phaser.Scene,
  key: string,
): HTMLImageElement | undefined =>
  scene.textures.exists(key)
    ? (scene.textures.get(key).getSourceImage() as HTMLImageElement)
    : undefined;

/** A plan's built-ins at their places, those with a loaded picture (note 142 F1). */
export const placedPieces = (
  scene: Phaser.Scene,
  plan: RoomsPlan,
  set: RoomSetDef,
): PlacedPiece[] =>
  placePieces(plan, (name) => pictureOf(scene, pieceKey(set.prefix, name)));

/** The depth of a person lying on a tile: over the bed built in there, on any map. */
export function lyingDepth(
  scene: Phaser.Scene,
  mapId: string,
  x: number,
  y: number,
): number {
  const rooms = roomsOf(mapId);
  const pieces = rooms ? placedPieces(scene, rooms.plan, rooms.set) : [];
  return sortDepth(lyingSortY(pieces, x, y));
}

/**
 * The part of a picture (`key`, filling `box`) that lies on a standing piece, cut to the piece's own
 * pixels and sorted `ahead` px in front of it. So light, night glass and hung lamps that were painted
 * over the furniture stay on it without covering a person before the wall. `onKey` is the piece's
 * picture as shown. The cut textures are made once and kept: they depend on the plans alone.
 */
export function cutOnto(
  scene: Phaser.Scene,
  key: string,
  box: Box,
  flip: boolean,
  on: PlacedPiece,
  onKey: string,
  ahead: number,
): Phaser.GameObjects.Image | undefined {
  const part = overlap(on, box);
  const pic = pictureOf(scene, key);
  const mask = pictureOf(scene, onKey);
  if (!part || !pic || !mask || on.sortY === undefined) return undefined;
  const cut = [
    "cut",
    key,
    flip,
    box.w,
    onKey,
    on.flip,
    box.x - on.x,
    box.y - on.y,
  ].join(":");
  if (!scene.textures.exists(cut)) {
    // In the picture's own pixels: a day patch is finer than the map.
    const sx = pic.width / box.w;
    const sy = pic.height / box.h;
    const texture = scene.textures.createCanvas(cut, part.w * sx, part.h * sy)!;
    const ctx = texture.getContext();
    ctx.imageSmoothingEnabled = false;
    const draw = (p: HTMLImageElement, at: Box, mirrored: boolean) => {
      ctx.save();
      ctx.scale(sx, sy);
      ctx.translate(at.x - part.x + (mirrored ? at.w : 0), at.y - part.y);
      if (mirrored) ctx.scale(-1, 1);
      ctx.drawImage(p, 0, 0, at.w, at.h);
      ctx.restore();
    };
    draw(pic, box, flip);
    ctx.globalCompositeOperation = "destination-in";
    draw(mask, on, on.flip);
    texture.refresh();
  }
  return scene.add
    .image(part.x, part.y, cut)
    .setOrigin(0, 0)
    .setDisplaySize(part.w, part.h)
    .setDepth(sortDepth(on.sortY + ahead));
}
