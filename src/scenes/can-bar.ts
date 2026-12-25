import Phaser from "phaser";
import { COLOR } from "./ui-kit";

/**
 * The watering can's fill bar on a slot, the same on the toolbar, in the pack and in a
 * chest (note 146 G22): blue water on a dark well.
 */
export class CanBar {
  private back: Phaser.GameObjects.Rectangle;
  private fill: Phaser.GameObjects.Rectangle;

  constructor(scene: Phaser.Scene) {
    const rect = (colour: number, alpha: number) =>
      scene.add
        .rectangle(0, 0, 4, 4, colour, alpha)
        .setOrigin(0)
        .setVisible(false);
    this.back = rect(0x000000, 0.7);
    this.fill = rect(COLOR.water, 1);
  }

  get parts(): Phaser.GameObjects.Rectangle[] {
    return [this.back, this.fill];
  }

  /** Lay the bar in a box; `frac` below 0 hides it. The water grows by whole `unit`s. */
  draw(
    x: number,
    y: number,
    w: number,
    h: number,
    frac: number,
    unit = 1,
  ): void {
    const water =
      frac > 0 ? Math.max(1, Math.round((w / unit) * frac)) * unit : 0;
    this.back
      .setPosition(x, y)
      .setSize(w, h)
      .setVisible(frac >= 0);
    this.fill
      .setPosition(x, y)
      .setSize(water, h)
      .setVisible(water > 0);
  }
}
