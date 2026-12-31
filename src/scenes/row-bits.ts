/** Small pieces that the picture rows of the request and order boards share (note 167). */
import type Phaser from "phaser";
import { tipOn } from "./marks";
import { picture } from "./pixel-marks";
import { TEXT } from "./ui-kit";

/** The coin and a number, the left edge at `x`, centred on `mid`. */
export function coinNumber(
  scene: Phaser.Scene,
  x: number,
  mid: number,
  gold: number,
): { destroy(): void }[] {
  const coin = scene.add
    .image(x + 11, mid, picture(scene, "mark-coin"))
    .setScale(2);
  const number = scene.add
    .text(x + 28, mid - 1, String(gold), TEXT.body)
    .setOrigin(0, 0.5);
  tipOn(coin, `Pays ${gold}g`);
  return [coin, number];
}
