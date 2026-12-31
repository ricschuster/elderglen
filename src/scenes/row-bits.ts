/** Small pieces that the picture rows of the request and order boards share (note 167). */
import type Phaser from "phaser";
import { mark, tipOn } from "./marks";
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

/** The days left, the same way on every board: one day mark and a number, the left edge at `x`. */
export function daysNumber(
  scene: Phaser.Scene,
  x: number,
  mid: number,
  left: number,
) {
  const words = `${left} ${left === 1 ? "day" : "days"} left`;
  const day = mark(scene, x, mid - 16, "day-full", words);
  const number = scene.add
    .text(x + 38, mid - 1, String(left), TEXT.body)
    .setOrigin(0, 0.5);
  return { objects: [...day.objects, number], tip: day.tip };
}
