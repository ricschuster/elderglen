import type Phaser from "phaser";
import {
  combinedOffset,
  splitRow,
  swayKindOf,
  type TouchKind,
  TouchTracker,
  Wobbles,
} from "../core/touchmotion";

/**
 * The wind (note 119 step 11.7b): whether a gust blows at a time, and the lean in whole
 * pixels of a sprite whose foot is at a map pixel (`WindField` in `src/core/ambient.ts`).
 */
export interface SwaySource {
  live(t: number): boolean;
  sway(t: number, x: number, y: number, kind: "tree" | "grass"): number;
}

/** The part of the world on screen, in map pixels: the sway moves only what is in it. */
export interface View {
  x: number;
  y: number;
  width: number;
  height: number;
}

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
  /** While it moves: the copy that draws the top part, the image cropped to the bottom. */
  top?: Phaser.GameObjects.Image;
  /** The top part's offset now (whole pixels), while split. */
  dx?: number;
}

/**
 * The rustle and shake of touched sprites (note 119 step 11.7a, look only). Sprites are
 * registered by a stable key (`w:x,y` a weed, `g:x,y` tall grass, `t:x,y` a tree, `b:x,y`
 * a tea bush, `wood:x,y` an edge wood tree), so a wobble carries on over a redraw. While
 * a sprite wobbles it is drawn in two parts: the image cropped to its bottom rows, which
 * stay put (a tree's trunk base never moves), and a copy cropped to its top rows, moved
 * sideways by whole pixels. Each frame only the sprites with a live wobble are touched.
 *
 * The wind's sway (step 11.7b) adds its own offset to the same top part: while a gust
 * blows, the registered sprites on screen get the wind's lean added to any wobble. In the
 * calm, and with no wobble, `update` does nothing. A sprite is split only while its
 * offset is not 0 (or it wobbles), and its top part is moved only when the whole pixel
 * offset changes.
 */
export class TouchMotion {
  private entries = new Map<string, Entry>();
  private wobbles = new Wobbles();
  private tracker = new TouchTracker();
  /** The keys drawn split now (moving, or wobbling through 0). */
  private splitKeys = new Set<string>();
  /** The wind, on a farm with the glimpse art on; undefined elsewhere (no sway). */
  private wind?: SwaySource;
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

  /** Set the wind (step 11.7b), or none: a new map, another season, glimpse art off. */
  setWind(wind: SwaySource | undefined): void {
    this.wind = wind;
  }

  /**
   * Move the top parts of the live wobbles plus the wind's lean on the sprites in `view`,
   * and set the ones back at rest whole again.
   */
  update(now: number, view?: View): void {
    const t = this.frozenAt ?? now;
    const gust = this.wind?.live(t) ?? false;
    if (this.wobbles.size === 0 && !gust && this.splitKeys.size === 0) return;
    const { moving, ended } =
      this.wobbles.size > 0 ? this.wobbles.step(t) : { moving: [], ended: [] };
    const want = new Map<string, number>(moving);
    if (gust && this.wind)
      for (const [key, e] of this.entries) {
        const { x, y } = e.image;
        if (
          view &&
          (x < view.x - 48 ||
            x > view.x + view.width + 48 ||
            y < view.y - 16 ||
            y > view.y + view.height + 112)
        )
          continue;
        const lean = this.wind.sway(t, x, y, swayKindOf(e.kind));
        if (lean !== 0 || want.has(key))
          want.set(key, combinedOffset(want.get(key) ?? 0, lean));
      }
    for (const key of ended) if (!want.has(key)) this.restKey(key);
    for (const [key, dx] of want) {
      const e = this.entries.get(key);
      if (!e?.image.active) {
        this.wobbles.drop(key);
        continue;
      }
      if (dx === 0 && !this.wobbles.has(key)) {
        this.restKey(key);
        continue;
      }
      const top = e.top ?? this.split(e, key);
      if (e.dx !== dx) top.setPosition(e.image.x + dx, e.image.y);
      e.dx = dx;
      top.setAlpha(e.image.alpha).setVisible(e.image.visible);
    }
    // Split last frame but neither wobbling nor leaning now: whole again.
    for (const key of [...this.splitKeys])
      if (!want.has(key)) this.restKey(key);
  }

  private restKey(key: string): void {
    const e = this.entries.get(key);
    if (e) this.rest(e);
    this.splitKeys.delete(key);
  }

  /** Crop the image to its bottom rows and make the copy that draws its top rows. */
  private split(e: Entry, key: string): Phaser.GameObjects.Image {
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
    e.dx = undefined;
    this.splitKeys.add(key);
    return top;
  }

  /** Back to one whole picture. */
  private rest(e: Entry): void {
    if (!e.top) return;
    e.top.destroy();
    e.top = undefined;
    e.dx = undefined;
    if (e.image.active) e.image.setCrop();
  }
}
