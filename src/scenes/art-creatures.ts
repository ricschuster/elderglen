import type Phaser from "phaser";

/**
 * Keys for the mine creatures' sprites. The pictures live in
 * `art/creatures/creatures` (note 115); the code painters were deleted in step 2.
 */

/** The texture key of a creature's sprite. */
export function creatureKey(kind: string): string {
  return `creature-${kind}`;
}

/** The texture to draw for a creature kind, falling back to the generic blob. */
export function creatureTexture(scene: Phaser.Scene, kind: string): string {
  const key = creatureKey(kind);
  return scene.textures.exists(key) ? key : creatureKey("generic");
}
