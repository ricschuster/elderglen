import Phaser from "phaser";
import { DEBUG_TOOLS } from "../core/debugtools";
import {
  artSheets,
  artSources,
  glimpseArtOff,
  registerSheets,
  sheetTextureKey,
  type Sheet,
} from "./art-sheets";

/**
 * The first scene (note 119 step 1): load the art sheets under `art/`,
 * register their named cells as textures, then go on to the next scene in
 * the list (the title, or a test scene). The code painters run later, from
 * the farm, and skip every key a sheet gave. With no sheets it loads nothing;
 * the Debug toggle "glimpse art off" skips only the version 10 folders.
 */
export class BootScene extends Phaser.Scene {
  private sheets: Sheet[] = [];

  constructor() {
    super("boot");
  }

  preload(): void {
    this.sheets = artSheets();
    for (const s of this.sheets) this.load.image(sheetTextureKey(s), s.url);
  }

  create(): void {
    registerSheets(this, this.sheets);
    if (DEBUG_TOOLS)
      (window as unknown as Record<string, unknown>).farmArt = () => ({
        glimpseOff: glimpseArtOff(),
        counts: artSources.counts(),
        sheetKeys: artSources.sheetKeys(),
      });
    const scenes = this.game.scene.getScenes(false);
    const next = scenes[scenes.indexOf(this) + 1];
    if (next) this.scene.start(next.scene.key);
  }
}
