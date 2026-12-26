import type Phaser from "phaser";
import { resizeBox, TEXT, tipBox } from "./ui-kit";

/**
 * Help on the screen (note 148): the lesson line, and the card of every control. Neither stays:
 * a lesson goes once it is learned, the card when it is closed.
 */

const PAD_X = 14;
const PAD_Y = 10;
const whole = (n: number): number => Math.ceil(n / 4) * 4;

/** One short line in a small box of its own. It takes no clicks. */
export class LessonLine {
  readonly objects: [Phaser.GameObjects.NineSlice, Phaser.GameObjects.Text];
  private words = "";

  constructor(scene: Phaser.Scene, x: number, y: number) {
    const box = tipBox(scene, x, y, 40, 40).setVisible(false);
    const text = scene.add
      .text(x + PAD_X, y + PAD_Y, "", TEXT.body)
      .setVisible(false);
    this.objects = [box, text];
  }

  show(words: string): void {
    const [box, text] = this.objects;
    box.setVisible(words !== "");
    text.setVisible(words !== "");
    if (words === this.words || words === "") return;
    this.words = words;
    text.setText(words);
    resizeBox(
      box,
      whole(text.width + 2 * PAD_X),
      whole(text.height + 2 * PAD_Y),
    );
  }

  /** The box on the HUD while it shows, in HUD units. */
  bounds(): Phaser.Geom.Rectangle | undefined {
    const [box] = this.objects;
    return box.visible ? box.getBounds() : undefined;
  }
}

/** The card of controls in the middle of an area of `w` by `h`. A click or a tap closes it. */
export function helpCard(
  scene: Phaser.Scene,
  lines: readonly string[],
  w: number,
  h: number,
  onClose: () => void,
): Phaser.GameObjects.GameObject[] {
  const title = scene.add.text(0, 0, "Controls", TEXT.title);
  const body = scene.add.text(0, 0, lines.join("\n"), {
    ...TEXT.body,
    lineSpacing: 6,
  });
  const foot = scene.add.text(0, 0, "Click or tap to close", TEXT.body);
  const bw = whole(Math.max(title.width, body.width, foot.width) + 64);
  const bh = whole(title.height + body.height + foot.height + 72);
  const x = Math.round((w - bw) / 2);
  const y = Math.round((h - bh) / 2);
  const box = tipBox(scene, x, y, bw, bh);
  title.setPosition(x + 32, y + 20);
  body.setPosition(x + 32, y + 32 + title.height);
  foot.setPosition(x + 32, y + bh - 20 - foot.height);
  const hit = scene.add
    .rectangle(x, y, bw, bh, 0xffffff, 0.001)
    .setOrigin(0)
    .setInteractive({ useHandCursor: true });
  hit.on("pointerdown", onClose);
  const parts = [box, title, body, foot, hit];
  parts.forEach((o) => o.setDepth(2000));
  // Over the box it was built before.
  for (const o of [title, body, foot, hit]) scene.children.bringToTop(o);
  return parts;
}
