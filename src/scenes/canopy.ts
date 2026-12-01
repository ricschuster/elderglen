import type Phaser from "phaser";
import {
  behindCanopy,
  canopyRect,
  type CanopyRect,
  canopyTiles,
} from "../core/treeart";
import { tileKey } from "../core/tilekey";

/** How see-through a big tree's canopy is while the player stands behind it (note 119 decision 4). */
export const CANOPY_FADE_ALPHA = 0.4;

/** Pixels above a sprite's bottom where "behind" starts: the line `tileDepth` sorts by. */
const DEPTH_LINE_UP = 4;

interface Canopy {
  image: Phaser.GameObjects.Image;
  rect: CanopyRect;
}

/**
 * The big tree sprites that fade when the player's feet are behind them (note 119
 * decision 4). Each canopy is listed under every tile its area touches, so a frame
 * looks up only the canopies over the feet's tile, not every tree on the map. The
 * alpha changes only when the set behind changes.
 */
export class CanopyFade {
  private byTile = new Map<string, Canopy[]>();
  private faded = new Set<Canopy>();

  /** Forget every canopy: the sprites are about to be destroyed and redrawn. */
  clear(): void {
    this.byTile.clear();
    this.faded.clear();
  }

  /**
   * List a sprite drawn with origin (0.5, 1). `anchorY` is its trunk base row in the
   * picture's pixels (`artAnchor`); the area ends at that row, or at the depth line if
   * that is higher, so a figure drawn in front never fades the tree.
   */
  add(
    image: Phaser.GameObjects.Image,
    anchorY: number,
    tileSize: number,
  ): void {
    const h = image.height;
    const baseUp = Math.max(h - anchorY, DEPTH_LINE_UP);
    const rect = canopyRect(image.x, image.y, image.width, h, baseUp);
    const canopy = { image, rect };
    for (const [x, y] of canopyTiles(rect, tileSize)) {
      const key = tileKey(x, y);
      const list = this.byTile.get(key);
      if (list) list.push(canopy);
      else this.byTile.set(key, [canopy]);
    }
  }

  /** Fade the canopies the feet at (`x`, `y`) are behind and restore the rest. */
  update(x: number, y: number, tileSize: number): void {
    const near =
      this.byTile.get(
        tileKey(Math.floor(x / tileSize), Math.floor(y / tileSize)),
      ) ?? [];
    const now = new Set<Canopy>();
    for (const c of near) if (behindCanopy(c.rect, x, y)) now.add(c);
    for (const c of this.faded) if (!now.has(c)) c.image.setAlpha(1);
    for (const c of now)
      if (!this.faded.has(c)) c.image.setAlpha(CANOPY_FADE_ALPHA);
    this.faded = now;
  }
}
