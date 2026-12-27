import { withArticle } from "../core/itemwords";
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
import { itemById } from "../core/items";
import { itemTip } from "../core/itemtip";
import { reasonText } from "../core/tools";
import type { GameState } from "../core/save";
import { closeWhenDone, dispatch, followGuest } from "./guestlive";
import { closeWindow, frame, hintLine, isHosted, LIST_BOTTOM } from "./panel";
import { STATE_KEY } from "./state";
import { CellGrid, detailPanel } from "./item-grid";
import type { CellLook } from "./ui-items";

const COLS = 8;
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
  private grid!: CellGrid;
  private top = 0;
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
    this.detail = [];
    this.top = isHosted(this) ? 64 : 84;
    this.grid = new CellGrid(this, {
      y: this.top,
      cols: COLS,
      bottom: LIST_BOTTOM,
      cells: () => this.gridCells(),
      onShow: () => this.drawDetail(),
    });
    hintLine(this, "Arrows: move   Enter: craft   Esc: close");
    const kb = this.input.keyboard;
    kb?.on("keydown-LEFT", () => this.grid.move(-1, 0));
    kb?.on("keydown-RIGHT", () => this.grid.move(1, 0));
    kb?.on("keydown-UP", () => this.grid.move(0, -1));
    kb?.on("keydown-DOWN", () => this.grid.move(0, 1));
    kb?.on("keydown-ENTER", () => this.craftShown());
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
    const g = this.state;
    const known = knownRecipes(g);
    this.knownCount = known.length;
    this.recipes = [...known, ...lockedRecipes(g)];
    this.grid.draw();
  }

  private gridCells(): CellLook[] {
    const chests = this.chests();
    return this.recipes.map((r, index) => {
      const locked = index >= this.knownCount;
      return {
        item: r.result.item,
        count: locked ? 1 : r.result.count,
        dimmed: !locked && !canCraft(this.state, r, chests),
        hidden: locked,
      };
    });
  }

  private drawDetail(): void {
    for (const o of this.detail) o.destroy();
    this.detail = [];
    const index = this.grid.shown;
    const r = this.recipes[index];
    if (!r) return;
    const locked = index >= this.knownCount;
    const chests = this.chests();
    const tip = itemTip(r.result.item);
    const times = r.result.count > 1 ? ` x${r.result.count}` : "";
    this.detail = detailPanel(this, this.top, LIST_BOTTOM, {
      item: r.result.item,
      title: `${tip.name}${times}`,
      hidden: locked,
      about: locked ? sourceText(r) : (ABOUT[r.result.item] ?? tip.text),
      ...(locked
        ? {}
        : {
            lines: r.ingredients.map((ing) => ({
              item: ing.item,
              have: haveCount(this.state, ing.item, chests),
              need: ing.count,
            })),
            button: {
              text: "Craft",
              enabled: canCraft(this.state, r, chests),
              run: () => this.craftShown(),
            },
          }),
    });
  }

  /** Craft the recipe the detail panel shows. */
  private craftShown(): void {
    const g = this.state;
    const index = this.grid.shown;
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
      this.say(
        why ? reasonText(why) : `You make ${withArticle(name.toLowerCase())}.`,
      ),
    );
  }

  private close(): void {
    closeWindow(this);
  }
}
