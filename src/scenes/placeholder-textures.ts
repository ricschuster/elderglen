import Phaser from "phaser";
import { TILES_KEY } from "./mapart";
import { makeArt } from "./art";

/**
 * Names shared with the map. The pictures themselves are drawn in `art.ts`.
 * The tile order must match the tileset in the map JSON (`src/content/maps/`).
 */
export { TILES_KEY };
/** Must match the tileset name inside the map file. */
export const TILESET_NAME = "placeholder";
export const PLAYER_KEY = "player";

const painted = new WeakSet<Phaser.Game>();

/**
 * Run the code painters once per game. Keys a sheet already gave (the boot
 * scene loads `art/` first) are skipped by `paintCanvas`, so this no longer
 * tests for the player key: a sheet may give that one.
 */
export function makePlaceholderTextures(scene: Phaser.Scene): void {
  if (painted.has(scene.game)) return;
  painted.add(scene.game);
  makeArt(scene, TILES_KEY, PLAYER_KEY);
}
