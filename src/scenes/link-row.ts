/**
 * A row of buttons under a picture grid (note 167). The keys reach it by moving down off the
 * grid: left and right choose, Enter presses, up goes back.
 */
import type Phaser from "phaser";
import { button, COLOR } from "./ui-kit";

const GAP = 6;
const H = 44;

export interface LinkRow {
  /** The keys are on the row, not on the grid. */
  readonly active: boolean;
  enter(): void;
  leave(): void;
  move(d: number): void;
  press(): void;
}

export function linkRow(
  scene: Phaser.Scene,
  x: number,
  y: number,
  w: number,
  links: { text: string; run: () => void }[],
  h = H,
): LinkRow {
  const each = Math.floor((w - GAP * (links.length - 1)) / links.length);
  const rings = links.map((link, i) => {
    const left = x + i * (each + GAP);
    button(scene, left, y, each, h, link.text, link.run);
    return scene.add
      .rectangle(left, y, each, h)
      .setOrigin(0)
      .setStrokeStyle(3, COLOR.gold)
      .setVisible(false);
  });
  let active = false;
  let at = 0;
  const show = () => rings.forEach((r, i) => r.setVisible(active && i === at));
  return {
    get active() {
      return active;
    },
    enter() {
      active = true;
      at = 0;
      show();
    },
    leave() {
      active = false;
      show();
    },
    move(d) {
      at = Math.max(0, Math.min(links.length - 1, at + d));
      show();
    },
    press: () => links[at]?.run(),
  };
}
