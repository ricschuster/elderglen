import type Phaser from "phaser";
import { keyboardLast, onInputMode } from "./input-mode";
import { COLOR } from "./ui-kit";

/** A place the key cursor can stand: a slot, a bar or a button. */
export interface Target {
  x: number;
  y: number;
  w: number;
  h: number;
  /** Enter. */
  run(): void;
  /** Left and right stay here and change the value, as on a slider. */
  step?(d: number): void;
  /** The cursor came here. */
  seen?(): void;
}

/**
 * The key cursor of a screen made of slots (the sewing machine and the Showing table, note 167):
 * rows of targets, a gold frame round the one it stands on. It shows only while keys are in use.
 */
export class SlotCursor {
  private rows: Target[][] = [];
  private r = 0;
  private c = 0;
  private readonly frame: Phaser.GameObjects.Graphics;
  private readonly off: () => void;

  constructor(private readonly scene: Phaser.Scene) {
    this.frame = scene.add.graphics().setDepth(5);
    this.off = onInputMode(() => this.draw());
    scene.events.once("shutdown", this.off);
  }

  /** Take the screen's targets; the cursor keeps its row and place as far as they still exist. */
  set(rows: Target[][], start?: number): void {
    this.rows = rows.filter((row) => row.length > 0);
    if (start !== undefined) [this.r, this.c] = [start, 0];
    this.clamp();
    this.draw();
  }

  move(dx: number, dy: number): void {
    const at = this.current;
    if (dx !== 0 && at?.step) at.step(dx);
    else {
      this.r = Math.min(this.rows.length - 1, Math.max(0, this.r + dy));
      this.c += dx;
      this.clamp();
    }
    this.draw();
    this.current?.seen?.();
  }

  press(): void {
    this.current?.run();
  }

  destroy(): void {
    this.off();
    this.frame.destroy();
  }

  private get current(): Target | undefined {
    return this.rows[this.r]?.[this.c];
  }

  private clamp(): void {
    this.r = Math.max(0, Math.min(this.r, this.rows.length - 1));
    this.c = Math.max(
      0,
      Math.min(this.c, (this.rows[this.r]?.length ?? 1) - 1),
    );
  }

  private draw(): void {
    if (!this.frame.scene) return;
    this.frame.clear();
    const t = this.current;
    if (!t || !keyboardLast()) return;
    this.scene.children.bringToTop(this.frame);
    // Dark under gold, so it shows on the light page and on the wooden table alike.
    for (const [width, colour] of [
      [7, COLOR.ink],
      [3, COLOR.gold],
    ] as const)
      this.frame
        .lineStyle(width, colour, 1)
        .strokeRect(t.x - 3, t.y - 3, t.w + 6, t.h + 6);
  }
}
