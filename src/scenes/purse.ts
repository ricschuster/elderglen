import type Phaser from "phaser";
import { picture } from "./pixel-marks";
import { COLOR, inset, INK, TEXT } from "./ui-kit";

/**
 * The player's money on a plate with a coin (note 150, comment 10). It counts up or down to the
 * new amount and flashes once when it changes.
 */
export class Purse {
  private readonly amount: Phaser.GameObjects.Text;
  private readonly glow: Phaser.GameObjects.Rectangle;
  private target: number | undefined;
  private shown = 0;
  private counting: Phaser.Tweens.Tween | undefined;

  constructor(
    private readonly scene: Phaser.Scene,
    x: number,
    y: number,
    w: number,
    h = 56,
  ) {
    inset(scene, x, y, w, h);
    this.glow = scene.add
      .rectangle(x + 4, y + 4, w - 8, h - 8, 0xffffff, 1)
      .setOrigin(0)
      .setAlpha(0);
    scene.add.image(x + 36, y + h / 2, picture(scene, "mark-coin")).setScale(4);
    this.amount = scene.add
      .text(x + w - 18, y + h / 2 - 2, "", {
        ...TEXT.title,
        fontSize: "40px",
      })
      .setOrigin(1, 0.5);
  }

  set(money: number): void {
    const was = this.target;
    if (was === money) return;
    this.target = money;
    if (was === undefined) return this.write(money);
    this.counting?.remove();
    this.counting = this.scene.tweens.addCounter({
      from: this.shown,
      to: money,
      duration: 500,
      onUpdate: (t) => this.write(Math.round(t.getValue() ?? money)),
      onComplete: () => {
        this.write(money);
        this.amount.setColor(INK.ink);
      },
    });
    this.amount.setColor(money > was ? INK.good : INK.danger);
    this.glow.setFillStyle(money > was ? 0xffe08a : COLOR.light).setAlpha(0.9);
    this.scene.tweens.add({ targets: this.glow, alpha: 0, duration: 450 });
  }

  private write(n: number): void {
    this.shown = n;
    this.amount.setText(`${n}g`);
  }
}
