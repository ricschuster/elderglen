import Phaser from "phaser";
import { itemById } from "../core/items";
import type { SleepReport } from "../core/sleep";
import { settlementSplitText } from "../core/settlementsplit";
import { fullPanel } from "./panel";
import { button, TEXT, INK } from "./ui-kit";

/** Item lines shown before "and N more". */
const SHOWN = 9;

/**
 * The shipping summary, shown after sleeping when the bin was not empty: each
 * item sold with its count and money, then the total. Continue opens the
 * morning report (`docs/design/28_shipping_bin.md`).
 */
export class ShippingScene extends Phaser.Scene {
  private report!: SleepReport;

  constructor() {
    super("shipping");
  }

  init(data: { report: SleepReport }): void {
    this.report = data.report;
  }

  create(): void {
    const { lines, total } = this.report.shipped;
    fullPanel(this);
    this.add
      .text(480, 68, "Shipped", { ...TEXT.title, color: INK.ink })
      .setOrigin(0.5);
    lines.slice(0, SHOWN).forEach((line, i) => {
      const y = 100 + i * 32;
      const name = itemById(line.id)?.name ?? line.id;
      this.add
        .text(250, y, `${name}  x${line.count}`, {
          ...TEXT.body,
          color: INK.ink,
        })
        .setOrigin(0, 0.5);
      this.add
        .text(710, y, `${line.count * line.unit}g`, {
          ...TEXT.body,
          color: INK.gold,
        })
        .setOrigin(1, 0.5);
    });
    if (lines.length > SHOWN)
      this.add
        .text(250, 100 + SHOWN * 32, `and ${lines.length - SHOWN} more`, {
          ...TEXT.body,
          color: INK.inkSoft,
        })
        .setOrigin(0, 0.5);
    this.add
      .text(480, 416, `Total  ${total}g`, {
        ...TEXT.title,
        color: INK.gold,
      })
      .setOrigin(0.5);
    const split = settlementSplitText(this.report.shipped.byPlayer);
    if (split)
      this.add
        .text(480, 442, split, { ...TEXT.body, color: INK.ink })
        .setOrigin(0.5);
    button(this, 360, 450, 240, 48, "Continue", () => this.next());
    this.input.keyboard?.on("keydown-ENTER", () => this.next());
  }

  private next(): void {
    this.scene.stop();
    this.scene.launch("report", { report: this.report });
  }
}
