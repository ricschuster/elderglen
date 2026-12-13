import Phaser from "phaser";
import { villagerHairPairs } from "../core/villager-look";
import { DEBUG_TOOLS } from "../core/debugtools";
import { noteLayerMeta } from "./art-body";
import {
  artSheets,
  hairSheets,
  artSources,
  glimpseArtOff,
  registerSheets,
  sheetTextureKey,
  type Sheet,
} from "./art-sheets";
import { makeFurnitureIcons } from "./art";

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
    makeFurnitureIcons(this);
    // The hairstyles the villagers wear load on demand, then the game goes on.
    void hairSheets(villagerHairPairs())
      .then((extra) => {
        if (extra.length === 0) return this.finish();
        for (const s of extra) {
          this.load.image(sheetTextureKey(s), s.url);
          const f = s.file as { ramp?: string; tones?: string[] };
          noteLayerMeta(s.name.replace(/^people-[a-z]+-[mf]-/, ""), f);
        }
        this.load.once("complete", () => {
          registerSheets(this, extra);
          this.finish();
        });
        this.load.start();
      })
      .catch(() => this.finish());
  }

  private finish(): void {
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
