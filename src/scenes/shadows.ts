import type Phaser from "phaser";
import {
  baseShadowSize,
  SHADOW_TINTS,
  shadowTintFor,
  stripShadowMask,
  ovalShadowMask,
  type GroundClass,
  type ShadowTint,
} from "../core/shadow";
import { DEPTH } from "./depth";

/**
 * Soft ground shadows (note 119 step 12.20; step 12.17 puts the same under boulders,
 * stumps and the bin; note 120 package 33b makes them one look in every season). A
 * translucent dark violet blue laid over whatever ground is below, so it reads dark green
 * on grass and lilac grey on snow. Trees get an oval with a ragged edge, buildings and
 * big objects a strip fading from the wall. One small canvas picture per size, made
 * once; it draws flat on the ground and under every standing thing.
 */

/** What the map's ground is at a world pixel, set when the ground is painted. */
let groundAt:
  | {
      kind: (tx: number, ty: number) => GroundClass;
      ts: number;
      snow: boolean;
      fallback: ShadowTint;
    }
  | undefined;

/** Tell the shadows what ground the map has (note 125 K8); called as the ground is painted. */
export function setShadowGround(
  kind: (tx: number, ty: number) => GroundClass,
  ts: number,
  snow: boolean,
  fallback: ShadowTint,
): void {
  groundAt = { kind, ts, snow, fallback };
}

/** The tint for a shadow centred at world pixel (x, y): by the tile under its centre. */
export function tintAt(x: number, y: number): ShadowTint {
  if (!groundAt) return "grass";
  const { kind, ts, snow, fallback } = groundAt;
  return shadowTintFor(
    kind(Math.floor(x / ts), Math.floor(y / ts)),
    snow,
    fallback,
  );
}

/** Draw a mask into a canvas texture in the tint's colour, translucent by the cell's strength. */
function shadowTexture(
  scene: Phaser.Scene,
  key: string,
  mask: ReturnType<typeof ovalShadowMask>,
  tint: ShadowTint,
): string {
  const tex = scene.textures.createCanvas(key, mask.width, mask.height);
  if (!tex) return key;
  const ctx = tex.getContext();
  const { rgb: colour, alpha } = SHADOW_TINTS[tint];
  const rgb = colour.join(", ");
  mask.rows.forEach((row, y) =>
    row.forEach((v, x) => {
      if (v <= 0) return;
      ctx.fillStyle = `rgba(${rgb}, ${(v * alpha).toFixed(3)})`;
      ctx.fillRect(x, y, 1, 1);
    }),
  );
  tex.refresh();
  return key;
}

/** Make the oval of `width` by `height` (blue grey, ragged rim); returns its key. */
export function ensureShadowOval(
  scene: Phaser.Scene,
  width: number,
  height: number,
  tint: ShadowTint = "grass",
): string {
  const key = `shadow-ground-oval-${width}x${height}-${tint}`;
  if (scene.textures.exists(key)) return key;
  return shadowTexture(scene, key, ovalShadowMask(width, height), tint);
}

/** Make the strip of `width` by `height` (fades away from the wall); returns its key. */
function ensureShadowStrip(
  scene: Phaser.Scene,
  width: number,
  height: number,
  tint: ShadowTint,
): string {
  const key = `shadow-ground-strip-${width}x${height}-${tint}`;
  if (scene.textures.exists(key)) return key;
  return shadowTexture(scene, key, stripShadowMask(width, height), tint);
}

function ensureStripShadow(
  scene: Phaser.Scene,
  footWidth: number,
  tint: ShadowTint,
): string {
  const { width, height } = baseShadowSize(footWidth);
  return ensureShadowStrip(scene, width, height, tint);
}

/**
 * A soft shadow under a thing: `cx` the world x of its foot's middle, `footY` the world y
 * of its foot line (its sort line), `footWidth` how wide the foot is. The strip is
 * centred on the foot line, so its upper half hides behind the thing and the lower half
 * shows below it. Whole pixels; returns the image for the caller to adopt (keep off the
 * interface camera, and destroy with the rest of the map's pictures).
 */
export function footShadow(
  scene: Phaser.Scene,
  cx: number,
  footY: number,
  footWidth: number,
): Phaser.GameObjects.Image {
  const { width, height } = baseShadowSize(footWidth);
  return scene.add
    .image(
      Math.round(cx - width / 2),
      Math.round(footY - height / 2),
      ensureStripShadow(scene, footWidth, tintAt(cx, footY)),
    )
    .setOrigin(0, 0)
    .setDepth(DEPTH.decal + 0.5);
}

/** Size of the little oval under a person, animal or pet whose foot is `foot` wide. */
export function figureShadowSize(foot: number): {
  width: number;
  height: number;
} {
  const width = Math.max(Math.round(foot), 6);
  return { width, height: Math.max(Math.round(width * 0.4), 4) };
}

/**
 * A soft oval that follows a moving figure (note 125 step 3, K4): call `place` each frame
 * with the figure's foot point. It keeps to the ground under every standing thing, takes the
 * tint of the tile under its centre, and is never drawn by the interface camera.
 */
export class FollowShadow {
  readonly image: Phaser.GameObjects.Image;
  private readonly size: { width: number; height: number };

  constructor(
    private readonly scene: Phaser.Scene,
    foot: number,
    ui?: Phaser.Cameras.Scene2D.Camera,
  ) {
    this.size = figureShadowSize(foot);
    this.image = scene.add
      .image(0, 0, ensureShadowOval(scene, this.size.width, this.size.height))
      .setOrigin(0, 0)
      .setDepth(DEPTH.decal + 0.5);
    ui?.ignore(this.image);
  }

  /**
   * Put the shadow under a foot at world (x, y); `show` false hides it. `drop` is how far
   * below `y` its centre sits: a person's picture reaches 2 pixels under its sort line, so 3.
   */
  place(x: number, y: number, show = true, drop = 3): void {
    const { width, height } = this.size;
    const cy = y + drop;
    this.image
      .setTexture(ensureShadowOval(this.scene, width, height, tintAt(x, cy)))
      .setPosition(Math.round(x - width / 2), Math.round(cy - height / 2))
      .setVisible(show);
  }

  destroy(): void {
    this.image.destroy();
  }
}

/**
 * The soft oval under a small standing thing (note 125 step 3 fix): `cx` the world x of its
 * foot's middle, `footY` its foot line, `foot` the foot's width. About the foot wide, 3 to 5
 * pixels tall, centred just under the foot line; the strip is for buildings only.
 */
export function propShadow(
  scene: Phaser.Scene,
  cx: number,
  footY: number,
  foot: number,
): Phaser.GameObjects.Image {
  const width = Math.max(Math.round(foot) + 2, 7);
  const height = Math.min(Math.max(Math.round(width * 0.3), 3), 5);
  const cy = footY + 1;
  return scene.add
    .image(
      Math.round(cx - width / 2),
      Math.round(cy - height / 2),
      ensureShadowOval(scene, width, height, tintAt(cx, cy)),
    )
    .setOrigin(0, 0)
    .setDepth(DEPTH.decal + 0.5);
}
