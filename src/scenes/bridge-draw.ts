import type { BridgeState } from "../core/bridge";
import { DEPTH } from "./depth";
import type { MapArtEnv } from "./mapart";

/**
 * Hearthwell's east bridge (note 144, art note 143 A1): the King's one arch, from
 * art-source/objects/story-bridge-*.png. Broken until the Last Seat scene, then mended
 * all but one stone of the north parapet, and whole after that. It lies flat under the
 * figures, the deck over rows 61 to 63 of the river.
 */

/** The picture's top left in map pixels: a tile of pier on each bank. */
const LEFT = 108 * 16;
const TOP = 60 * 16 + 2;

export function paintEastBridge(env: MapArtEnv, state: BridgeState): void {
  const key = `east-bridge-${state}-${env.season}`;
  if (!env.scene.textures.exists(key)) return;
  env.add(
    env.scene.add
      .image(LEFT, TOP, key)
      .setOrigin(0, 0)
      .setDepth(DEPTH.decal + 1),
  );
}
