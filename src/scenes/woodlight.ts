import Phaser from "phaser";
import type { Season } from "../core/calendar";
import { sunShaftKey } from "../core/scenery";
import { SHAFTS, shaftBreath, shaftPower, woodDim } from "../core/woodlight";
import { DEPTH } from "./depth";
import { footOrigin } from "./ambient";

/** The dim green light and the sun shafts of the map in view (`src/core/woodlight.ts`): none on most maps. */
export class WoodLight {
  private dim: Phaser.GameObjects.Rectangle | undefined;
  private shafts: Phaser.GameObjects.Image[] = [];
  private mapId = "";

  /** `adopt` keeps an object off the interface camera. */
  constructor(
    private readonly adopt: (o: Phaser.GameObjects.GameObject) => void,
  ) {}

  /** A new map: drop the old light and make this map's. */
  load(scene: Phaser.Scene, mapId: string, tileSize: number): void {
    this.dim?.destroy();
    this.dim = undefined;
    for (const s of this.shafts) s.destroy();
    this.shafts = [];
    this.mapId = mapId;
    if (!woodDim(mapId, "summer", 720, false)) return;
    // Under the rain's cast and the night, over the figures and the crowns.
    this.dim = scene.add
      .rectangle(0, 0, 16, 16, 0xffffff)
      .setOrigin(0)
      .setBlendMode(Phaser.BlendModes.MULTIPLY)
      .setDepth(DEPTH.night - 4)
      .setVisible(false);
    this.adopt(this.dim);
    for (const { art, x, y } of SHAFTS[mapId] ?? []) {
      const key = sunShaftKey(art);
      if (!scene.textures.exists(key)) continue;
      const image = footOrigin(
        scene.add.image(
          Math.round((x + 0.5) * tileSize),
          Math.round((y + 1) * tileSize),
          key,
        ),
        key,
      )
        .setBlendMode(Phaser.BlendModes.ADD)
        .setDepth(DEPTH.night - 3)
        .setVisible(false);
      this.adopt(image);
      this.shafts.push(image);
    }
  }

  update(
    now: number,
    view: Phaser.Geom.Rectangle,
    season: Season,
    minutes: number,
    raining: boolean,
    dry: boolean,
  ): void {
    if (!this.dim) return;
    const mul = woodDim(this.mapId, season, minutes, raining);
    this.dim.setVisible(mul !== undefined);
    if (mul) {
      const [r, g, b] = mul.map((v) => Math.round(v * 255)) as [
        number,
        number,
        number,
      ];
      this.dim
        .setFillStyle((r << 16) | (g << 8) | b)
        .setPosition(Math.floor(view.x) - 1, Math.floor(view.y) - 1)
        .setSize(Math.ceil(view.width) + 2, Math.ceil(view.height) + 2);
    }
    const power = shaftPower(season, minutes, dry);
    this.shafts.forEach((s, i) =>
      s.setVisible(power > 0).setAlpha(power * shaftBreath(i, now)),
    );
  }
}
