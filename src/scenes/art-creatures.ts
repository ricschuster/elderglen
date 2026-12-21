import type Phaser from "phaser";

/**
 * Keys for the mine creatures' sprites (note 141 C5): one sheet a kind,
 * `art/creatures/<kind>/creature-<kind>`, keys `creature-<kind>-<pose>` (`core/creature-pose.ts`).
 * The generic blob (`art/creatures/creatures`) stands in for a kind with no picture.
 */

/** The texture to draw for a creature kind in a pose, falling back to the generic blob. */
export function creatureTexture(
  scene: Phaser.Scene,
  kind: string,
  pose: string,
): string {
  const key = `creature-${kind}-${pose}`;
  return scene.textures.exists(key) ? key : "creature-generic";
}
