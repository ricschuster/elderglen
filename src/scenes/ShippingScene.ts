import Phaser from "phaser";
import { itemTip } from "../core/itemtip";
import type { SleepReport } from "../core/sleep";
import { settlementSplitText } from "../core/settlementsplit";
import { fullPanel } from "./panel";
import { button, TEXT, INK } from "./ui-kit";
import { itemCell } from "./ui-items";
import { iconKey } from "./art";
import { tipOn, type Tip } from "./marks";
import { picture } from "./pixel-marks";
import { Purse } from "./purse";
import { Pager } from "./pager";

/** Cells across a page and rows of them, and the room each takes with its sum under it. */
const ROWS = 3;
const COLS = 8;
const PER_PAGE = ROWS * COLS;
const PITCH_X = 104;
const PITCH_Y = 92;

/**
 * The shipping summary, shown after sleeping when the bin was not empty: each
 * item sold as a cell with its count and money, the total on the purse plate. Continue opens the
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
    const pieces: { destroy(): void }[] = [];
    const cells: Tip[] = [];
    let at = -1;
    const show = (page: number) => {
      for (const o of pieces.splice(0)) o.destroy();
      cells.length = 0;
      at = -1;
      const shown = lines.slice(page * PER_PAGE, (page + 1) * PER_PAGE);
      const rows = Math.ceil(shown.length / COLS);
      // A few kinds stand in the middle of the page.
      const top = 100 + ((ROWS - rows) * PITCH_Y) / 2;
      shown.forEach((line, i) => {
        const row = Math.floor(i / COLS);
        const inRow = Math.min(COLS, shown.length - row * COLS);
        const x = 480 - (inRow * PITCH_X) / 2 + (i % COLS) * PITCH_X + 24;
        const y = top + row * PITCH_Y;
        const cell = itemCell(this, x, y, {
          item: line.id,
          count: line.count,
          // Goods with no picture yet show the start of their name.
          ...(iconKey(line.id)
            ? {}
            : { short: itemTip(line.id).name.slice(0, 5) }),
        });
        const gold = line.count * line.unit;
        const words = `${itemTip(line.id).name} x${line.count}: ${gold}g`;
        const sum = this.add
          .text(x + 45, y + 74, `${gold}`, {
            ...TEXT.number,
            color: INK.gold,
          })
          .setOrigin(0.5);
        const coin = this.add.image(
          sum.x - sum.width / 2 - 13,
          y + 74,
          picture(this, "mark-coin"),
        );
        sum.x += 9;
        coin.x += 9;
        cells.push(tipOn(cell.hit, words));
        pieces.push(cell, sum, coin.setScale(1.5));
      });
    };
    const pages = Math.max(1, Math.ceil(lines.length / PER_PAGE));
    new Pager(this, pages, 384, show);
    // The arrows go from cell to cell for their words; with pages they turn those.
    const step = (by: number) => {
      if (pages > 1 || cells.length === 0) return;
      cells[at]?.focus(false);
      at = (at + by + cells.length) % cells.length;
      cells[at]?.focus(true);
    };
    this.input.keyboard?.on("keydown-LEFT", () => step(-1));
    this.input.keyboard?.on("keydown-RIGHT", () => step(1));
    new Purse(this, 360, 382, 240).set(total);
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
