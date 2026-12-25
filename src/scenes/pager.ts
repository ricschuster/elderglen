import type Phaser from "phaser";
import { button, TEXT, INK } from "./ui-kit";

/**
 * Pages for a small screen: "Back" at the left, "More" at the right, each at
 * height `y`, with the arrow keys and the wheel. One page shows no controls.
 */
export class Pager {
  private page = 0;
  private parts: { destroy(): void }[] = [];

  constructor(
    private readonly scene: Phaser.Scene,
    private readonly pages: number,
    private readonly y: number,
    private readonly show: (page: number) => void,
  ) {
    this.draw();
    if (pages < 2) return;
    const kb = scene.input.keyboard;
    for (const key of ["LEFT", "UP"])
      kb?.on(`keydown-${key}`, () => this.turn(-1));
    for (const key of ["RIGHT", "DOWN"])
      kb?.on(`keydown-${key}`, () => this.turn(1));
    const wheel = (_p: unknown, _o: unknown, _dx: number, dy: number) =>
      this.turn(Math.sign(dy));
    scene.input.on("wheel", wheel);
    scene.events.once("shutdown", () => scene.input.off("wheel", wheel));
  }

  private turn(step: number): void {
    const next = Math.min(this.pages - 1, Math.max(0, this.page + step));
    if (next === this.page) return;
    this.page = next;
    // A button that sent this is destroyed by the redraw, so it waits a frame.
    this.scene.time.delayedCall(0, () => this.draw());
  }

  private draw(): void {
    this.show(this.page);
    for (const o of this.parts.splice(0)) o.destroy();
    if (this.pages < 2) return;
    const { scene, y } = this;
    this.parts.push(
      button(scene, 60, y, 96, 40, "Back", () => this.turn(-1), {
        disabled: this.page === 0,
      }),
      button(scene, 804, y, 96, 40, "More", () => this.turn(1), {
        disabled: this.page === this.pages - 1,
      }),
      scene.add
        .text(852, y + 54, `Page ${this.page + 1} of ${this.pages}`, {
          ...TEXT.body,
          color: INK.inkSoft,
        })
        .setOrigin(0.5),
    );
  }
}
