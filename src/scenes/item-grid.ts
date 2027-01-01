import { audio } from "../audio/engine";
import Phaser from "phaser";
import { dragFirst, isDrag } from "../core/dragscroll";
import { gridStep } from "../core/gridcursor";
import { itemById } from "../core/items";
import { button, COLOR, inset, INK, TEXT } from "./ui-kit";
import {
  itemCell,
  itemIcon,
  itemRow,
  type CellLook,
  type ItemCell,
} from "./ui-items";

/**
 * A scrolling grid of item cells with a detail panel beside it, as crafting,
 * cooking and collections show them (note 146 G4).
 */

const CELL = 64;

export const GRID_X = 44;
export const DETAIL_X = 568;
export const DETAIL_W = 348;

export interface CellGridOptions {
  /** The top of the grid. */
  y: number;
  cols: number;
  /** The left of the grid, `GRID_X` if not given. */
  x?: number;
  /** The grid shows whole rows that fit above this. */
  bottom: number;
  /** What the cells hold now; read on every draw. `selected` is the grid's. */
  cells: () => CellLook[];
  /** The shown cell changed, by key, tap, hover, scroll or `draw`. */
  onShow: () => void;
  /** A cell was tapped or clicked, not only shown. */
  onPick?: (index: number) => void;
}

export class CellGrid {
  cursor = 0;
  /** The cell under the mouse: the detail shows it until the mouse leaves. */
  private hover: number | undefined;
  /** The top row of the grid shown. */
  private first = 0;
  private count = 0;
  private drag = { y: 0, first: 0, on: false };
  private cells: ItemCell[] = [];

  constructor(
    private readonly scene: Phaser.Scene,
    private readonly opts: CellGridOptions,
  ) {
    scene.input.on("wheel", this.onWheel, this);
    scene.input.on("pointerdown", this.onDown, this);
    scene.input.on("pointermove", this.onMove, this);
    scene.events.once("shutdown", this.unhook, this);
  }

  /** The cell the detail panel is about. */
  get shown(): number {
    return this.hover ?? this.cursor;
  }

  private unhook(): void {
    this.scene.input.off("wheel", this.onWheel, this);
    this.scene.input.off("pointerdown", this.onDown, this);
    this.scene.input.off("pointermove", this.onMove, this);
    this.scene.events.off("shutdown", this.unhook, this);
  }

  destroy(): void {
    this.unhook();
    for (const c of this.cells.splice(0)) c.destroy();
  }

  private onWheel(_p: unknown, _o: unknown, _x: number, dy: number): void {
    this.scrollTo(this.first + Math.sign(dy));
  }

  private onDown(p: Phaser.Input.Pointer): void {
    const at = this.scene.cameras.main.getWorldPoint(p.x, p.y);
    this.drag = { y: p.y, first: this.first, on: at.x < DETAIL_X };
  }

  private onMove(p: Phaser.Input.Pointer): void {
    if (!p.isDown || !this.drag.on) return;
    const dy = (p.y - this.drag.y) / (this.scene.cameras.main.zoom || 1);
    if (isDrag(0, dy))
      this.scrollTo(
        dragFirst(this.drag.first, dy, CELL, this.rows(), this.shownRows()),
      );
  }

  private rows(): number {
    return Math.ceil(this.count / this.opts.cols);
  }

  private shownRows(): number {
    return Math.floor((this.opts.bottom - this.opts.y) / CELL);
  }

  private scrollTo(row: number): void {
    const next = Math.max(0, Math.min(this.rows() - this.shownRows(), row));
    if (next === this.first) return;
    this.first = next;
    this.hover = undefined;
    this.draw();
  }

  /** Back to the first cell, for a new list. */
  reset(): void {
    this.cursor = 0;
    this.first = 0;
    this.hover = undefined;
  }

  move(dx: number, dy: number): void {
    const { cols } = this.opts;
    const next = gridStep(this.cursor, dx, dy, cols, this.count);
    if (next === this.cursor) return;
    audio.sfx("ui.move");
    this.cursor = next;
    this.hover = undefined;
    const row = Math.floor(next / cols);
    this.first = Math.max(
      row - this.shownRows() + 1,
      Math.min(this.first, row),
    );
    this.draw();
  }

  /** Make the cells again, then tell the owner. */
  draw(): void {
    const { y, cols } = this.opts;
    for (const c of this.cells.splice(0)) c.destroy();
    const looks = this.opts.cells();
    this.count = looks.length;
    const from = this.first * cols;
    this.cells = looks
      .slice(from, from + this.shownRows() * cols)
      .map((look, i) => {
        const index = from + i;
        const cell = itemCell(
          this.scene,
          (this.opts.x ?? GRID_X) + (i % cols) * CELL,
          y + Math.floor(i / cols) * CELL,
          { ...look, selected: index === this.cursor },
        );
        cell.hit.on("pointerover", (p: Phaser.Input.Pointer) => {
          if (p.wasTouch) return;
          this.hover = index;
          this.opts.onShow();
        });
        cell.hit.on("pointerout", () => {
          if (this.hover !== index) return;
          this.hover = undefined;
          this.opts.onShow();
        });
        // Picking is left to the release of a press that did not scroll.
        cell.hit.on("pointerup", (p: Phaser.Input.Pointer) => {
          const zoom = this.scene.cameras.main.zoom || 1;
          if (isDrag(0, (p.y - p.downY) / zoom)) return;
          audio.sfx("ui.click");
          this.cursor = index;
          this.hover = undefined;
          // After this event: the redraw destroys the cell that sent it.
          this.scene.time.delayedCall(0, () => {
            this.opts.onPick?.(index);
            this.draw();
          });
        });
        return cell;
      });
    this.opts.onShow();
  }
}

export interface Detail {
  item?: string;
  title: string;
  about: string;
  /** How many lines of `about` may show; 3 when not said. */
  aboutLines?: number;
  /** Not known yet: the icon is a dark shape. */
  hidden?: boolean;
  /** Ingredients as have / need. */
  lines?: { item: string; have: number; need: number }[];
  button?: { text: string; enabled: boolean; run: () => void };
  /** A picture in place of the item's icon, in a 64 unit square at (x, y). */
  art?: (x: number, y: number) => { destroy(): void }[];
  /** Longer text under `about`, turned a page at a time when it does not fit. */
  body?: string;
}

/** The panel about one cell, from `y` down to `bottom`. Returns the pieces to destroy. */
export function detailPanel(
  scene: Phaser.Scene,
  y: number,
  bottom: number,
  d: Detail,
): { destroy(): void }[] {
  const x = DETAIL_X;
  const parts: { destroy(): void }[] = [
    inset(scene, x, y, DETAIL_W, bottom - y),
  ];
  const icon = d.item ? itemIcon(scene, x + 46, y + 46, d.item, 64) : undefined;
  if (icon) parts.push(icon);
  if (d.hidden)
    icon?.setTint(COLOR.ink).setTintMode(Phaser.TintModes.FILL).setAlpha(0.3);
  parts.push(
    scene.add
      .text(x + 90, y + 46, d.title, {
        ...TEXT.title,
        wordWrap: { width: DETAIL_W - 100 },
        lineSpacing: -6,
      })
      .setOrigin(0, 0.5),
    scene.add.text(x + 16, y + 86, d.about, {
      ...TEXT.small,
      wordWrap: { width: DETAIL_W - 32 },
      maxLines: d.aboutLines ?? 3,
    }),
  );
  if (d.art) parts.push(...d.art(x + 14, y + 14));
  if (d.body) parts.push(...pagedText(scene, x, y + 92, bottom, d.body));
  d.lines?.forEach((line, n) => {
    const short = line.have < line.need;
    parts.push(
      ...itemRow(
        scene,
        x + 16,
        y + 158 + n * 34,
        DETAIL_W - 32,
        {
          item: line.item,
          name: itemById(line.item)?.name ?? line.item,
          right: `${short ? "need more  " : ""}${line.have} / ${line.need}`,
          rightInk: short ? INK.danger : INK.good,
        },
        34,
      ),
    );
  });
  if (d.button)
    parts.push(
      button(
        scene,
        x + 16,
        bottom - 56,
        DETAIL_W - 32,
        44,
        d.button.text,
        d.button.run,
        { disabled: !d.button.enabled },
      ),
    );
  return parts;
}

/** Wrapped text from `top` to the panel's foot, with a "More" button when there is more of it. */
function pagedText(
  scene: Phaser.Scene,
  x: number,
  top: number,
  bottom: number,
  body: string,
): { destroy(): void }[] {
  const text = scene.add.text(x + 16, top, "", {
    ...TEXT.small,
    wordWrap: { width: DETAIL_W - 32 },
  });
  const all = text.getWrappedText(body);
  const lineH = text.setText("Ag").height;
  const fits = (room: number) => Math.max(1, Math.floor(room / lineH));
  if (all.length <= fits(bottom - top - 8)) {
    text.setText(all);
    return [text];
  }
  const per = fits(bottom - top - 60);
  const pages = Math.ceil(all.length / per);
  let page = 0;
  const show = () => text.setText(all.slice(page * per, (page + 1) * per));
  show();
  const more = button(
    scene,
    x + 16,
    bottom - 52,
    DETAIL_W - 32,
    44,
    "More",
    () => {
      page = (page + 1) % pages;
      show();
    },
  );
  return [text, more];
}
