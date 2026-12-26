import type { MapArtOptions } from "./mapart";
import { bakeAheadWork } from "./art-terrain";
import { spend, type Work } from "../core/work";
import type Phaser from "phaser";

/** Milliseconds of a frame given to the painting: while the player moves, and at rest or fading out. */
const MOVING_MS = 4;
const RESTING_MS = 8;

/** A way out of the map on screen: where it leads, and how far off it is now. */
export interface WayOut {
  map: string;
  far: number;
}

/**
 * Paints the ground of the maps next door while the player is still on this one (note 147 W3),
 * a few milliseconds a frame, so the first visit to a big map is as quick as the later ones.
 * The nearest way out comes first, and work begun for another waits. What is not done when the
 * player leaves is finished behind the fade.
 */
export class BakeAhead {
  /** The work of each map begun from here; undefined once there is no more to do. */
  private works = new Map<string, Work<void> | undefined>();

  constructor(
    private readonly scene: Phaser.Scene,
    private readonly ways: () => WayOut[],
    /** How a map would be drawn today, or undefined for one that is not outdoors. */
    private readonly options: (map: string) => MapArtOptions | undefined,
  ) {}

  /** The scene shows another map now. */
  reset(map: string): void {
    this.works = new Map([[map, undefined]]);
  }

  step(moving: boolean): void {
    let next: WayOut | undefined;
    for (const way of this.ways()) {
      const over = this.works.has(way.map) && !this.works.get(way.map);
      if (!over && (!next || way.far < next.far)) next = way;
    }
    if (!next) return;
    const work = this.works.get(next.map);
    if (!work) {
      const options = this.options(next.map);
      this.works.set(next.map, options && bakeAheadWork(this.scene, options));
    } else if (spend(work, moving ? MOVING_MS : RESTING_MS))
      this.works.set(next.map, undefined);
  }
}
