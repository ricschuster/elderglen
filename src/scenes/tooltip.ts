import Phaser from "phaser";
import type { ItemTip } from "../core/itemtip";
import { placeTip } from "../core/tipanchor";
import { isHosted } from "./panel";
import { HOST_SHIFT, INK, resizeBox, STRIP_H, TEXT, tipBox } from "./ui-kit";

/** The box's art edge is 12 units; text sits a little inside it. */
const PAD = 16;
const PAD_Y = 14;
const WIDTH = 236;
/** Type line colours, dark enough to read on vellum. */
const KIND_INK: Record<string, string> = {
  Tool: "#2a5a80",
  Seed: INK.good,
  Food: INK.danger,
  Item: INK.inkSoft,
  Chest: INK.gold,
  Friend: INK.gold,
  Dating: "#a02850",
  Engaged: "#a02850",
  Spouse: "#a02850",
};
const LONG_PRESS_MS = 450;

/**
 * A hover tooltip (note 103): a name line, a coloured type line, then a text
 * box. Same look as the HUD bar tip. It sits above its anchor, or below if
 * there is no room, and stays inside `bounds` (the scene's own coordinates:
 * HUD units for the HUD, 960 by 540 for a menu tab).
 */
export class Tooltip {
  readonly objects: Phaser.GameObjects.GameObject[];
  private readonly bg: Phaser.GameObjects.NineSlice;
  private readonly name: Phaser.GameObjects.Text;
  private readonly kind: Phaser.GameObjects.Text;
  private readonly body: Phaser.GameObjects.Text;
  /** Words on the screen that are put away while a tip covers them. */
  avoid?: Phaser.GameObjects.Text;

  constructor(
    private readonly scene: Phaser.Scene,
    depth = 1000,
  ) {
    this.bg = tipBox(scene, 0, 0, WIDTH, 40);
    this.name = scene.add.text(0, 0, "", TEXT.body);
    this.kind = scene.add.text(0, 0, "", TEXT.body);
    this.body = scene.add.text(0, 0, "", {
      ...TEXT.body,
      wordWrap: { width: WIDTH - 2 * PAD },
    });
    this.objects = [this.bg, this.name, this.kind, this.body];
    for (const o of this.objects)
      (o as Phaser.GameObjects.Text).setDepth(depth);
    this.hide();
  }

  hide(): void {
    this.avoid?.setVisible(true);
    for (const o of this.objects)
      (o as Phaser.GameObjects.Text).setVisible(false);
  }

  /** Show the tip above (or below) the anchor box, clamped inside the bounds. */
  show(
    tip: ItemTip,
    anchor: { x: number; y: number; w: number; h: number },
    bounds: { w: number; h: number },
    /** A finger is on the anchor. */
    finger = false,
  ): void {
    this.name.setText(tip.name);
    this.kind.setText(tip.kind).setColor(KIND_INK[tip.kind] ?? INK.inkSoft);
    this.body.setText(tip.text);
    // Whole art pixels: the box is a multiple of 4 units each way.
    const h =
      Math.ceil(
        (PAD_Y * 2 +
          this.name.height +
          this.kind.height +
          this.body.height +
          4) /
          4,
      ) * 4;
    this.place(WIDTH, h, anchor, bounds, finger);
    this.bg.setPosition(this.at.x, this.at.y);
    const { x, y } = this.at;
    this.name.setPosition(x + PAD, y + PAD_Y);
    this.kind.setPosition(x + PAD, y + PAD_Y + this.name.height);
    this.body.setPosition(
      x + PAD,
      y + PAD_Y + this.name.height + this.kind.height + 4,
    );
    for (const o of this.objects)
      (o as Phaser.GameObjects.Text).setVisible(true);
  }

  /** A small box with only a few words, above (or below) the anchor box. */
  words(
    text: string,
    anchor: { x: number; y: number; w: number; h: number },
    bounds: { w: number; h: number },
    finger = false,
    below = false,
  ): void {
    this.hide();
    this.body.setText(text);
    const up = (n: number) => Math.ceil(n / 4) * 4;
    const w = up(this.body.width + 2 * PAD);
    const h = up(this.body.height + 2 * PAD_Y - 4);
    this.place(w, h, anchor, bounds, finger, below);
    this.bg.setPosition(this.at.x, this.at.y).setVisible(true);
    this.body
      .setPosition(this.at.x + PAD, this.at.y + PAD_Y - 2)
      .setVisible(true);
  }

  private at = { x: 0, y: 0 };

  private place(
    w: number,
    h: number,
    anchor: { x: number; y: number; w: number; h: number },
    bounds: { w: number; h: number },
    finger: boolean,
    below = false,
  ): void {
    resizeBox(this.bg, w, h);
    // A menu page is shifted down under the tabs, which are drawn over it.
    const hosted = isHosted(this.scene);
    const top = hosted ? STRIP_H - HOST_SHIFT : 0;
    const bottom = bounds.h - (hosted ? HOST_SHIFT : 0);
    this.at = placeTip(
      anchor,
      { w, h },
      { x: 0, y: top, w: bounds.w, h: bottom - top },
      finger,
      below,
    );
    const words = this.avoid?.getBounds();
    const covered =
      words !== undefined &&
      this.at.x < words.right &&
      this.at.x + w > words.left &&
      this.at.y < words.bottom &&
      this.at.y + h > words.top;
    this.avoid?.setVisible(!covered);
  }

  /**
   * Wire a slot: mouse hover shows the tip, a long press does on touch. `tip`
   * returns undefined for an empty slot; `bounds` is read at show time.
   */
  attach(
    box: Phaser.GameObjects.Rectangle,
    tip: () => ItemTip | undefined,
    bounds: () => { w: number; h: number },
    /** False when a screen gives a long press its own meaning on touch. */
    touch = true,
  ): void {
    let timer: Phaser.Time.TimerEvent | undefined;
    const open = () => {
      const t = tip();
      if (!t || !box.visible) return;
      const b = box.getBounds();
      this.show(t, { x: b.x, y: b.y, w: b.width, h: b.height }, bounds());
    };
    const close = () => {
      timer?.remove();
      timer = undefined;
      this.hide();
    };
    box.on("pointerover", (p: Phaser.Input.Pointer) => {
      if (!p.wasTouch) open();
    });
    box.on("pointerout", close);
    box.on("pointerdown", (p: Phaser.Input.Pointer) => {
      if (!p.wasTouch || !touch) return;
      timer?.remove();
      timer = this.scene.time.delayedCall(LONG_PRESS_MS, open);
    });
    box.on("pointerup", close);
    box.on("pointerupoutside", close);
  }
}
