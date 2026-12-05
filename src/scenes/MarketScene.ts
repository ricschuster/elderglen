import Phaser from "phaser";
import { counterName, type CounterEntry } from "../core/festivals";
import {
  buyAtStall,
  marketClosedLine,
  marketProblem,
  marketStock,
  stallName,
  type Stall,
} from "../core/nightmarket";
import { claimHotDrink, drinkProblem } from "../core/marketpier";
import type { GameState } from "../core/save";
import { frame, Menu, TOUCH_ROW_H } from "./panel";
import { STATE_KEY } from "./state";
import { currentSession, GuestSession } from "../net/session";
import { closeWhenDone, followGuest } from "./guestlive";
import { festivalAsk } from "./farm-festival-net";
import { TEXT, INK } from "./ui-kit";

/**
 * One Winter Night Market stall (note 14), opened from a `market-stall` service
 * on the Hearthwell square. A plain buy list with placeholder art: closed lines
 * before 17:00 and after midnight, otherwise the evening's stock. Rules live in
 * `core/nightmarket.ts`.
 */
export interface MarketData {
  stall: Stall;
}

export class MarketScene extends Phaser.Scene {
  private state!: GameState;
  private stall: Stall = "lantern";
  private menu?: Menu;
  private money!: Phaser.GameObjects.Text;
  private message!: Phaser.GameObjects.Text;

  constructor() {
    super("market");
  }

  init(data?: MarketData): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.stall = data?.stall ?? "lantern";
  }

  create(): void {
    followGuest(
      this,
      () => this.refresh(),
      (t) => {
        this.message.setText(t);
        this.refresh();
      },
    );
    closeWhenDone(this);
    const { money, message } = frame(this, stallName(this.stall), () =>
      this.close(),
    );
    this.money = money;
    this.message = message;
    const closed = marketClosedLine(
      this.state.day.clock.day,
      this.state.day.clock.minutes,
    );
    this.refresh();
    if (closed) {
      this.message.setText(closed);
      this.input.keyboard?.on("keydown-ENTER", () => this.close());
      return;
    }
    this.add.text(24, 500, "Arrows: move   Enter: buy   Esc: close", {
      ...TEXT.body,
      color: INK.inkSoft,
    });
    this.menu = new Menu(this, {
      x: 24,
      y: 64,
      w: 700,
      title: "For sale",
      buttonsOnly: true,
      rowH: TOUCH_ROW_H,
      visible: 6,
    });
    this.menu.setFocus(true);
    const kb = this.input.keyboard;
    kb?.on("keydown-UP", () => this.menu?.move(-1));
    kb?.on("keydown-DOWN", () => this.menu?.move(1));
    kb?.on("keydown-ENTER", () => this.menu?.press(0));
    this.refresh();
  }

  private buy(e: CounterEntry): void {
    const net = currentSession();
    if (net instanceof GuestSession) {
      // The host judges it and the stock is one for the world (note 108).
      const line = marketStock(this.stall, this.state.day.clock.day).findIndex(
        (s) => JSON.stringify(s) === JSON.stringify(e),
      );
      if (line >= 0)
        net.sendIntent({ kind: "market-buy", stall: this.stall, line });
      return;
    }
    const why = marketProblem(this.state, this.stall, e);
    if (why === undefined && buyAtStall(this.state, this.stall, e))
      this.message.setText(`You buy the ${counterName(e)}.`);
    else this.message.setText(why ?? "");
    this.refresh();
  }

  /** The road trader's free hot drink, once an evening (note 14, attraction 1). */
  private drink(): void {
    // In a session the host gives the drink to this player (their own energy and their own "once", note 111).
    const net = currentSession();
    if (net) {
      festivalAsk(net, { kind: "pier-drink" }, (why) => {
        this.message.setText(why ?? "You take the hot drink.");
        this.refresh();
      });
      return;
    }
    this.message.setText(claimHotDrink(this.state).line);
    this.refresh();
  }

  private refresh(): void {
    const g = this.state;
    this.money.setText(`Money ${g.money}g`);
    if (!this.menu) return;
    const drink =
      this.stall === "trader"
        ? [
            {
              label: "Hot drink",
              detail: "free, once an evening",
              dim: drinkProblem(g) !== undefined,
              buttons: [{ text: "Take", run: () => this.drink() }],
            },
          ]
        : [];
    this.menu.setRows([
      ...drink,
      ...marketStock(this.stall, g.day.clock.day).map((e) => ({
        label: counterName(e),
        detail: `${e.price}g`,
        dim: marketProblem(g, this.stall, e) !== undefined,
        buttons: [{ text: "Buy", run: () => this.buy(e) }],
      })),
    ]);
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
