import type Phaser from "phaser";
import {
  pivotShift,
  type TouchKind,
  TouchTracker,
  Wobbles,
} from "../core/touchmotion";

/** The game object data key a touchable sprite carries: its touch key (note 119 step 11.7a). */
export const TOUCH_KEY_DATA = "touchKey";

interface Entry {
  image: Phaser.GameObjects.Image;
  kind: TouchKind;
  baseX: number;
  baseY: number;
  /** The pivot's offset from the sprite's origin, or undefined to turn about the origin. */
  pivot?: { x: number; y: number };
}

/**
 * The rustle and shake of touched sprites (note 119 step 11.7a, look only). Sprites are
 * registered by a stable key (`w:x,y` a weed, `g:x,y` tall grass, `t:x,y` a tree, `b:x,y`
 * a tea bush, `wood:x,y` an edge wood tree), so a wobble carries on over a redraw. Each
 * frame only the sprites with a live wobble are touched: angle about the pivot, the
 * origin moved so the pivot stays put.
 */
export class TouchMotion {
  private entries = new Map<string, Entry>();
  private wobbles = new Wobbles();
  private tracker = new TouchTracker();
  /** For look scripts: when set, the clock the wobbles read, in place of the scene's. */
  frozenAt?: number;

  /** `onFadedMove` redraws the faded trees' picture when one of them moves. */
  constructor(private readonly onFadedMove: () => void = () => {}) {}

  /**
   * List a sprite under `key`. `pivot` is the world point that stays put (a tree's trunk
   * base); without one the sprite turns about its origin (its foot, origin 0.5, 1).
   */
  register(
    key: string,
    image: Phaser.GameObjects.Image,
    kind: TouchKind,
    pivot?: { x: number; y: number },
  ): void {
    image.setData(TOUCH_KEY_DATA, key);
    this.entries.set(key, {
      image,
      kind,
      baseX: image.x,
      baseY: image.y,
      pivot: pivot && { x: pivot.x - image.x, y: pivot.y - image.y },
    });
  }

  /** Forget the sprites that were destroyed (a redraw or a new map). */
  prune(): void {
    for (const [key, e] of this.entries)
      if (!e.image.active) this.entries.delete(key);
  }

  /** Whether `key` is wobbling now. */
  moving(key: string): boolean {
    return this.wobbles.has(key);
  }

  /** The kind a key was registered as, if it was. */
  kindOf(key: string): TouchKind | undefined {
    return this.entries.get(key)?.kind;
  }

  /** Start the wobble of `key` now, if it is drawn (a chop, or a look script). */
  poke(key: string, now: number, dir: 1 | -1 = 1): void {
    const e = this.entries.get(key);
    if (e) this.wobbles.start(key, e.kind, this.frozenAt ?? now, dir);
  }

  /** The keys the player touches this frame: each one just entered starts its wobble. */
  touch(keys: Iterable<string>, now: number, dir: 1 | -1): void {
    for (const key of this.tracker.enter(keys)) this.poke(key, now, dir);
  }

  /** Move the sprites with a live wobble, and set the ones just ended back to rest. */
  update(now: number): void {
    if (this.wobbles.size === 0) return;
    const { moving, ended } = this.wobbles.step(this.frozenAt ?? now);
    let faded = false;
    for (const [key, angle] of moving) {
      const e = this.entries.get(key);
      if (!e?.image.active) {
        this.wobbles.drop(key);
        continue;
      }
      const { dx, dy } = e.pivot
        ? pivotShift(e.pivot, angle)
        : { dx: 0, dy: 0 };
      e.image.setAngle(angle).setPosition(e.baseX + dx, e.baseY + dy);
      if (e.image.alpha === 0) faded = true;
    }
    for (const key of ended) {
      const e = this.entries.get(key);
      if (!e?.image.active) continue;
      e.image.setAngle(0).setPosition(e.baseX, e.baseY);
      if (e.image.alpha === 0) faded = true;
    }
    if (faded) this.onFadedMove();
  }
}
