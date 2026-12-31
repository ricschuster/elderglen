import type Phaser from "phaser";
import {
  behindCanopy,
  canopyRect,
  type CanopyRect,
  canopyTiles,
  COVER_END,
  COVER_START,
  coverShare,
  fadedTone,
} from "../core/treeart";
import { tileKey } from "../core/tilekey";
import { MAX_OFFSET } from "../core/touchmotion";
import type { Part } from "./touch";

/** How see-through a big tree's canopy is while the player stands behind it (note 119 decision 4). */
export const CANOPY_FADE_ALPHA = 0.55;

/** Pixels above a sprite's bottom where "behind" starts: the line `tileDepth` sorts by. */
const DEPTH_LINE_UP = 4;

/** Half the player's body width in pixels: a tree whose area overlaps the body covers the player. */
const FIGURE_HALF_WIDTH = 5;

/** Set a canopy's alpha, and its followers'. */
function setAlphaAll(c: Canopy, alpha: number): void {
  c.image.setAlpha(alpha);
  for (const f of c.followers ?? []) f.setAlpha(alpha);
}

interface Canopy {
  image: Phaser.GameObjects.Image;
  rect: CanopyRect;
  /** Faded on its own by its alpha, and only while its opaque pixels hide the body (the buildings). */
  alone: boolean;
  /** The foot shadow under it, faded with it. */
  shadow?: Phaser.GameObjects.Image;
  /** Pictures drawn on it that fade with it (the cottage's tier overlays, a fruit tree's fruit). */
  followers?: Phaser.GameObjects.Image[];
}

/** Which pixels of a picture are opaque, by texture key (note 146 G11). */
const solids = new WeakMap<
  Phaser.Textures.Texture,
  (x: number, y: number) => boolean
>();

/** The opaque test of an image's picture, read from its pixels once. Without pixels all of it counts. */
function solidOf(
  image: Phaser.GameObjects.Image,
): (x: number, y: number) => boolean {
  const texture = image.texture;
  const known = solids.get(texture);
  if (known) return known;
  const f = image.frame;
  const w = f.cutWidth;
  const h = f.cutHeight;
  const inside = (x: number, y: number) => x >= 0 && y >= 0 && x < w && y < h;
  let test = inside;
  const src = texture.getSourceImage();
  const ctx = document.createElement("canvas").getContext("2d", {
    willReadFrequently: true,
  });
  if (
    ctx &&
    (src instanceof HTMLCanvasElement || src instanceof HTMLImageElement)
  ) {
    ctx.canvas.width = w;
    ctx.canvas.height = h;
    ctx.drawImage(src, f.cutX, f.cutY, w, h, 0, 0, w, h);
    const px = ctx.getImageData(0, 0, w, h).data;
    const solid = new Uint8Array(w * h);
    for (let i = 0; i < solid.length; i++)
      solid[i] = px[i * 4 + 3]! > 127 ? 1 : 0;
    test = (x, y) => inside(x, y) && solid[y * w + x] === 1;
  }
  solids.set(texture, test);
  return test;
}

/**
 * The texture key of `key`'s faded copy (`fadedTone` on every pixel), made on first use
 * from the picture's canvas. Falls back to `key` if the picture has no canvas.
 */
function fadedKey(scene: Phaser.Scene, key: string): string {
  const out = `${key}-faded`;
  if (scene.textures.exists(out)) return out;
  const src = scene.textures.get(key).getSourceImage();
  if (!(src instanceof HTMLCanvasElement) && !(src instanceof HTMLImageElement))
    return key;
  const canvas = scene.textures.createCanvas(out, src.width, src.height);
  if (!canvas) return key;
  // Read from a canvas kept in memory: one on the graphics card holds the frame up (note 150).
  const copy = document.createElement("canvas");
  copy.width = src.width;
  copy.height = src.height;
  const ctx = copy.getContext("2d", { willReadFrequently: true })!;
  ctx.drawImage(src, 0, 0);
  const data = ctx.getImageData(0, 0, src.width, src.height);
  const px = data.data;
  for (let i = 0; i < px.length; i += 4) {
    if (px[i + 3] === 0) continue;
    const [r, g, b] = fadedTone(px[i]!, px[i + 1]!, px[i + 2]!);
    px[i] = r;
    px[i + 1] = g;
    px[i + 2] = b;
  }
  canvas.getContext().putImageData(data, 0, 0);
  canvas.refresh();
  return out;
}

/**
 * The frame of texture `key` that holds rows `from` to `to - 1` across its whole width,
 * added on first use: a bent tree's band, stamped on its own.
 */
function rowsFrame(
  scene: Phaser.Scene,
  key: string,
  from: number,
  to: number,
): string {
  const name = `rows-${from}-${to}`;
  const texture = scene.textures.get(key);
  if (!texture.has(name)) {
    // Named: once a texture has a frame of its own, `get()` gives that one.
    const base = texture.get("__BASE");
    texture.add(name, 0, base.cutX, base.cutY + from, base.cutWidth, to - from);
  }
  return name;
}

/**
 * The faded trees drawn as one see-through picture (note 119 step 10). Each faded tree
 * at alpha 0.55 on its own lets the tree behind show through it where two canopies
 * overlap, so the overlap stacks two layers of dark leaves and trunk over the ground
 * and reads grey and muddy. Here the faded trees are stamped opaque, back to front,
 * into one render texture, and only that texture is see-through, so every faded tree
 * fades by the same amount and an overlap shows just the front tree's leaves. Each is
 * stamped as its `fadedTone` copy, lifted toward a light leaf green, so the see-through
 * trees read light green rather than their dark shade greying the ground.
 */
export class FadeLayer {
  private rt?: Phaser.GameObjects.RenderTexture;
  private bySource = new Map<object, Canopy[]>();
  private shown: Canopy[] = [];
  /** Where the front tree of the faded ones sorts, and where the farmer does. */
  private front = 0;
  private farmer = Infinity;

  /**
   * Keep the see-through trees behind the farmer, who sorts at `depth`: seen through the leaves only half of the
   * farmer was left, and a player lost them in the autumn wood (note 148, player m15).
   */
  under(depth: number): void {
    this.farmer = depth;
    if (this.rt?.active && this.rt.visible) this.rt.setDepth(this.depth());
  }

  private depth(): number {
    return Math.min(this.front, this.farmer - 0.01);
  }

  /**
   * `make` builds the render texture in the scene the trees are in (and keeps it off
   * any interface camera); it is called again if the scene was restarted.
   */
  /**
   * `parts` gives the pieces a tree draws as while its crown bends (note 119 step
   * 12.19), or undefined while it is whole, so a faded tree shows its shake and sway.
   */
  constructor(
    private readonly make: () => Phaser.GameObjects.RenderTexture,
    private readonly parts: (
      image: Phaser.GameObjects.Image,
    ) => readonly Part[] | undefined = () => undefined,
  ) {}

  /** Redraw the picture if any of `images` (trees whose pieces moved) is faded now. */
  refresh(images: readonly Phaser.GameObjects.Image[]): void {
    if (images.length === 0 || this.shown.length === 0) return;
    if (this.shown.some((c) => images.includes(c.image))) this.redraw();
  }

  /** Set the faded trees one `CanopyFade` gives, and redraw the picture. */
  set(source: object, faded: Canopy[]): void {
    this.bySource.set(source, faded);
    this.redraw();
  }

  /** The canopies faded now: the trees the player stands under. */
  covering(): readonly Canopy["image"][] {
    return this.shown.map((c) => c.image);
  }

  private redraw(): void {
    const all = [...this.bySource.values()].flat();
    for (const c of this.shown)
      if (!all.includes(c) && c.image.active) {
        setAlphaAll(c, 1);
        c.shadow?.setAlpha(1);
      }
    this.shown = all;
    if (all.length === 0) {
      this.rt?.setVisible(false);
      return;
    }
    let left = Infinity;
    let top = Infinity;
    let right = -Infinity;
    let bottom = -Infinity;
    for (const { image } of all) {
      const x = image.x - image.displayWidth * image.originX;
      const y = image.y - image.displayHeight * image.originY;
      // A bending crown reaches up to MAX_OFFSET px past the picture's sides.
      left = Math.min(left, Math.floor(x) - MAX_OFFSET);
      top = Math.min(top, Math.floor(y));
      right = Math.max(right, Math.ceil(x + image.displayWidth) + MAX_OFFSET);
      bottom = Math.max(bottom, Math.ceil(y + image.displayHeight));
    }
    if (!this.rt?.active) this.rt = this.make().setOrigin(0, 0);
    const rt = this.rt;
    const w = right - left;
    const h = bottom - top;
    if (rt.width !== w || rt.height !== h) rt.resize(w, h);
    const sorted = [...all].sort((a, b) => a.image.depth - b.image.depth);
    rt.clear();
    for (const { image, followers } of sorted) {
      const pieces = this.parts(image);
      if (!pieces) {
        rt.stamp(
          fadedKey(rt.scene, image.texture.key),
          "__BASE",
          image.x - left,
          image.y - top,
          {
            originX: image.originX,
            originY: image.originY,
            scaleX: image.flipX ? -1 : 1,
          },
        );
      } else {
        // A bent tree: each piece stamped where it draws, its rows' middle on the
        // picture's centre line, so a flipped tree flips about the same line.
        const cx = image.x - image.displayWidth * (image.originX - 0.5) - left;
        const y0 = image.y - image.displayHeight * image.originY - top;
        for (const p of pieces) {
          if (p.to <= p.from) continue;
          const faded = fadedKey(rt.scene, p.key);
          rt.stamp(
            faded,
            rowsFrame(rt.scene, faded, p.from, p.to),
            cx + p.dx,
            y0 + p.from,
            {
              originX: 0.5,
              originY: 0,
              scaleX: image.flipX ? -1 : 1,
            },
          );
        }
      }
      // Hidden followers are already part of a bent tree's pieces.
      for (const f of followers ?? [])
        if (f.visible)
          rt.stamp(
            fadedKey(rt.scene, f.texture.key),
            "__BASE",
            f.x - left,
            f.y - top,
            { originX: f.originX, originY: f.originY },
          );
    }
    rt.render();
    this.front = sorted[sorted.length - 1]!.image.depth;
    rt.setPosition(left, top)
      .setDepth(this.depth())
      .setAlpha(CANOPY_FADE_ALPHA)
      .setVisible(true);
    for (const c of all) {
      setAlphaAll(c, 0);
      c.shadow?.setAlpha(CANOPY_FADE_ALPHA);
    }
  }
}

/**
 * The big tree sprites that fade when the player's feet are behind them (note 119
 * decision 4). Each canopy is listed under every tile its area touches, so a frame
 * looks up only the canopies over the tiles under the player, not every tree on the
 * map. The faded trees go to a shared `FadeLayer`, which draws them as one picture;
 * a canopy added `alone` (a building) keeps fading by its own alpha, and only while its
 * drawn pixels, not its rectangle, hide the farmer (note 146 G11).
 */
export class CanopyFade {
  private byTile = new Map<string, Canopy[]>();
  private faded = new Set<Canopy>();

  constructor(private readonly layer?: FadeLayer) {}

  /** Forget every canopy: the sprites are about to be destroyed and redrawn. */
  clear(): void {
    this.byTile.clear();
    this.faded.clear();
    this.layer?.set(this, []);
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
    opts: {
      alone?: boolean;
      shadow?: Phaser.GameObjects.Image;
      followers?: Phaser.GameObjects.Image[];
    } = {},
  ): void {
    const h = image.height;
    const alone = opts.alone === true || !this.layer;
    // A building hides whoever sorts behind it, down to the depth line; its pixels decide the rest.
    const baseUp = alone ? DEPTH_LINE_UP : Math.max(h - anchorY, DEPTH_LINE_UP);
    const rect = canopyRect(image.x, image.y, image.width, h, baseUp);
    const canopy: Canopy = {
      image,
      rect,
      alone,
      shadow: opts.shadow,
      followers: opts.followers,
    };
    for (const [x, y] of canopyTiles(rect, tileSize)) {
      const key = tileKey(x, y);
      const list = this.byTile.get(key);
      if (list) list.push(canopy);
      else this.byTile.set(key, [canopy]);
    }
  }

  /** Whether a building's opaque pixels hide enough of the farmer at (`x`, `y`) to fade it. */
  private hides(c: Canopy, x: number, y: number): boolean {
    const { image } = c;
    const share = coverShare(
      solidOf(image),
      image.x - image.width * image.originX,
      image.y - image.height * image.originY,
      x,
      y,
    );
    return share >= (this.faded.has(c) ? COVER_END : COVER_START);
  }

  /** Fade the canopies that cover the feet at (`x`, `y`) and restore the rest. */
  update(x: number, y: number, tileSize: number): void {
    const ty = Math.floor(y / tileSize);
    const now = new Set<Canopy>();
    for (const dx of [-FIGURE_HALF_WIDTH, 0, FIGURE_HALF_WIDTH])
      for (const c of this.byTile.get(
        tileKey(Math.floor((x + dx) / tileSize), ty),
      ) ?? [])
        if (
          behindCanopy(c.rect, x, y, FIGURE_HALF_WIDTH) &&
          (!c.alone || this.hides(c, x, y))
        )
          now.add(c);
    let changed = now.size !== this.faded.size;
    for (const c of this.faded)
      if (!now.has(c)) {
        changed = true;
        if (c.alone) setAlphaAll(c, 1);
      }
    for (const c of now)
      if (!this.faded.has(c)) {
        changed = true;
        if (c.alone) setAlphaAll(c, CANOPY_FADE_ALPHA);
      }
    this.faded = now;
    if (changed && this.layer)
      this.layer.set(
        this,
        [...now].filter((c) => !c.alone),
      );
  }
}
