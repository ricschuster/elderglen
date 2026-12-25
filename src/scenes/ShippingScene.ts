import Phaser from "phaser";
import { itemTip } from "../core/itemtip";
import type { SleepReport } from "../core/sleep";
import { settlementSplitText } from "../core/settlementsplit";
import { fullPanel } from "./panel";
import { button, TEXT, INK } from "./ui-kit";
import { itemRow } from "./ui-items";
import { Pager } from "./pager";

/** Rows in a column, and the columns of goods on a page. */
const ROWS = 8;
const COLS = 2;
const PER_PAGE = ROWS * COLS;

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
    // A short list stands in one column in the middle.
    const narrow = lines.length <= ROWS;
    const pieces: { destroy(): void }[] = [];
    const show = (page: number) => {
      for (const o of pieces.splice(0)) o.destroy();
      lines.slice(page * PER_PAGE, (page + 1) * PER_PAGE).forEach((line, i) => {
        const x = narrow ? 260 : 52 + Math.floor(i / ROWS) * 440;
        pieces.push(
          ...itemRow(
            this,
            x,
            94 + (i % ROWS) * 37,
            narrow ? 440 : 416,
            {
              item: line.id,
              name: `${itemTip(line.id).name}  x${line.count}`,
              right: `${line.count * line.unit}g`,
              rightInk: INK.gold,
            },
            34,
          ),
        );
      });
    };
    new Pager(this, Math.max(1, Math.ceil(lines.length / PER_PAGE)), 396, show);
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
