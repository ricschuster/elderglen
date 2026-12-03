import type Phaser from "phaser";
import {
  splitRow,
  type TouchKind,
  TouchTracker,
  Wobbles,
} from "../core/touchmotion";

/** The first row with paint of each picture, by texture and frame, read once. */
const paintTops = new Map<string, number>();

/** The first row of `image`'s frame with a pixel not fully clear (0 if it cannot be read). */
function firstPaintedRow(image: Phaser.GameObjects.Image): number {
  const id = `${image.texture.key}:${String(image.frame.name)}`;
  const known = paintTops.get(id);
  if (known !== undefined) return known;
  let top = 0;
  const src = image.texture.getSourceImage();
  const f = image.frame;
  if (src instanceof HTMLCanvasElement || src instanceof HTMLImageElement) {
    const c = document.createElement("canvas");
    c.width = f.cutWidth;
    c.height = f.cutHeight;
    const ctx = c.getContext("2d");
    if (ctx) {
      ctx.drawImage(src, -f.cutX, -f.cutY);
      const px = ctx.getImageData(0, 0, c.width, c.height).data;
      const first = px.findIndex((v, i) => i % 4 === 3 && v > 0);
      top = first < 0 ? 0 : Math.floor(first / 4 / c.width);
    }
  }
  paintTops.set(id, top);
  return top;
}

/** The game object data key a touchable sprite carries: its touch key (note 119 step 11.7a). */
export const TOUCH_KEY_DATA = "touchKey";

interface Entry {
  image: Phaser.GameObjects.Image;
  kind: TouchKind;
  /** While it wobbles: the copy that draws the top part, the image cropped to the bottom. */
  top?: Phaser.GameObjects.Image;
}

/**
 * The rustle and shake of touched sprites (note 119 step 11.7a, look only). Sprites are
 * registered by a stable key (`w:x,y` a weed, `g:x,y` tall grass, `t:x,y` a tree, `b:x,y`
 * a tea bush, `wood:x,y` an edge wood tree), so a wobble carries on over a redraw. While
 * a sprite wobbles it is drawn in two parts: the image cropped to its bottom rows, which
 * stay put (a tree's trunk base never moves), and a copy cropped to its top rows, moved
 * sideways by whole pixels. Each frame only the sprites with a live wobble are touched.
 */
export class TouchMotion {
  private entries = new Map<string, Entry>();
  private wobbles = new Wobbles();
  private tracker = new TouchTracker();
  /** For look scripts: when set, the clock the wobbles read, in place of the scene's. */
  frozenAt?: number;

  /** `adopt` is called with each top part copy made (to keep it off the interface camera). */
  constructor(
    private readonly adopt: (
      image: Phaser.GameObjects.Image,
    ) => void = () => {},
  ) {}

  /** List a sprite under `key`. */
  register(
    key: string,
    image: Phaser.GameObjects.Image,
    kind: TouchKind,
  ): void {
    image.setData(TOUCH_KEY_DATA, key);
    const old = this.entries.get(key);
    if (old && old.image !== image) this.rest(old);
    this.entries.set(key, { image, kind });
  }

  /** Forget the sprites that were destroyed (a redraw or a new map). */
  prune(): void {
    for (const [key, e] of this.entries)
      if (!e.image.active) {
        this.rest(e);
        this.entries.delete(key);
      }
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

  /** Move the top parts of the live wobbles, and set the ones just ended back to rest. */
  update(now: number): void {
    if (this.wobbles.size === 0) return;
    const { moving, ended } = this.wobbles.step(this.frozenAt ?? now);
    for (const [key, dx] of moving) {
      const e = this.entries.get(key);
      if (!e?.image.active) {
        this.wobbles.drop(key);
        continue;
      }
      const top = e.top ?? this.split(e);
      top
        .setPosition(e.image.x + dx, e.image.y)
        .setAlpha(e.image.alpha)
        .setVisible(e.image.visible);
    }
    for (const key of ended) {
      const e = this.entries.get(key);
      if (e) this.rest(e);
    }
  }

  /** Crop the image to its bottom rows and make the copy that draws its top rows. */
  private split(e: Entry): Phaser.GameObjects.Image {
    const { image } = e;
    const w = image.frame.width;
    const h = image.frame.height;
    const row = splitRow(e.kind, h, firstPaintedRow(image));
    const top = image.scene.add
      .image(image.x, image.y, image.texture.key, image.frame.name)
      .setOrigin(image.originX, image.originY)
      .setFlipX(image.flipX)
      .setDepth(image.depth)
      .setCrop(0, 0, w, row);
    if (image.isTinted) top.setTint(image.tintTopLeft);
    this.adopt(top);
    image.setCrop(0, row, w, h - row);
    e.top = top;
    return top;
  }

  /** Back to one whole picture. */
  private rest(e: Entry): void {
    if (!e.top) return;
    e.top.destroy();
    e.top = undefined;
    if (e.image.active) e.image.setCrop();
  }
}
