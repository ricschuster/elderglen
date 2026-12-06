import type Phaser from "phaser";
import type { Season } from "../core/calendar";
import type { Region } from "../core/map";
import {
  WHEEL_FRAMES,
  WHEEL_REGION,
  wheelFrame,
  wheelKey,
} from "../core/millwheel";
import { footOrigin } from "./ambient";
import { sortDepth } from "./depth";

/**
 * The sawmill's turning water wheel (note 126, WH1 and WH2), look only: one picture in the
 * map's `mill-wheel` region, swapped through the loop's frames. Anchored at the region's
 * bottom left corner, sorted by that row (below the sawmill's foot), so it draws over the
 * water and over the sawmill's east corner post, where its bearing block is bolted on.
 * Without the sheet or the region nothing is made.
 */
export class MillWheel {
  private image?: Phaser.GameObjects.Image;
  private frame = -1;
  private season: Season = "spring";

  constructor(
    private readonly adopt: (
      image: Phaser.GameObjects.Image,
    ) => void = () => {},
  ) {}

  /** A new map: drop the old picture and make this map's, if it has the region and the art. */
  load(
    scene: Phaser.Scene,
    regions: readonly Region[],
    ts: number,
    season: Season,
  ): void {
    this.image?.destroy();
    this.image = undefined;
    this.frame = -1;
    this.season = season;
    const at = regions.find((r) => r.id === WHEEL_REGION);
    const key = wheelKey(0, season);
    if (!at || !scene.textures.exists(key)) return;
    const footY = (at.y + at.h) * ts;
    this.image = footOrigin(
      scene.add.image(at.x * ts, footY, key),
      key,
    ).setDepth(sortDepth(footY));
    this.adopt(this.image);
  }

  update(now: number): void {
    const image = this.image;
    if (!image?.active) return;
    const f = wheelFrame(now, WHEEL_FRAMES);
    if (f === this.frame) return;
    this.frame = f;
    image.setTexture(wheelKey(f, this.season));
  }
}
