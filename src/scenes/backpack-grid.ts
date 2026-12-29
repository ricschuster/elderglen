import type Phaser from "phaser";
import { QUALITY_TINT, splitQuality } from "../core/quality";
import type { GameState } from "../core/save";
import { toolOfId } from "../core/toolitems";
import { iconKey, toolTierKey } from "./art";
import { CanBar } from "./can-bar";
import { canFraction } from "../core/canwater";
import { hallMark } from "./hall-mark";
import { fitIcon } from "./icon-fit";
import { picture } from "./pixel-marks";
import { INK, slot, TEXT, type UiSlot } from "./ui-kit";

/**
 * The whole backpack as a grid of slots, 12 to a row in the pack's own order, for the shop and
 * hall pages (note 150). Locked rows are not shown.
 */

export const PACK_COLS = 12;
const UNIT = 3;
const SIZE = 16 * UNIT;
export const PACK_PITCH = SIZE + 2;
export const PACK_W = PACK_COLS * PACK_PITCH - 2;

export interface PackSlotLook {
  /** Faded: nothing can be done with it on this page. */
  dim?: boolean;
  /** The village hall mark. */
  wanted?: boolean;
}

export interface BackpackGridOptions {
  x: number;
  y: number;
  look: (itemId: string) => PackSlotLook;
  onClick: (index: number, pointer: Phaser.Input.Pointer) => void;
  /** The slot under the mouse, or undefined when it leaves. */
  onHover: (index: number | undefined) => void;
}

interface Cell {
  box: UiSlot;
  icon: Phaser.GameObjects.Image;
  count: Phaser.GameObjects.Text;
  star: Phaser.GameObjects.Image;
  mark: Phaser.GameObjects.Image;
  can: CanBar;
}

export class BackpackGrid {
  private readonly cells: Cell[] = [];

  constructor(
    private readonly scene: Phaser.Scene,
    private readonly state: GameState,
    private readonly opts: BackpackGridOptions,
  ) {
    for (let i = 0; i < state.inventory.size; i++) {
      const { x, y } = this.at(i);
      const box = slot(scene, x, y, "empty", UNIT);
      box.hit.on("pointerdown", (p: Phaser.Input.Pointer) =>
        opts.onClick(i, p),
      );
      box.hit.on("pointerover", (p: Phaser.Input.Pointer) => {
        if (!p.wasTouch) opts.onHover(i);
      });
      box.hit.on("pointerout", (p: Phaser.Input.Pointer) => {
        if (!p.wasTouch) opts.onHover(undefined);
      });
      const icon = scene.add.image(x + SIZE / 2, y + SIZE / 2 - 2, "__DEFAULT");
      const count = scene.add
        .text(x + SIZE - 3, y + SIZE - 1, "", {
          ...TEXT.number,
          stroke: INK.light,
          strokeThickness: 4,
        })
        .setOrigin(1, 1);
      const star = scene.add
        .image(x + 4, y + SIZE - 4, picture(scene, "mark-star"))
        .setOrigin(0, 1)
        .setScale(2);
      const mark = hallMark(scene, x, y, SIZE);
      this.cells.push({ box, icon, count, star, mark, can: new CanBar(scene) });
    }
  }

  /** The top left of a slot. */
  at(i: number): { x: number; y: number } {
    return {
      x: this.opts.x + (i % PACK_COLS) * PACK_PITCH,
      y: this.opts.y + Math.floor(i / PACK_COLS) * PACK_PITCH,
    };
  }

  get size(): number {
    return this.cells.length;
  }

  /** Draw what the pack holds now; `selected` wears the gold ring. */
  draw(selected: number | undefined): void {
    this.cells.forEach((c, i) => {
      const stack = this.state.inventory.slot(i);
      c.box.set(selected === i ? "selected" : "empty");
      const look = stack ? this.opts.look(stack.id) : {};
      const { base, quality } = splitQuality(stack?.id ?? "");
      const tool = stack ? toolOfId(base) : undefined;
      const tiers = this.state.toolTiers as Record<string, number>;
      const plain = stack ? iconKey(stack.id) : undefined;
      const key = plain && tool ? toolTierKey(plain, tiers[tool] ?? 0) : plain;
      const alpha = look.dim ? 0.3 : 1;
      c.icon.setVisible(key !== undefined);
      if (key)
        fitIcon(c.icon, key, SIZE - 10)
          .setTint(QUALITY_TINT[quality])
          .setAlpha(alpha);
      // Goods with no picture yet show the start of their name.
      const words = stack && !key ? base.slice(0, 4) : "";
      c.count
        .setText(stack && stack.count > 1 ? String(stack.count) : words)
        .setAlpha(look.dim ? 0.5 : 1);
      c.star
        .setVisible(!!stack && quality !== "normal")
        .setTint(QUALITY_TINT[quality])
        .setAlpha(alpha);
      c.mark.setVisible(look.wanted === true);
      const { x, y } = this.at(i);
      c.can.draw(
        x + 6,
        y + SIZE - 9,
        SIZE - 12,
        6,
        stack?.id === "tool:can" ? canFraction(this.state) : -1,
      );
    });
  }

  setVisible(on: boolean): void {
    for (const c of this.cells) {
      c.box.setVisible(on);
      if (on) continue;
      c.icon.setVisible(false);
      c.count.setText("");
      c.star.setVisible(false);
      c.mark.setVisible(false);
      c.can.draw(0, 0, 0, 0, -1);
    }
  }
}
