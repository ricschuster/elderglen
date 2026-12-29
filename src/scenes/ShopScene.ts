import type { FarmScene } from "./FarmScene";
import { audio } from "../audio/engine";
import Phaser from "phaser";
import type { Intent } from "../core/protocol";
import { currentSession, GuestSession } from "../net/session";
import { closeWhenDone, followGuest } from "./guestlive";
import { itemById } from "../core/items";
import { itemTip } from "../core/itemtip";
import { hallLine, hallWants } from "../core/hallwants";
import { seedFacts } from "../core/seedfacts";
import { cropOfSeed } from "../core/items";
import guideText from "../content/guide-text.json";
import { iconKey } from "./art";
import type { GameState } from "../core/save";
import { sellMultiplier } from "../core/professions";
import { sell } from "../core/shop";
import { packStep, sellCount } from "../core/packview";
import { BackpackGrid, PACK_COLS, PACK_W } from "./backpack-grid";
import { Purse } from "./purse";
import { SELLER_NAME } from "../core/courtship";
import {
  furnStyle,
  offerIds,
  offerPrice,
  shopBuy,
  type ShopStock,
} from "../core/shopoffers";
import { frame, Menu, type Row, hintLine } from "./panel";
import { STATE_KEY } from "./state";
import { button, INK, TEXT, type UiButton } from "./ui-kit";

/**
 * The shop screen, drawn over the farm (note 150): the goods on sale in a list on top, the whole
 * backpack as a grid below with the purse beside it. A click on a good buys it; a click on a
 * slot sells the stack. The farm is paused while it is open, so the day clock stands still.
 */

const PACK_X = 44;
const PACK_Y = 326;
const SIDE_X = PACK_X + PACK_W + 18;
const SIDE_W = 916 - SIDE_X;
/** The guide's line about an item says what it does; the item tip is the fallback. */
const ABOUT: Record<string, string> = guideText.items;

/** The title of each furniture corner (note 132). */
const FURN_TITLES: Record<string, string> = {
  "furn-human": "Odette's furniture corner",
  "furn-elf": "Aurelle's furniture corner",
  "furn-dwarf": "Dunmar's furniture corner",
  "furn-wizard": "Rosmarin's furniture corner",
};

export class ShopScene extends Phaser.Scene {
  private state!: GameState;
  private buyMenu!: Menu;
  private pack!: BackpackGrid;
  private purse!: Purse;
  private message!: Phaser.GameObjects.Text;
  /** 0 is the list of goods, 1 the backpack. */
  private column: 0 | 1 = 0;
  /** The keyboard's or finger's slot in the backpack. */
  private slotAt = 0;
  /** The slot under the mouse. */
  private hover: number | undefined;
  /** A tapped slot shows its two sell buttons. */
  private tapped = false;
  private sellButtons: UiButton[] = [];
  /** A good the hall wants, of which one was just sold: the next "all" sells the rest. */
  private warned: string | undefined;
  /** The line between the list and the backpack that says what the picked thing is. */
  private about!: Phaser.GameObjects.Text;
  private buyIds: string[] = [];
  /** The fisher's counter sells rods, bait and lures; the general store the rest (note 75). */
  private fisher = false;
  /** Thalwen's pin stall sells the Homeward pin only (note 09). */
  private pin = false;
  private trader = false;
  /** The rain peddler sells the promise token only (note 12). */
  private rain = false;
  /** The hermit sells one elderfruit, at a very high price (note 39). */
  private hermit = false;
  private herb = false;

  constructor() {
    super("shop");
  }

  /** The special counter this screen shows, if any. */
  private stockName: ShopStock | undefined;

  init(data?: { stock?: ShopStock }): void {
    this.stockName = data?.stock;
    this.hermit = data?.stock === "hermit";
    this.trader = data?.stock === "trader";
    this.rain = data?.stock === "rain";
    this.herb = data?.stock === "herb";
    this.fisher = data?.stock === "fisher";
    this.pin = data?.stock === "pin";
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.column = 0;
    this.slotAt = 0;
    this.hover = undefined;
    this.tapped = false;
    this.sellButtons = [];
    this.warned = undefined;
  }

  create(): void {
    followGuest(
      this,
      () => this.refresh(),
      (t) => this.say(t),
    );
    closeWhenDone(this);
    const { message } = frame(
      this,
      furnStyle(this.stockName)
        ? (FURN_TITLES[this.stockName ?? ""] ?? "Furniture")
        : this.fisher
          ? "Fisher"
          : this.pin
            ? "Thalwen"
            : this.rain
              ? SELLER_NAME
              : this.trader
                ? "Road trader"
                : this.hermit
                  ? "Hermit"
                  : this.herb
                    ? "Old Greencoat"
                    : "Shop",
      () => this.close(),
    );
    this.message = message.setY(475);
    hintLine(
      this,
      "Enter: 1   Space: 5 or all   Tab: list or backpack   Esc: close",
    ).setY(496);
    this.about = this.add.text(48, 282, "", {
      ...TEXT.body,
      color: INK.inkSoft,
      wordWrap: { width: 864 },
      lineSpacing: -2,
      maxLines: 2,
    });
    this.buyIds = [];
    this.buyMenu = new Menu(this, {
      x: 44,
      y: 46,
      w: 872,
      title: "",
      highTitle: true,
      rowH: 50,
      visible: 4,
      onCursor: () => {
        this.column = 0;
        this.tapped = false;
        this.redraw();
      },
      onHover: (row) => this.describeBuy(row),
      onRowClick: (row, p) =>
        this.buy(row, (p.event as MouseEvent).shiftKey ? 5 : 1),
    });
    this.input.mouse?.disableContextMenu();
    this.purse = new Purse(this, SIDE_X, PACK_Y + 4, SIDE_W);
    this.pack = new BackpackGrid(this, this.state, {
      x: PACK_X,
      y: PACK_Y,
      look: (id) => ({
        dim: !this.sellable(id),
        wanted: hallWants(this.state, id),
      }),
      onClick: (i, p) => this.clickSlot(i, p),
      onHover: (i) => {
        this.hover = i;
        this.describe();
      },
    });
    const kb = this.input.keyboard;
    kb?.addCapture("TAB");
    kb?.on("keydown-UP", () => this.step(0, -1));
    kb?.on("keydown-DOWN", () => this.step(0, 1));
    kb?.on("keydown-LEFT", () => this.step(-1, 0));
    kb?.on("keydown-RIGHT", () => this.step(1, 0));
    kb?.on("keydown-TAB", () => this.focus(this.column === 0 ? 1 : 0));
    kb?.on("keydown-ENTER", () => this.key(false));
    kb?.on("keydown-SPACE", () => this.key(true));
    this.refresh();
    this.focus(0);
    const farm = this.scene.get("farm") as FarmScene;
    if (farm.shopWord) this.message.setText(farm.shopWord);
    farm.shopWord = "";
  }

  private focus(column: 0 | 1): void {
    this.column = column;
    this.tapped = false;
    this.buyMenu.setFocus(column === 0);
    this.redraw();
  }

  private step(dx: number, dy: number): void {
    if (this.column === 0) {
      if (dy !== 0) this.buyMenu.move(dy);
      else this.focus(1);
      return;
    }
    const next = packStep(this.slotAt, dx, dy, PACK_COLS, this.pack.size);
    if (next === "out") return this.focus(0);
    if (next !== this.slotAt) audio.sfx("ui.move");
    this.slotAt = next;
    this.tapped = false;
    this.redraw();
  }

  /** Enter (one) or Space (five, or all). */
  private key(many: boolean): void {
    if (this.column === 1) return this.sellSlot(this.slotAt, many);
    if (many && furnStyle(this.stockName)) return;
    this.buy(this.buyMenu.cursor, many ? 5 : 1);
  }

  private sellable(id: string): boolean {
    const def = itemById(id);
    return !!def && !def.keep;
  }

  private clickSlot(i: number, p: Phaser.Input.Pointer): void {
    this.slotAt = i;
    this.column = 1;
    this.buyMenu.setFocus(false);
    const stack = this.state.inventory.slot(i);
    if (p.wasTouch) {
      // A finger picks first; the two buttons sell.
      this.tapped = !!stack;
      audio.sfx("ui.move");
      return this.redraw();
    }
    this.tapped = false;
    const one = p.rightButtonDown() || (p.event as MouseEvent).shiftKey;
    this.sellSlot(i, !one);
  }

  /**
   * A guest's buy or sell becomes an intent for the host; the shop redraws when the `applied`
   * comes back. True when this was a guest's click (handled), so the caller stops. The backpack
   * stays with the host for now.
   */
  private guestAsks(intent: Intent | undefined): boolean {
    const net = currentSession();
    if (!(net instanceof GuestSession)) return false;
    if (!intent) this.say("Only the host can do that for now.");
    else net.sendIntent(intent);
    return true;
  }

  private say(text: string): void {
    this.message.setText(text);
    this.refresh();
  }

  private buy(row: number, n: number): void {
    const g = this.state;
    const id = this.buyIds[row];
    if (id === undefined) return;
    this.warned = undefined;
    const def = itemById(id)!;
    const price = offerPrice(g, this.stockName, id);
    const many = furnStyle(this.stockName) ? 1 : n;
    if (this.guestAsks({ kind: "buy", id, n: many, stock: this.stockName }))
      return;
    const refused = shopBuy(g, this.stockName, id, many);
    if (refused !== undefined) {
      audio.sfx("ui.error");
      return this.say(refused);
    }
    audio.sfx("money.buy");
    this.say(
      this.hermit
        ? `Bought an elderfruit for ${price}g and ate it.`
        : `Bought ${def.name}${many > 1 ? ` x${many}` : ""} for ${price * many}g.`,
    );
  }

  private sellSlot(i: number, all: boolean): void {
    const g = this.state;
    const stack = g.inventory.slot(i);
    if (!stack) return;
    const { id, count } = stack;
    const def = itemById(id);
    if (!def || def.keep) {
      audio.sfx("ui.error");
      return this.say("The shop does not buy that.");
    }
    const wanted = hallWants(g, id);
    const warned = this.warned === id;
    const n = sellCount(count, all, wanted, warned);
    const held = all && wanted && !warned && count > 1;
    this.warned = held ? id : undefined;
    if (this.guestAsks({ kind: "sell", id, n })) {
      if (held) this.say(`The village hall wants ${def.name}. Selling just 1.`);
      return;
    }
    const mult = sellMultiplier(g.skills, id);
    const earned = sell(g.inventory, g, id, n, mult);
    g.cave.addEarnings(earned, g.day.clock.day + 1);
    audio.sfx("money.sell");
    this.say(
      held
        ? `Sold just 1: the village hall wants ${def.name}. Sell again for the rest.`
        : `Sold ${n} ${def.name} for ${earned}g.`,
    );
  }

  /** Say what a thing on sale is. */
  private describeBuy(row: number): void {
    const id = this.buyIds[row];
    if (id === undefined) return void this.about.setText("");
    const def = itemById(id);
    const tip = itemTip(id);
    // A seed says what it will do (seasons, days, price, too late or not).
    const facts = cropOfSeed(id)
      ? seedFacts(id, this.state.day.clock.day)
      : undefined;
    // Something to buy with no words of its own: its sell price would mislead.
    const text =
      facts?.lines.join(" ") ??
      ABOUT[id] ??
      (def?.description || tip.kind !== "Item" ? tip.text : "");
    this.about.setText(text ? `${tip.name}: ${text}` : tip.name);
  }

  /** Say what the slot under the mouse or cursor holds, else what the list points at. */
  private describe(): void {
    const at = this.hover ?? (this.column === 1 ? this.slotAt : undefined);
    if (at === undefined) return this.describeBuy(this.buyMenu.cursor);
    const g = this.state;
    const stack = g.inventory.slot(at);
    if (!stack) return void this.about.setText("");
    const { id, count } = stack;
    const tiers = g.toolTiers as Record<string, number>;
    const tip = itemTip(id, tiers[id.replace("tool:", "")] ?? 0);
    const def = itemById(id);
    const unit = Math.floor(
      (def?.sellPrice ?? 0) * sellMultiplier(g.skills, id),
    );
    const price = !this.sellable(id)
      ? "The shop does not buy this."
      : count > 1
        ? `Sells for ${unit}g each, ${unit * count}g for all ${count}.`
        : `Sells for ${unit}g.`;
    // The price line comes first, so a long description cannot push it off.
    const words = ABOUT[id] ?? (tip.kind === "Item" ? "" : tip.text);
    this.about.setText(
      `${tip.name}: ${[price, hallLine(g, id)].filter(Boolean).join(" ")}\n${words.replace(/\n/g, " ")}`,
    );
  }

  private refresh(): void {
    const g = this.state;
    const stock = offerIds(g, this.stockName);
    const rows: Row[] = stock.map((id, row) => {
      const price = offerPrice(g, this.stockName, id);
      // Said in words, not by colour.
      const short = price - g.money;
      return {
        label: itemById(id)!.name,
        icon: iconKey(id) ?? "",
        detail:
          short > 0
            ? `${short}g short     ${price}g`
            : `have ${g.inventory.count(id)}     ${price}g`,
        coin: true,
        faded: short > 0,
        buttons: furnStyle(this.stockName)
          ? []
          : [{ text: "x5", run: () => this.buy(row, 5) }],
      };
    });
    this.buyIds = stock;
    this.buyMenu.setRows(rows);
    this.redraw();
  }

  /** The purse, the backpack, its buttons and the line about the picked thing. */
  private redraw(): void {
    if (!this.pack) return;
    this.purse.set(this.state.money);
    this.pack.draw(this.column === 1 ? this.slotAt : undefined);
    for (const b of this.sellButtons.splice(0)) b.destroy();
    const stack = this.tapped
      ? this.state.inventory.slot(this.slotAt)
      : undefined;
    if (stack && this.sellable(stack.id)) {
      const w = (SIDE_W - 8) / 2;
      const sellIt = (all: boolean) => () => this.sellSlot(this.slotAt, all);
      this.sellButtons = [
        button(this, SIDE_X, PACK_Y + 68, w, 48, "Sell 1", sellIt(false)),
        button(
          this,
          SIDE_X + w + 8,
          PACK_Y + 68,
          w,
          48,
          "Sell all",
          sellIt(true),
        ),
      ];
    }
    this.describe();
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
