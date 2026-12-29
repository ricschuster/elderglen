import type Phaser from "phaser";
import { CROWN, type CrownLean, crownStill } from "../core/ambient";
import {
  crownBands,
  type Band,
  bendBands,
  combinedOffset,
  splitRow,
  swayKindOf,
  type TouchKind,
  TouchTracker,
  Wobbles,
} from "../core/touchmotion";
import { treePartKeys } from "../core/treeart";

/**
 * The wind (note 119 step 11.7b): whether a gust blows at a time, and the lean in whole
 * pixels of a sprite whose foot is at a map pixel (`WindField` in `src/core/ambient.ts`).
 */
export interface SwaySource {
  live(t: number): boolean;
  sway(t: number, x: number, y: number, kind: "tree" | "grass"): number;
  crown(t: number, x: number, y: number, weather?: string): CrownLean;
}

/** The part of the world on screen, in map pixels: the sway moves only what is in it. */
export interface View {
  x: number;
  y: number;
  width: number;
  height: number;
}

/** The first and last rows with paint of each picture, by texture and frame, read once. */
const paintRows = new Map<string, [number, number]>();

/**
 * The first and last rows of a texture frame with a pixel not fully clear (the whole
 * frame if it cannot be read).
 */
function paintedRows(
  texture: Phaser.Textures.Texture,
  frame: Phaser.Textures.Frame,
): [number, number] {
  const id = `${texture.key}:${String(frame.name)}`;
  const known = paintRows.get(id);
  if (known !== undefined) return known;
  let rows: [number, number] = [0, frame.cutHeight - 1];
  const src = texture.getSourceImage();
  if (src instanceof HTMLCanvasElement || src instanceof HTMLImageElement) {
    const c = document.createElement("canvas");
    c.width = frame.cutWidth;
    c.height = frame.cutHeight;
    const ctx = c.getContext("2d", { willReadFrequently: true });
    if (ctx) {
      ctx.drawImage(src, -frame.cutX, -frame.cutY);
      const px = ctx.getImageData(0, 0, c.width, c.height).data;
      const first = px.findIndex((v, i) => i % 4 === 3 && v > 0);
      let last = -1;
      for (let i = px.length - 1; i >= 0; i -= 4)
        if (px[i]! > 0) {
          last = (i - 3) / 4;
          break;
        }
      if (first >= 0)
        rows = [Math.floor(first / 4 / c.width), Math.floor(last / c.width)];
    }
  }
  paintRows.set(id, rows);
  return rows;
}

/**
 * One piece of a split sprite, for the fade layer to stamp: rows `from` to `to - 1` of
 * texture `key`, moved `dx` whole pixels sideways from where the sprite stands.
 */
export interface Part {
  key: string;
  from: number;
  to: number;
  dx: number;
}

/** The game object data key a touchable sprite carries: its touch key (note 119 step 11.7a). */
export const TOUCH_KEY_DATA = "touchKey";

/**
 * How a sprite bends (note 119 step 12.19): the texture its still part draws (a grown
 * tree's trunk picture, or its own picture cropped to the rows under the bend), the
 * texture its bands come from (the tree's crown picture, or its own), and the rows the
 * bend runs over, the last of which stays put.
 */
interface Bend {
  rest: string;
  still: string;
  moving: string;
  top: number;
  bottom: number;
  /** The tree's two pictures: the still part is whole and every band is drawn. */
  parts: boolean;
}

/**
 * What a sprite may add to how it bends: `row`, the bend's still bottom row in place of
 * the kind's share, `hung`, pictures lying on it (a tree's fruit) that move with it, and
 * `crown` for a young tree, which moves in the wind as a tree does (a grown one, kind
 * "tree", always does).
 */
export interface BendOptions {
  row?: number;
  crown?: boolean;
  hung?: readonly Phaser.GameObjects.Image[];
}

/**
 * The texture key of `image`'s picture with `hung` drawn on it, made on first use: while
 * a fruit tree bends, its fruit is part of the picture the bands are cut from.
 */
function hungKey(
  image: Phaser.GameObjects.Image,
  hung: readonly Phaser.GameObjects.Image[],
): string {
  const key = `${image.texture.key}-hung-${hung.length}`;
  const textures = image.scene.textures;
  if (textures.exists(key)) return key;
  const { width, height } = image.frame;
  const canvas = textures.createCanvas(key, width, height);
  if (!canvas) return image.texture.key;
  const ctx = canvas.getContext();
  const left = image.x - image.displayOriginX;
  const top = image.y - image.displayOriginY;
  for (const p of [image, ...hung]) {
    const f = p.frame;
    ctx.drawImage(
      f.source.image as CanvasImageSource,
      f.cutX,
      f.cutY,
      f.cutWidth,
      f.cutHeight,
      p.x - p.displayOriginX - left,
      p.y - p.displayOriginY - top,
      f.cutWidth,
      f.cutHeight,
    );
  }
  canvas.refresh();
  return key;
}

interface Entry {
  image: Phaser.GameObjects.Image;
  kind: TouchKind;
  opts: BendOptions;
  /** While it moves: how it bends, and the copies that draw its moving bands. */
  bend?: Bend;
  bands: Phaser.GameObjects.Image[];
  /** The rows each band copy draws now, and its offset. */
  layout: Band[];
  /** Split for a lean in the wind, not a shake. */
  leaning?: boolean;
  /** The pose drawn now, while split: the pieces are laid out only when it changes. */
  pose?: string;
}

/**
 * The rustle and shake of touched sprites (note 119 step 11.7a, look only). Sprites are
 * registered by a stable key (`w:x,y` a weed, `g:x,y` tall grass, `t:x,y` a tree, `b:x,y`
 * a tea bush, `wood:x,y` an edge wood tree), so a wobble carries on over a redraw. While
 * a sprite wobbles it is drawn in two parts: the image cropped to its bottom rows, which
 * stay put (a tree's trunk base never moves), and a copy cropped to its top rows, moved
 * sideways by whole pixels. Each frame only the sprites with a live wobble are touched.
 *
 * The wind (step 11.7b) moves the same top part: while a gust blows, the weeds, tufts and
 * bushes on screen get its lean added to any wobble. Trees have their own slow 1 px crown
 * lean (`WindField.crown`, note 146 G9), in calm weather too; a shake takes its place.
 * A sprite is split only while it is out of its rest pose, and its pieces are laid out
 * only when the pose changes.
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
    opts: BendOptions = {},
  ): void {
    image.setData(TOUCH_KEY_DATA, key);
    const old = this.entries.get(key);
    if (old && old.image !== image) this.rest(old);
    this.entries.set(key, { image, kind, opts, bands: [], layout: [] });
  }

  /** Forget the sprites that were destroyed or are `gone` (a redraw or a new map). */
  prune(gone?: ReadonlySet<unknown>): void {
    for (const [key, e] of this.entries)
      if (!e.image.active || gone?.has(e.image)) {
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

  /** Draw `key` whole again now, before its picture is changed. */
  settle(key: string): void {
    this.wobbles.drop(key);
    this.restKey(key);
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
   * Move the top parts of the live wobbles and the wind's lean on the sprites in `view`,
   * and set the ones back at rest whole again.
   */
  update(
    now: number,
    view?: View,
    weather?: string,
  ): Phaser.GameObjects.Image[] {
    const changed: Phaser.GameObjects.Image[] = [];
    const t = this.frozenAt ?? now;
    const wind = this.wind;
    if (this.wobbles.size === 0 && !wind && this.splitKeys.size === 0)
      return changed;
    const { moving, ended } =
      this.wobbles.size > 0 ? this.wobbles.step(t) : { moving: [], ended: [] };
    // The offset of the top part; a tree leaning in the wind also its middle's.
    const want = new Map<string, { dx: number; mid?: number }>();
    for (const [key, dx] of moving) want.set(key, { dx });
    if (wind) {
      const gust = wind.live(t);
      for (const [key, e] of this.entries) {
        const tree = e.kind === "tree" || e.opts.crown === true;
        if (!tree && !gust) continue;
        const { x, y } = e.image;
        if (
          view &&
          (x < view.x - 48 ||
            x > view.x + view.width + 48 ||
            y < view.y - 16 ||
            y > view.y + view.height + 112)
        )
          continue;
        const wobble = want.get(key);
        if (tree) {
          // A shake is the whole move; a bare winter crown stands still.
          if (wobble || crownStill(e.bend?.rest ?? e.image.texture.key))
            continue;
          const lean = wind.crown(t, x, y, weather);
          // A young tree is too small for a middle band.
          if (lean.top !== 0)
            want.set(key, {
              dx: lean.top,
              mid: e.kind === "tree" ? lean.mid : 0,
            });
        } else {
          const lean = wind.sway(t, x, y, swayKindOf(e.kind));
          if (lean !== 0 || wobble)
            want.set(key, { dx: combinedOffset(wobble?.dx ?? 0, lean) });
        }
      }
    }
    for (const key of ended) if (!want.has(key)) this.restKey(key, changed);
    for (const [key, { dx, mid }] of want) {
      const e = this.entries.get(key);
      if (!e?.image.active) {
        this.wobbles.drop(key);
        continue;
      }
      if (dx === 0 && !this.wobbles.has(key)) {
        this.restKey(key, changed);
        continue;
      }
      // A shake draws a grown tree from its two pictures, a lean from the one.
      const leaning = mid !== undefined;
      if (e.bend && e.leaning !== leaning) this.rest(e);
      if (!e.bend) this.split(e, key, leaning);
      const pose = `${dx},${mid ?? "bend"}`;
      if (e.pose !== pose) {
        const { top, bottom } = e.bend!;
        this.layout(
          e,
          mid === undefined
            ? bendBands(top, bottom, dx)
            : crownBands(top, bottom, dx, mid, CROWN.topShare, CROWN.stillFrom),
        );
        e.pose = pose;
        changed.push(e.image);
      }
      for (const band of e.bands)
        band.setAlpha(e.image.alpha).setVisible(e.image.visible);
    }
    // Split last frame but neither wobbling nor leaning now: whole again.
    for (const key of [...this.splitKeys])
      if (!want.has(key)) this.restKey(key, changed);
    return changed;
  }

  /**
   * The pieces `image` draws as now, top part bent, or undefined while it is one whole
   * picture: for the fade layer, which stamps a faded tree's pieces where they are.
   */
  partsOf(image: Phaser.GameObjects.Image): Part[] | undefined {
    const key = image.getData(TOUCH_KEY_DATA) as string | undefined;
    const e = key === undefined ? undefined : this.entries.get(key);
    if (!e?.bend || e.image !== image) return undefined;
    const h = image.frame.height;
    const still = e.bend.parts
      ? 0
      : (e.layout.find((b) => b.dx === 0)?.from ?? e.bend.bottom);
    return [
      { key: e.bend.still, from: still, to: h, dx: 0 },
      ...e.layout
        .filter((b) => e.bend?.parts || b.dx !== 0)
        .map((b) => ({ key: e.bend!.moving, ...b })),
    ];
  }

  private restKey(key: string, changed?: Phaser.GameObjects.Image[]): void {
    const e = this.entries.get(key);
    if (e?.bend) changed?.push(e.image);
    if (e) this.rest(e);
    this.splitKeys.delete(key);
  }

  /**
   * Start drawing the sprite in pieces (note 119 step 12.19). A grown tree with its two
   * pictures in the sheets draws its trunk picture whole and its crown in bands over it;
   * any other sprite draws its own picture cropped to the rows under the bend, and its
   * rows above in bands. A lean in the wind (`leaning`) takes the second way for every
   * tree, so a leaning tree costs one more picture to draw, over the crown's rows.
   */
  private split(e: Entry, key: string, leaning: boolean): void {
    e.leaning = leaning;
    const { image } = e;
    const rest = image.texture.key;
    const textures = image.scene.textures;
    const parts = treePartKeys(rest);
    let bend: Bend;
    const two =
      e.kind === "tree" &&
      textures.exists(parts.trunk) &&
      textures.exists(parts.crown);
    const crownRows = () => {
      const crown = textures.get(parts.crown);
      return paintedRows(crown, crown.get());
    };
    if (two && !leaning) {
      const [top, last] = crownRows();
      bend = {
        rest,
        still: parts.trunk,
        moving: parts.crown,
        top,
        bottom: last + 1,
        parts: true,
      };
      image.setTexture(parts.trunk);
    } else {
      const h = image.frame.height;
      let [top] = paintedRows(image.texture, image.frame);
      const { row, hung } = e.opts;
      const picture = hung?.length ? hungKey(image, hung) : rest;
      if (picture !== rest) {
        image.setTexture(picture);
        for (const p of hung!) p.setVisible(false);
      }
      let bottom = Math.min((row ?? splitRow(e.kind, h, top)) + 1, h);
      if (two) {
        const [first, last] = crownRows();
        top = first;
        bottom = last + 1;
      }
      bend = {
        rest,
        still: picture,
        moving: picture,
        top,
        bottom,
        parts: false,
      };
    }
    e.bend = bend;
    e.pose = undefined;
    this.splitKeys.add(key);
  }

  /** Lay the pieces out as `bands`. */
  private layout(e: Entry, bands: Band[]): void {
    const { image, bend } = e;
    if (!bend) return;
    const w = image.frame.width;
    const h = image.frame.height;
    // The crown's empty rows above and below the bend go with its end bands.
    bands[0]!.from = 0;
    if (bend.parts) bands[bands.length - 1]!.to = h;
    const drawn = bend.parts ? bands : bands.filter((b) => b.dx !== 0);
    if (!bend.parts)
      image.setCrop(
        0,
        bands.find((b) => b.dx === 0)?.from ?? bend.bottom,
        w,
        h,
      );
    while (e.bands.length < drawn.length) {
      const copy = image.scene.add
        .image(image.x, image.y, bend.moving)
        .setOrigin(image.originX, image.originY)
        .setFlipX(image.flipX)
        .setDepth(image.depth);
      if (image.isTinted) copy.setTint(image.tintTopLeft);
      this.adopt(copy);
      e.bands.push(copy);
    }
    while (e.bands.length > drawn.length) e.bands.pop()!.destroy();
    drawn.forEach((b, i) =>
      e.bands[i]!.setCrop(0, b.from, w, b.to - b.from).setPosition(
        image.x + b.dx,
        image.y,
      ),
    );
    e.layout = bands;
  }

  /** Back to one whole picture. */
  private rest(e: Entry): void {
    if (!e.bend) return;
    for (const band of e.bands) band.destroy();
    e.bands = [];
    e.layout = [];
    e.pose = undefined;
    for (const p of e.opts.hung ?? []) if (p.active) p.setVisible(true);
    if (e.image.active) {
      if (e.image.texture.key !== e.bend.rest) e.image.setTexture(e.bend.rest);
      e.image.setCrop();
    }
    e.bend = undefined;
  }
}
