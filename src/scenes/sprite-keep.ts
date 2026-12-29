import type Phaser from "phaser";
import { SpritePool, spriteSignature } from "./sprite-pool";

/** The signature each image was last asked for under. */
const signatures = new WeakMap<Phaser.GameObjects.Image, string>();

/** Sets a kept image back to how `add.image(x, y, key)` would have made it. */
function renew(
  image: Phaser.GameObjects.Image,
  x: number,
  y: number,
  key: string,
): Phaser.GameObjects.Image {
  image.cameraFilter = 0;
  image.data?.reset();
  return image
    .setTexture(key)
    .setPosition(x, y)
    .setOrigin(0.5, 0.5)
    .setScale(1)
    .setAngle(0)
    .setDepth(0)
    .setAlpha(1)
    .setVisible(true)
    .setFlip(false, false)
    .setCrop()
    .clearTint()
    .setBlendMode(0)
    .setScrollFactor(1);
}

/**
 * Runs `draw`, a redraw of `old` sprites, keeping their images for it. `release` hears of
 * the images about to be kept or destroyed, before `draw`. Returns after destroying what
 * `draw` did not ask for again, and puts `sprites()` in the display list in the order a
 * redraw from nothing would have (sprites of one depth draw in that order).
 */
export function redrawKeeping(
  scene: Phaser.Scene,
  old: readonly Phaser.GameObjects.GameObject[],
  release: (gone: ReadonlySet<Phaser.GameObjects.GameObject>) => void,
  draw: () => void,
  sprites: () => readonly Phaser.GameObjects.GameObject[],
): void {
  const pool = new SpritePool<Phaser.GameObjects.Image>();
  release(new Set(old));
  // Last first: each then leaves the end of the display list, and nothing shifts up.
  for (let i = old.length - 1; i >= 0; i--) {
    const item = old[i]!;
    if (!item.active) continue;
    const signature = signatures.get(item as Phaser.GameObjects.Image);
    if (signature === undefined) item.destroy();
    else pool.keep(signature, item as Phaser.GameObjects.Image);
  }
  const factory = scene.add;
  const make = factory.image;
  factory.image = (x, y, key, frame) => {
    if (typeof key !== "string" || frame !== undefined)
      return make.call(factory, x, y, key, frame);
    const signature = spriteSignature(x, y, key);
    const kept = pool.take(signature);
    const image = kept ? renew(kept, x, y, key) : make.call(factory, x, y, key);
    signatures.set(image, signature);
    return image;
  };
  try {
    draw();
  } finally {
    factory.image = make;
    for (const image of pool.drain()) image.destroy();
    const list = scene.children.list;
    const drawn = new Set(sprites());
    const ordered = sprites().filter((s) => s.displayList === scene.children);
    let n = 0;
    for (const item of list) if (!drawn.has(item)) list[n++] = item;
    for (const item of ordered) list[n++] = item;
    list.length = n;
    scene.children.queueDepthSort();
  }
}
