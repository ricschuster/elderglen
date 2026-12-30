import { audio } from "../audio/engine";
import Phaser from "phaser";
import guideText from "../content/guide-text.json";
import {
  canCook,
  dishSourceText,
  knownDishes,
  lockedDishes,
} from "../core/cooking";
import type { Dish } from "../core/dishes";
import { itemTip } from "../core/itemtip";
import { reasonText } from "../core/tools";
import type { GameState } from "../core/save";
import { closeWhenDone, dispatch, followGuest } from "./guestlive";
import { CellGrid, detailPanel } from "./item-grid";
import { frame, hintLine, LIST_BOTTOM } from "./panel";
import { STATE_KEY } from "./state";
import type { CellLook } from "./ui-items";
import { effectText } from "../core/meals";

const COLS = 8;
const TOP = 84;
/** The guide's line about an item says what it does. */
const ABOUT: Record<string, string> = guideText.items;

/**
 * The stove (note 24, note 146 G4): a grid of dishes like the crafting one, the
 * known ones first and the unlearned ones as dark shapes, and beside it the
 * picked dish with each ingredient as have / need. Opened from the stove in the
 * house kitchen.
 */
export class CookingScene extends Phaser.Scene {
  private state!: GameState;
  private dishes: Dish[] = [];
  private knownCount = 0;
  private grid!: CellGrid;
  private detail: { destroy(): void }[] = [];
  private message!: Phaser.GameObjects.Text;

  constructor() {
    super("cooking");
  }

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.detail = [];
  }

  create(): void {
    const { message } = frame(this, "Stove", () => this.close());
    this.message = message;
    hintLine(this, "Arrows: move   Enter: cook   Esc: close");
    this.grid = new CellGrid(this, {
      y: TOP,
      cols: COLS,
      bottom: LIST_BOTTOM,
      cells: () => this.gridCells(),
      onShow: () => this.drawDetail(),
    });
    const kb = this.input.keyboard;
    kb?.on("keydown-LEFT", () => this.grid.move(-1, 0));
    kb?.on("keydown-RIGHT", () => this.grid.move(1, 0));
    kb?.on("keydown-UP", () => this.grid.move(0, -1));
    kb?.on("keydown-DOWN", () => this.grid.move(0, 1));
    kb?.on("keydown-ENTER", () => this.cookShown());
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

  private refresh(): void {
    const known = knownDishes(this.state);
    this.knownCount = known.length;
    this.dishes = [...known, ...lockedDishes(this.state)];
    this.grid.draw();
  }

  private gridCells(): CellLook[] {
    return this.dishes.map((d, index) => {
      const locked = index >= this.knownCount;
      return {
        item: d.id,
        hidden: locked,
        dimmed: !locked && !canCook(this.state, d),
        short: locked ? "?" : d.name,
      };
    });
  }

  private drawDetail(): void {
    for (const o of this.detail) o.destroy();
    this.detail = [];
    const index = this.grid.shown;
    const d = this.dishes[index];
    if (!d) return;
    const locked = index >= this.knownCount;
    const effect = effectText(d.id);
    const about = ABOUT[d.id]
      ? [ABOUT[d.id], effect].filter(Boolean).join("\n")
      : itemTip(d.id).text;
    this.detail = detailPanel(this, TOP, LIST_BOTTOM, {
      item: d.id,
      title: locked ? "???" : d.name,
      hidden: locked,
      about: locked
        ? dishSourceText(d)
        : `Restores ${d.energy} energy.\n${about}`,
      ...(locked
        ? {}
        : {
            lines: d.ingredients.map((i) => ({
              item: i.item,
              have: this.state.inventory.countAny(i.item),
              need: i.count,
            })),
            button: {
              text: "Cook",
              enabled: canCook(this.state, d),
              run: () => this.cookShown(),
            },
          }),
    });
  }

  /** Cook the dish the detail panel shows. */
  private cookShown(): void {
    const index = this.grid.shown;
    const d = this.dishes[index];
    if (!d || index >= this.knownCount || !canCook(this.state, d)) return;
    audio.sfx("ui.click");
    const why = dispatch(this.state, { kind: "cook", dish: d.id });
    // A guest's cooking is on its way: the screen redraws when the host answers.
    if (why === "sent") return;
    if (why) audio.sfx("ui.error");
    else {
      audio.sfx("cook.sizzle");
      this.time.delayedCall(700, () => audio.sfx("cook.done"));
    }
    // Deferred: the redraw destroys the button that may have called this.
    this.time.delayedCall(0, () =>
      this.say(why ? reasonText(why) : `You cook ${d.name.toLowerCase()}.`),
    );
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
