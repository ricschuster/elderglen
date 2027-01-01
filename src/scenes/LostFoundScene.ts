import Phaser from "phaser";
import { lostItemsFor, lostName } from "../core/lostfound";
import type { GameState } from "../core/save";
import { closeWhenDone, dispatch, followGuest } from "./guestlive";
import { tipOn, type Tip } from "./marks";
import { frame, hintLine } from "./panel";
import { picture } from "./pixel-marks";
import { STATE_KEY } from "./state";
import { button, COLOR, INK, TEXT } from "./ui-kit";
import { itemCell } from "./ui-items";

const GRID = { x: 48, y: 100, cols: 13, rows: 4, size: 64 };

/**
 * The lost and found box in the village hall (note 110): the things of a player whose cabin the host demolished
 * wait here, as cells with their pictures (note 167). One press takes what fits into the pack; the rest stays.
 * The farm is paused behind it.
 */
export class LostFoundScene extends Phaser.Scene {
  private state!: GameState;
  private message!: Phaser.GameObjects.Text;
  private money!: Phaser.GameObjects.Text;
  private parts: { destroy(): void }[] = [];
  private tips: Tip[] = [];
  private cursor = 0;

  constructor() {
    super("lostfound");
  }

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
  }

  create(): void {
    const { message, money } = frame(this, "Lost and found", () =>
      this.close(),
    );
    this.message = message;
    this.money = money;
    this.parts = [];
    this.cursor = 0;
    const coin = this.add
      .image(money.x - 18, money.y + 12, picture(this, "mark-coin"))
      .setScale(2);
    tipOn(coin, "Your money");
    hintLine(this, "Arrows: move   Enter: take everything   Esc: close");
    const kb = this.input.keyboard;
    kb?.on("keydown-LEFT", () => this.pick(-1));
    kb?.on("keydown-RIGHT", () => this.pick(1));
    kb?.on("keydown-UP", () => this.pick(-GRID.cols));
    kb?.on("keydown-DOWN", () => this.pick(GRID.cols));
    kb?.on("keydown-ENTER", () => this.take());
    followGuest(
      this,
      () => this.refresh(),
      (text) => this.message.setText(text),
    );
    closeWhenDone(this);
    this.refresh();
  }

  private take(): void {
    if (!lostItemsFor(this.state, this.state.players.localId).length) return;
    const why = dispatch(this.state, { kind: "lostfound-take" });
    if (why !== "sent")
      this.message.setText(why ?? "You take your things back.");
    this.refresh();
  }

  private pick(step: number): void {
    if (!this.tips.length) return;
    this.tips[this.cursor]?.focus(false);
    this.cursor = Phaser.Math.Clamp(
      this.cursor + step,
      0,
      this.tips.length - 1,
    );
    this.tips[this.cursor]!.focus(true);
  }

  private refresh(): void {
    const g = this.state;
    this.money.setText(`${g.money}g`);
    for (const o of this.parts) o.destroy();
    this.parts = [];
    this.tips = [];
    const items = lostItemsFor(g, g.players.localId);
    const step = GRID.size + 2;
    if (!items.length) {
      this.parts.push(
        this.add.text(GRID.x, GRID.y, "Nothing of yours is here", TEXT.body),
        this.add.text(
          GRID.x,
          GRID.y + 36,
          "Things from a demolished cabin wait here.",
          { ...TEXT.small, color: INK.ink },
        ),
      );
      return;
    }
    const shown = items.slice(0, GRID.cols * GRID.rows);
    shown.forEach((s, i) => {
      const x = GRID.x + (i % GRID.cols) * step;
      const y = GRID.y + Math.floor(i / GRID.cols) * step;
      const name = lostName(s.id);
      const cell = itemCell(this, x, y, {
        item: s.id,
        count: s.count,
        short: name,
      });
      this.tips.push(tipOn(cell.hit, `${name}  x${s.count}`));
      this.parts.push(cell);
    });
    if (items.length > shown.length)
      this.parts.push(
        this.add.text(
          GRID.x,
          GRID.y + GRID.rows * step,
          `+${items.length - shown.length}`,
          TEXT.body,
        ),
      );
    const take = button(this, 368, 380, 224, 44, "Take everything", () =>
      this.take(),
    );
    const ring = this.add
      .rectangle(368, 380, 224, 44)
      .setOrigin(0)
      .setStrokeStyle(3, COLOR.gold);
    this.parts.push(take, ring);
    this.cursor = Math.min(this.cursor, this.tips.length - 1);
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
