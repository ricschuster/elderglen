import Phaser from "phaser";
import { newsAlpha, NEWS_MAX, type NewsLine } from "../core/messages";
import { iconKey } from "./art";
import { fitIcon } from "./icon-fit";
import { INK, resizeBox, TEXT, tipBox } from "./ui-kit";

/** How far a new line slides in from the left, and how long that takes. */
const SLIDE = 40;
const SLIDE_MS = 150;
const ICON = 28;
const PAD = 12;
const TEXT_X = PAD + ICON + 8;
const MIN_H = 44;
const GAP = 4;
const MAX_W = 340;

interface Row {
  box: Phaser.GameObjects.NineSlice;
  icon: Phaser.GameObjects.Image;
  mark: Phaser.GameObjects.Rectangle;
  text: Phaser.GameObjects.Text;
}

/** The small news at the bottom left (note 146 G7). Nothing here takes a click or a touch. */
export class NewsFeed {
  readonly objects: Phaser.GameObjects.GameObject[] = [];
  private readonly rows: Row[] = [];

  constructor(scene: Phaser.Scene) {
    for (let i = 0; i < NEWS_MAX; i++) {
      const row: Row = {
        box: tipBox(scene, 0, 0, 40, MIN_H),
        icon: scene.add.image(0, 0, "__DEFAULT"),
        mark: scene.add.rectangle(0, 0, 8, 8, 0x000000, 0.6).setAngle(45),
        text: scene.add
          .text(0, 0, "", {
            ...TEXT.body,
            color: INK.ink,
            wordWrap: { width: MAX_W - TEXT_X - PAD },
          })
          .setOrigin(0, 0.5),
      };
      this.rows.push(row);
      this.objects.push(row.box, row.icon, row.mark, row.text);
    }
    this.draw([], 0, 0);
  }

  /** Lay the lines upward from `bottom`, newest lowest, their left edge at `x`. */
  draw(lines: readonly NewsLine[], x: number, bottom: number): void {
    let foot = bottom;
    this.rows.forEach((row, i) => {
      const line = lines[lines.length - 1 - i];
      for (const o of [row.box, row.icon, row.mark, row.text])
        o.setVisible(!!line);
      if (!line) return;
      row.text.setText(line.text);
      const h = Math.max(MIN_H, Math.ceil(row.text.height / 4) * 4 + 16);
      const slide = SLIDE * Math.max(0, 1 - line.age / SLIDE_MS);
      const left = x - slide;
      const top = foot - h;
      foot = top - GAP;
      const alpha = newsAlpha(line);
      row.box.setPosition(left, top).setAlpha(alpha);
      resizeBox(row.box, TEXT_X + row.text.width + PAD, h);
      row.text.setPosition(left + TEXT_X, top + h / 2 - 2).setAlpha(alpha);
      const cx = left + PAD + ICON / 2;
      const key = line.item ? iconKey(line.item) : undefined;
      row.icon.setVisible(!!key);
      row.mark.setVisible(!key);
      if (key) fitIcon(row.icon, key, ICON).setPosition(cx, top + h / 2);
      row.icon.setAlpha(alpha);
      row.mark.setPosition(cx, top + h / 2).setAlpha(alpha);
    });
  }
}
