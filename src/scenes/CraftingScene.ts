import { audio } from "../audio/engine";
import Phaser from "phaser";
import guideText from "../content/guide-text.json";
import {
  canCraft,
  haveCount,
  knownRecipes,
  lockedRecipes,
  sourceText,
  type Recipe,
} from "../core/crafting";
import { dragFirst, isDrag } from "../core/dragscroll";
import { gridStep } from "../core/gridcursor";
import { itemById } from "../core/items";
import { itemTip } from "../core/itemtip";
import { reasonText } from "../core/tools";
import type { GameState } from "../core/save";
import { closeWhenDone, dispatch, followGuest } from "./guestlive";
import { closeWindow, frame, hintLine, isHosted, LIST_BOTTOM } from "./panel";
import { STATE_KEY } from "./state";
import { button, COLOR, inset, INK, TEXT } from "./ui-kit";
import { itemCell, itemIcon, itemRow, type ItemCell } from "./ui-items";

const CELL = 64;
const COLS = 8;
const GRID_X = 44;
const DETAIL_X = 568;
const DETAIL_W = 348;
/** The guide's line about an item says what it does; the item tip is the fallback. */
const ABOUT: Record<string, string> = guideText.items;

/**
 * The crafting tab (note 34, note 146 G4): a grid of recipe icons, the known
 * ones first and the unlearned ones as dark shapes, and beside it the picked
 * recipe with each ingredient as have / need. From the pause menu it draws on the
 * pack only; at a workbench it also draws on the chests beside it. Opened from the Craft key or button.
 */
export class CraftingScene extends Phaser.Scene {
  private state!: GameState;
  private recipes: Recipe[] = [];
  private knownCount = 0;
  private cursor = 0;
  /** The cell under the mouse: the detail shows it until the mouse leaves. */
  private hover: number | undefined;
  /** The top row of the grid shown. */
  private first = 0;
  private top = 0;
  private drag = { y: 0, first: 0, on: false };
  private cells: ItemCell[] = [];
  private detail: { destroy(): void }[] = [];
  private message!: Phaser.GameObjects.Text;
  /** Set when opened at a workbench: crafting then draws on the chests beside it. */
  private bench?: { mapId: string; x: number; y: number };

  constructor() {
    super("crafting");
  }

  init(data?: { bench?: { mapId: string; x: number; y: number } }): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.bench = data?.bench;
  }

  /** The chests a workbench draws on, none at the pause menu. */
  private chests() {
    const b = this.bench;
    return b ? this.state.chests.near(b.mapId, b.x, b.y) : [];
  }

  create(): void {
    const { message } = frame(this, this.bench ? "Workbench" : "Crafting", () =>
      this.close(),
    );
    this.message = message;
    this.cursor = 0;
    this.first = 0;
    this.hover = undefined;
    this.cells = [];
    this.detail = [];
    this.top = isHosted(this) ? 64 : 84;
    hintLine(this, "Arrows: move   Enter: craft   Esc: close");
    const kb = this.input.keyboard;
    kb?.on("keydown-LEFT", () => this.move(-1, 0));
    kb?.on("keydown-RIGHT", () => this.move(1, 0));
    kb?.on("keydown-UP", () => this.move(0, -1));
    kb?.on("keydown-DOWN", () => this.move(0, 1));
    kb?.on("keydown-ENTER", () => this.craftShown());
    this.input.on("wheel", (_p: unknown, _o: unknown, _x: number, dy: number) =>
      this.scrollTo(this.first + Math.sign(dy)),
    );
    this.input.on("pointerdown", (p: Phaser.Input.Pointer) => {
      const at = this.cameras.main.getWorldPoint(p.x, p.y);
      this.drag = { y: p.y, first: this.first, on: at.x < DETAIL_X };
    });
    this.input.on("pointermove", (p: Phaser.Input.Pointer) => {
      if (!p.isDown || !this.drag.on) return;
      const dy = (p.y - this.drag.y) / (this.cameras.main.zoom || 1);
      if (isDrag(0, dy))
        this.scrollTo(
          dragFirst(this.drag.first, dy, CELL, this.rows(), this.shownRows()),
        );
    });
    followGuest(
      this,
      () => this.refresh(),
      (text) => this.say(text),
    );
    closeWhenDone(this);
    this.refresh();
  }

  private say(text: string): void {
    this.message.setText(text);
    this.refresh();
  }

  private rows(): number {
    return Math.ceil(this.recipes.length / COLS);
  }

  private shownRows(): number {
    return Math.floor((LIST_BOTTOM - this.top) / CELL);
  }

  private scrollTo(row: number): void {
    const next = Math.max(0, Math.min(this.rows() - this.shownRows(), row));
    if (next === this.first) return;
    this.first = next;
    this.hover = undefined;
    this.refresh();
  }

  private move(dx: number, dy: number): void {
    const next = gridStep(this.cursor, dx, dy, COLS, this.recipes.length);
    if (next === this.cursor) return;
    audio.sfx("ui.move");
    this.cursor = next;
    this.hover = undefined;
    const row = Math.floor(next / COLS);
    this.first = Math.max(
      row - this.shownRows() + 1,
      Math.min(this.first, row),
    );
    this.refresh();
  }

  private refresh(): void {
    const g = this.state;
    const known = knownRecipes(g);
    this.knownCount = known.length;
    this.recipes = [...known, ...lockedRecipes(g)];
    this.drawGrid();
    this.drawDetail();
  }

  private drawGrid(): void {
    for (const c of this.cells) c.destroy();
    const chests = this.chests();
    const from = this.first * COLS;
    const shown = this.recipes.slice(from, from + this.shownRows() * COLS);
    this.cells = shown.map((r, i) => {
      const index = from + i;
      const locked = index >= this.knownCount;
      const cell = itemCell(
        this,
        GRID_X + (i % COLS) * CELL,
        this.top + Math.floor(i / COLS) * CELL,
        {
          item: r.result.item,
          count: locked ? 1 : r.result.count,
          selected: index === this.cursor,
          dimmed: !locked && !canCraft(this.state, r, chests),
          hidden: locked,
        },
      );
      cell.hit.on("pointerover", (p: Phaser.Input.Pointer) => {
        if (p.wasTouch) return;
        this.hover = index;
        this.drawDetail();
      });
      cell.hit.on("pointerout", () => {
        if (this.hover !== index) return;
        this.hover = undefined;
        this.drawDetail();
      });
      // Picking is left to the release of a press that did not scroll.
      cell.hit.on("pointerup", (p: Phaser.Input.Pointer) => {
        if (isDrag(0, (p.y - p.downY) / (this.cameras.main.zoom || 1))) return;
        audio.sfx("ui.click");
        this.cursor = index;
        this.hover = undefined;
        // After this event: the redraw destroys the cell that sent it.
        this.time.delayedCall(0, () => this.refresh());
      });
      return cell;
    });
  }

  private drawDetail(): void {
    for (const o of this.detail) o.destroy();
    this.detail = [];
    const index = this.hover ?? this.cursor;
    const r = this.recipes[index];
    if (!r) return;
    const locked = index >= this.knownCount;
    const chests = this.chests();
    const x = DETAIL_X;
    const y = this.top;
    const h = LIST_BOTTOM - y;
    const keep = <T extends { destroy(): void }>(o: T) => {
      this.detail.push(o);
      return o;
    };
    keep(inset(this, x, y, DETAIL_W, h));
    const icon = itemIcon(this, x + 46, y + 46, r.result.item, 64);
    if (icon) keep(icon);
    if (locked)
      icon?.setTint(COLOR.ink).setTintMode(Phaser.TintModes.FILL).setAlpha(0.3);
    const tip = itemTip(r.result.item);
    const times = r.result.count > 1 ? ` x${r.result.count}` : "";
    keep(
      this.add
        .text(x + 90, y + 46, `${tip.name}${times}`, {
          ...TEXT.title,
          wordWrap: { width: DETAIL_W - 100 },
          lineSpacing: -6,
        })
        .setOrigin(0, 0.5),
    );
    keep(
      this.add.text(
        x + 16,
        y + 86,
        locked ? sourceText(r) : (ABOUT[r.result.item] ?? tip.text),
        {
          ...TEXT.small,
          wordWrap: { width: DETAIL_W - 32 },
          maxLines: 3,
        },
      ),
    );
    if (locked) return;
    r.ingredients.forEach((ing, n) => {
      const have = haveCount(this.state, ing.item, chests);
      const short = have < ing.count;
      for (const o of itemRow(
        this,
        x + 16,
        y + 158 + n * 34,
        DETAIL_W - 32,
        {
          item: ing.item,
          name: itemById(ing.item)?.name ?? ing.item,
          right: `${short ? "need more  " : ""}${have} / ${ing.count}`,
          rightInk: short ? INK.danger : INK.good,
        },
        34,
      ))
        keep(o);
    });
    keep(
      button(
        this,
        x + 16,
        y + h - 56,
        DETAIL_W - 32,
        44,
        "Craft",
        () => this.craftShown(),
        { disabled: !canCraft(this.state, r, chests) },
      ),
    );
  }

  /** Craft the recipe the detail panel shows. */
  private craftShown(): void {
    const g = this.state;
    const index = this.hover ?? this.cursor;
    const r = this.recipes[index];
    if (!r || index >= this.knownCount || !canCraft(g, r, this.chests()))
      return;
    const name = itemById(r.result.item)?.name ?? r.result.item;
    audio.sfx("ui.click");
    const why = dispatch(g, {
      kind: "craft",
      recipe: r.id,
      ...(this.bench
        ? {
            bench: { map: this.bench.mapId, x: this.bench.x, y: this.bench.y },
          }
        : {}),
    });
    // A guest's craft is on its way: the screen redraws when the host answers.
    if (why === "sent") return;
    if (why) audio.sfx("ui.error");
    else {
      audio.sfx("craft.tap");
      this.time.delayedCall(260, () => audio.sfx("craft.done"));
    }
    // Deferred: the redraw destroys the button that may have called this.
    this.time.delayedCall(0, () =>
      this.say(why ? reasonText(why) : `You make a ${name.toLowerCase()}.`),
    );
  }

  private close(): void {
    closeWindow(this);
  }
}
