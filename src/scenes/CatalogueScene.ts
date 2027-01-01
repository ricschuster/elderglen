import Phaser from "phaser";
import type { GameState } from "../core/save";
import {
  catalogueStock,
  takeCatalogueCopy,
  STYLE_NAMES,
  type FurnitureDef,
  type FurnitureStyle,
} from "../core/furniture";
import { frame, hintLine, LIST_BOTTOM } from "./panel";
import { STATE_KEY } from "./state";
import { CellGrid, detailPanel, DETAIL_W, DETAIL_X } from "./item-grid";
import { itemIcon } from "./ui-items";

const TOP = 84;
const COLS = 8;
/** Standing pieces first, then what hangs on the wall, then rugs. */
const group = (f: FurnitureDef) => (f.rug ? 2 : f.wall ? 1 : 0);

/**
 * The placed Furniture Catalogue (notes 10 and 167): every piece as a picture, free, as many
 * copies as the backpack has room for. Opened with Action on the catalogue in the house.
 */
export class CatalogueScene extends Phaser.Scene {
  private state!: GameState;
  private style: FurnitureStyle = "brimmer";
  private pieces: FurnitureDef[] = [];
  private grid!: CellGrid;
  private detail: { destroy(): void }[] = [];
  private message!: Phaser.GameObjects.Text;

  constructor() {
    super("catalogue");
  }

  init(data?: { style?: FurnitureStyle }): void {
    this.style = data?.style ?? "brimmer";
    this.state = this.registry.get(STATE_KEY) as GameState;
  }

  create(): void {
    const { message } = frame(
      this,
      `${STYLE_NAMES[this.style]} Furniture Catalog`,
      () => this.close(),
    );
    this.message = message;
    this.detail = [];
    this.pieces = catalogueStock(this.style).sort(
      (a, b) => group(a) - group(b),
    );
    this.grid = new CellGrid(this, {
      y: TOP,
      cols: COLS,
      bottom: LIST_BOTTOM,
      cells: () => this.pieces.map((f) => ({ item: f.id })),
      onShow: () => this.drawDetail(),
    });
    hintLine(this, "Arrows: move   Enter: take a copy   Esc: close");
    const kb = this.input.keyboard;
    kb?.on("keydown-LEFT", () => this.grid.move(-1, 0));
    kb?.on("keydown-RIGHT", () => this.grid.move(1, 0));
    kb?.on("keydown-UP", () => this.grid.move(0, -1));
    kb?.on("keydown-DOWN", () => this.grid.move(0, 1));
    kb?.on("keydown-ENTER", () => this.takeShown());
    this.grid.draw();
  }

  private drawDetail(): void {
    for (const o of this.detail) o.destroy();
    this.detail = [];
    const f = this.pieces[this.grid.shown];
    if (!f) return;
    this.detail = detailPanel(this, TOP, LIST_BOTTOM, {
      item: f.id,
      title: f.name,
      about:
        f.description ??
        (f.rug
          ? "A rug. You can walk on it."
          : f.wall
            ? "Hangs on a wall."
            : "Stands on the floor."),
      button: { text: "Take", enabled: true, run: () => this.takeShown() },
    });
    const big = itemIcon(this, DETAIL_X + DETAIL_W / 2, TOP + 222, f.id, 160);
    if (big) this.detail.push(big);
  }

  private takeShown(): void {
    const f = this.pieces[this.grid.shown];
    if (!f) return;
    const r = takeCatalogueCopy(this.state, f.id, this.style);
    this.message.setText(
      r.ok
        ? "Taken. Hold it in the house and press Use to place it."
        : "Your pack is full.",
    );
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
