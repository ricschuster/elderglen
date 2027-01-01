import Phaser from "phaser";
import { villagerExtraLayers, villagerHairPairs } from "../core/villager-look";
import { DEBUG_TOOLS } from "../core/debugtools";
import { noteLayerMeta } from "./art-body";
import {
  artSheets,
  hairSheets,
  layerSheets,
  artSources,
  glimpseArtOff,
  registerSheets,
  sheetTextureKey,
  type Sheet,
} from "./art-sheets";
import { makeDecorIcons, makeFurnitureIcons } from "./art";
import { makeWearIcons } from "./wear-art";
import { bootDone, bootFailed, bootProgress } from "../boot-screen";

/**
 * The first scene (note 119 step 1): load the art sheets under `art/`,
 * register their named cells as textures, then go on to the next scene in
 * the list (the title, or a test scene). The code painters run later, from
 * the farm, and skip every key a sheet gave. With no sheets it loads nothing;
 * the Debug toggle "glimpse art off" skips only the version 10 folders. It
 * moves the bar of the loading view, and asks when pictures failed to load.
 */
export class BootScene extends Phaser.Scene {
  private sheets: Sheet[] = [];
  private failed = 0;

  constructor() {
    super("boot");
  }

  preload(): void {
    this.sheets = artSheets();
    this.load.on("progress", (part: number) => bootProgress(0.1 + part * 0.8));
    this.load.on("loaderror", () => this.failed++);
    for (const s of this.sheets) this.load.image(sheetTextureKey(s), s.url);
  }

  create(): void {
    registerSheets(this, this.sheets);
    makeFurnitureIcons(this);
    makeDecorIcons(this);
    makeWearIcons(this);
    // The hair, accessories and garments the villagers wear load on demand, then the game goes on.
    void Promise.all([
      hairSheets(villagerHairPairs()),
      layerSheets(villagerExtraLayers()),
    ])
      .then((sheets) => {
        const extra = sheets.flat();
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
    if (this.failed === 0) return this.go();
    bootFailed(
      "Some of the pictures did not load. Check your connection and try again.",
      () => this.go(),
    );
  }

  private go(): void {
    bootProgress(1);
    if (DEBUG_TOOLS)
      (window as unknown as Record<string, unknown>).farmArt = () => ({
        glimpseOff: glimpseArtOff(),
        counts: artSources.counts(),
        sheetKeys: artSources.sheetKeys(),
      });
    const scenes = this.game.scene.getScenes(false);
    const next = scenes[scenes.indexOf(this) + 1];
    if (!next) return bootDone();
    // The loading view goes once the next screen has been drawn under it.
    next.events.once("create", () =>
      this.game.events.once("postrender", bootDone),
    );
    this.scene.start(next.scene.key);
  }
}
