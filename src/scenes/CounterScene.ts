import Phaser from "phaser";
import { audio } from "../audio/engine";
import guideText from "../content/guide-text.json";
import { hallLine, hallWants } from "../core/hallwants";
import { cropOfSeed, itemById } from "../core/items";
import { itemTip } from "../core/itemtip";
import { packStep, sellCount } from "../core/packview";
import type { Intent } from "../core/protocol";
import type { GameState } from "../core/save";
import { seedFacts } from "../core/seedfacts";
import {
  COUNTER_KEEPERS,
  keeperShown,
  shortWords,
  type CounterId,
  type GoodsPrice,
} from "../core/shopkeepers";
import type { MarkName } from "../core/marks";
import { iconKey } from "./art";
import { BackpackGrid, PACK_COLS, PACK_W } from "./backpack-grid";
import type { FarmScene } from "./FarmScene";
import { dispatch, followGuest } from "./guestlive";
import { fitIcon } from "./icon-fit";
import { mark, type Drawn } from "./marks";
import type { KeyHelp } from "./keyhelp";
import { frame, hintLine, Menu, type Row } from "./panel";
import { picture } from "./pixel-marks";
import { addPortrait } from "./portrait";
import { Purse } from "./purse";
import { daysNumber } from "./row-bits";
import { STATE_KEY } from "./state";
import {
  button,
  INK,
  inset,
  nameplate,
  portraitWell,
  TEXT,
  type UiButton,
} from "./ui-kit";

/**
 * The one shop screen (note 153), drawn over the paused farm for every counter: the keeper and
 * their greeting at the left, the goods at the top right, a line about the picked thing, and the
 * whole backpack below with the purse beside it. A click on a good buys it; a click on a slot
 * sells the stack.
 *
 * A counter is a scene that extends this one and calls `openCounter` with what it sells, from
 * `create` or after a question (`ask.ts`). `rows` is asked again after every deal.
 */

/** One thing on sale, or a service worked like one. */
export interface CounterRow {
  name: string;
  /** The item it is: its picture and its words, unless `icon` or `about` is given. */
  item?: string;
  /** A texture key. */
  icon?: string;
  /** A mark over the icon's corner (`Row.badge`). */
  badge?: MarkName;
  /** How many the player has, shown while the row can be bought. */
  have?: number;
  /** The price in coin. */
  coin?: number;
  /** The price in show tokens (a festival's prize table), in place of coin. */
  tokens?: number;
  /** A picture drawn by the counter itself, where no texture key will do (a hat). */
  art?: Row["art"];
  /** Words where a price would stand, for what costs nothing: "free". */
  note?: string;
  /** The goods in the price: each shown with its picture, before the coin. */
  goods?: readonly GoodsPrice[];
  /** Why it cannot be done now, beside what the price lacks (which is worked out here). */
  why?: string;
  /** Has the x5 button. */
  five?: boolean;
  /** What it is or does, for the line under the goods. */
  about?: string;
  /** Damage or defense, on the row and on the line under the goods. */
  stats?: readonly CounterStat[];
  /** Work under way, as a day mark and a number at the row's end. */
  days?: { left: number; total: number };
  /** The larger picture for the band under a list with `band` (a texture key). */
  big?: string | undefined;
  /** Buy `n`, or do it. A faded row runs too, so that `run` can say no in words. */
  run: (n: number) => void;
}

/** A number of a weapon, boot or ring, shown as its mark and the number (note 167). */
export interface CounterStat {
  mark: "damage" | "shield";
  value: number;
}

const statWords = (s: CounterStat): string =>
  `${s.mark === "damage" ? "Damage" : "Defense"} ${s.value}`;
/** One mark and its number, with the gap after them. */
const STAT_W = 66;

/** A sale: what it earned, why it was refused, or "sent" while a guest waits for the host. */
export type Sale = { earned: number } | { refused: string } | "sent";

export interface CounterBuys {
  takes: (id: string) => boolean;
  /** The coin for one. */
  unit: (id: string) => number;
  /** How many "all" sells; the picked stack when absent. */
  count?: (id: string) => number;
  sell: (id: string, n: number) => Sale;
}

export interface CounterView {
  title: string;
  /** The keeper and greeting, by their entry in `content/shop-keepers.json`. */
  keeper: CounterId;
  rows: () => CounterRow[];
  /** What the counter buys. A counter that buys nothing shows the backpack faded. */
  buys?: CounterBuys;
  /** A shorter list, with a band under it for the picked row's larger picture. */
  band?: boolean;
  /** A second purse under the coin, for a counter that also takes something else. */
  purseNote?: () => string;
}

const LEFT_X = 44;
const LEFT_W = 188;
const TOP_Y = 44;
const WELL = 144;
const LIST_X = LEFT_X + LEFT_W + 12;
const LIST_W = 916 - LIST_X;
const WORDS_Y = TOP_Y + WELL + 40;
/** The band's picture, left of the words about the row. */
const BAND = { y: 238, w: 120, h: 84 };
const PACK_X = 44;
const PACK_Y = 326;
const SIDE_X = PACK_X + PACK_W + 18;
const SIDE_W = 916 - SIDE_X;
/** The guide's line about an item says what it does; the item tip is the fallback. */
const ABOUT: Record<string, string> = guideText.items;

export abstract class CounterScene extends Phaser.Scene {
  protected state!: GameState;
  private view!: CounterView;
  private buyMenu!: Menu;
  private rows: CounterRow[] = [];
  private pack: BackpackGrid | undefined;
  private purse!: Purse;
  private note: Phaser.GameObjects.Text | undefined;
  private message!: Phaser.GameObjects.Text;
  private keys!: KeyHelp;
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
  private bigShown: Phaser.GameObjects.Image | undefined;
  private aboutX = LIST_X;

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    // The scene object is used again: nothing of the last visit may be drawn on.
    this.pack = undefined;
  }

  /** Draw the shop. Once a visit. */
  protected openCounter(view: CounterView): void {
    this.view = view;
    this.rows = [];
    this.column = 0;
    this.slotAt = 0;
    this.hover = undefined;
    this.tapped = false;
    this.sellButtons = [];
    this.warned = undefined;
    this.bigShown = undefined;
    this.aboutX = view.band ? LIST_X + BAND.w + 12 : LIST_X;
    followGuest(
      this,
      () => this.refresh(),
      (t) => this.say(t),
    );
    const { message } = frame(this, "", () => this.close());
    // On the key caps' line: a full backpack leaves no line of its own, so one hides the other (`tell`).
    this.message = message.setY(488);
    const five = view.rows().some((r) => r.five);
    const space = [five ? "5" : "", view.buys ? "all" : ""].filter(Boolean);
    this.keys = hintLine(
      this,
      [
        view.buys || five ? "Enter: 1" : "Enter: choose",
        ...(space.length > 0 ? [`Space: ${space.join(" or ")}`] : []),
        "Tab: list or backpack",
        "Esc: close",
      ].join("   "),
    ).setY(488);
    this.drawKeeper();
    this.add.text(LIST_X, TOP_Y, view.title, TEXT.title);
    if (view.band) inset(this, LIST_X, BAND.y, BAND.w, BAND.h);
    this.about = this.add.text(this.aboutX, view.band ? 244 : 285, "", {
      ...TEXT.body,
      color: INK.inkSoft,
      wordWrap: { width: LIST_X + LIST_W - this.aboutX },
      lineSpacing: -2,
      maxLines: view.band ? 3 : 2,
    });
    this.buyMenu = new Menu(this, {
      x: LIST_X,
      y: TOP_Y,
      w: LIST_W,
      title: "",
      highTitle: true,
      rowH: 52,
      visible: view.band ? 3 : 4,
      onCursor: () => {
        this.column = 0;
        this.tapped = false;
        this.redraw();
      },
      onHover: (row) => this.describeRow(row),
      onRowClick: (row, p) =>
        this.buy(row, (p.event as MouseEvent).shiftKey ? 5 : 1),
    });
    this.input.mouse?.disableContextMenu();
    this.purse = new Purse(this, SIDE_X, PACK_Y + 4, SIDE_W);
    this.note = undefined;
    if (view.purseNote) {
      inset(this, SIDE_X, PACK_Y + 66, SIDE_W, 44);
      this.add
        .image(SIDE_X + 32, PACK_Y + 88, picture(this, "mark-token"))
        .setScale(2);
      this.note = this.add
        .text(SIDE_X + SIDE_W / 2, PACK_Y + 88, "", TEXT.body)
        .setOrigin(0.5);
    }
    this.pack = new BackpackGrid(this, this.state, {
      x: PACK_X,
      y: PACK_Y,
      look: (id) => ({
        dim: !this.takes(id),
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
    if (farm.shopWord) this.tell(farm.shopWord);
    farm.shopWord = "";
  }

  /** The keeper's portrait, or the stall's own picture, with the name and the greeting under it. */
  private drawKeeper(): void {
    const who = keeperShown(this.state, this.view.keeper);
    const x = LEFT_X + (LEFT_W - WELL) / 2;
    if (who.portrait) addPortrait(this, who.portrait, x, TOP_Y, WELL, true);
    else this.drawSign(x);
    nameplate(this, LEFT_X + LEFT_W / 2, TOP_Y + WELL + 18, who.name, true);
    inset(this, LEFT_X, WORDS_Y, LEFT_W, 320 - WORDS_Y);
    this.add
      .text(LEFT_X + LEFT_W / 2, (WORDS_Y + 320) / 2 - 1, who.greeting, {
        ...TEXT.body,
        align: "center",
        wordWrap: { width: LEFT_W - 20 },
        lineSpacing: -2,
        maxLines: 4,
      })
      .setOrigin(0.5);
  }

  private drawSign(x: number): void {
    const { inner } = portraitWell(this, x, TOP_Y, WELL);
    const k = COUNTER_KEEPERS[this.view.keeper]!;
    const cx = x + WELL / 2;
    const cy = TOP_Y + WELL / 2;
    const [cropX = 0, cropY = 0, size = 0] = k.crop ?? [];
    if (k.picture && size > 0 && this.textures.exists(k.picture)) {
      const scale = Math.floor(inner / size);
      this.add
        .image(
          cx - (cropX + size / 2) * scale,
          cy - (cropY + size / 2) * scale,
          k.picture,
        )
        .setOrigin(0)
        .setScale(scale)
        .setCrop(cropX, cropY, size, size);
      return;
    }
    const key = iconKey(k.item);
    if (key) fitIcon(this.add.image(cx, cy, key), key, 96);
  }

  /** Put the cursor on the first good, for a list that has just become another one. */
  protected firstRow(): void {
    this.buyMenu.cursor = 0;
  }

  private focus(column: 0 | 1): void {
    this.column = column;
    this.tapped = false;
    this.buyMenu.setFocus(column === 0);
    this.redraw();
  }

  private step(dx: number, dy: number): void {
    this.tell("");
    if (this.column === 0) {
      if (dy !== 0) this.buyMenu.move(dy);
      else this.focus(1);
      return;
    }
    const next = packStep(this.slotAt, dx, dy, PACK_COLS, this.pack!.size);
    if (next === "out") return this.focus(0);
    if (next !== this.slotAt) audio.sfx("ui.move");
    this.slotAt = next;
    this.tapped = false;
    this.redraw();
  }

  /** Enter (one) or Space (five, or all). */
  private key(many: boolean): void {
    if (this.column === 1) return this.sellSlot(this.slotAt, many);
    if (many && !this.rows[this.buyMenu.cursor]?.five) return;
    this.buy(this.buyMenu.cursor, many ? 5 : 1);
  }

  private takes(id: string): boolean {
    return this.view.buys?.takes(id) === true;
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

  /** The line at the foot: what was said, or the key caps when there is nothing to say. */
  private tell(text: string): void {
    this.message.setText(text);
    this.keys.setVisible(text === "");
  }

  protected say(text: string): void {
    this.tell(text);
    this.refresh();
  }

  /** Say no, with its sound. */
  protected refuse(text: string): void {
    audio.sfx("ui.error");
    this.say(text);
  }

  /**
   * Send a deal through the dispatcher (note 108 group 5). `done` is the line when it worked; a
   * guest's answer comes later.
   */
  protected act(
    intent: Intent,
    done: string | (() => string),
    cue: Parameters<typeof audio.sfx>[0] = "money.buy",
  ): void {
    const why = dispatch(this.state, intent);
    if (why === "sent") return;
    if (why !== undefined) return this.refuse(why);
    audio.sfx(cue);
    this.say(typeof done === "string" ? done : done());
  }

  private buy(at: number, n: number): void {
    const row = this.rows[at];
    if (!row) return;
    this.warned = undefined;
    row.run(row.five ? n : 1);
  }

  private sellSlot(i: number, all: boolean): void {
    const stack = this.state.inventory.slot(i);
    if (!stack) return;
    const { id } = stack;
    const def = itemById(id);
    const buys = this.view.buys;
    if (!def || !buys?.takes(id))
      return this.refuse("The shop does not buy that.");
    const count = buys.count?.(id) ?? stack.count;
    const wanted = hallWants(this.state, id);
    const warned = this.warned === id;
    const n = sellCount(count, all, wanted, warned);
    const held = all && wanted && !warned && count > 1;
    this.warned = held ? id : undefined;
    const sale = buys.sell(id, n);
    if (sale === "sent") {
      if (held) this.say(`The village hall wants ${def.name}. Selling just 1.`);
      return;
    }
    if ("refused" in sale) return this.refuse(sale.refused);
    audio.sfx("money.sell");
    this.say(
      held
        ? `Sold just 1: the village hall wants ${def.name}. Sell again for the rest.`
        : `Sold ${n} ${def.name} for ${sale.earned}g.`,
    );
  }

  /** Say what a thing on sale is. */
  private describeRow(at: number): void {
    const row = this.rows[at];
    this.showBig(row?.big);
    if (!row) return void this.about.setText("");
    if (row.about !== undefined || !row.item) {
      // The marks on the row, in words.
      const stats = (row.stats ?? []).map(statWords).join(", ");
      const about = row.about ?? "";
      return void this.about.setText(stats ? `${about}\n${stats}` : about);
    }
    const id = row.item;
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
    if (at === undefined) return this.describeRow(this.buyMenu.cursor);
    const g = this.state;
    this.showBig();
    const stack = g.inventory.slot(at);
    if (!stack) return void this.about.setText("");
    const { id } = stack;
    const buys = this.view.buys;
    const count = buys?.count?.(id) ?? stack.count;
    const tiers = g.toolTiers as Record<string, number>;
    const tip = itemTip(id, tiers[id.replace("tool:", "")] ?? 0);
    const unit = buys?.unit(id) ?? 0;
    const price = !this.takes(id)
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

  /** One mark and number for each stat, from `x` on. */
  private drawStats(
    stats: readonly CounterStat[],
    x: number,
    mid: number,
  ): Drawn[] {
    return stats.map((stat, i) => {
      const at = x + i * STAT_W;
      const made = mark(this, at, mid - 16, stat.mark, statWords(stat));
      const value = this.add
        .text(at + 36, mid - 1, String(stat.value), TEXT.number)
        .setOrigin(0, 0.5);
      return {
        ...made,
        objects: [...made.objects, value],
        destroy: () => {
          made.destroy();
          value.destroy();
        },
      };
    });
  }

  /** The picked row's picture in the band, at its own size. */
  private showBig(key?: string): void {
    this.bigShown?.destroy();
    this.bigShown = undefined;
    if (!this.view.band || !key) return;
    this.bigShown = this.add.image(
      LIST_X + BAND.w / 2,
      BAND.y + BAND.h / 2,
      key,
    );
  }

  private refresh(): void {
    if (!this.pack) return;
    this.rows = this.view.rows();
    this.buyMenu.setRows(this.rows.map((r, at) => this.listRow(r, at)));
    this.redraw();
  }

  private listRow(row: CounterRow, at: number): Row {
    // Said in words, not by colour.
    const why = row.why ?? shortWords(this.state, row.coin, row.goods);
    const price = (row.goods ?? []).map(({ id, n }) => ({
      text: `${n}`,
      icon: iconKey(id) ?? "",
    }));
    if (row.coin !== undefined && row.coin > 0)
      price.push({ text: `${row.coin}g`, icon: picture(this, "mark-coin") });
    if (row.note) price.push({ text: row.note, icon: "" });
    if (row.tokens !== undefined)
      price.push({ text: `${row.tokens}`, icon: picture(this, "mark-token") });
    const { stats, days } = row;
    return {
      label: row.name,
      ...(stats || days
        ? {
            draw: (x: number, y: number, w: number, h: number, on: boolean) => {
              const made: ReturnType<typeof daysNumber>[] = [];
              if (days) {
                made.push(daysNumber(this, x + w - 80, y + h / 2, days.left));
              }
              const words: { destroy(): void }[] = [];
              if (stats) {
                // Right of the name, whose width only a text can tell.
                const name = this.add.text(0, 0, row.name, TEXT.body);
                const left = x + 52 + name.width + 14;
                name.destroy();
                words.push(...this.drawStats(stats, left, y + h / 2));
              }
              made[0]?.tip.focus(on);
              return [
                ...words,
                ...(made.flatMap((m) => m.objects) as { destroy(): void }[]),
              ];
            },
          }
        : {}),
      ...(row.art
        ? { art: row.art }
        : { icon: row.icon ?? iconKey(row.item ?? "") ?? "" }),
      badge: row.badge,
      detail: days
        ? ""
        : (why ?? (row.have === undefined ? "" : `have ${row.have}`)),
      price,
      faded: why !== undefined,
      buttons: row.five ? [{ text: "x5", run: () => this.buy(at, 5) }] : [],
    };
  }

  /** The purse, the backpack, its buttons and the line about the picked thing. */
  private redraw(): void {
    if (!this.pack) return;
    this.purse.set(this.state.money);
    this.note?.setText(this.view.purseNote!());
    this.pack.draw(this.column === 1 ? this.slotAt : undefined);
    for (const b of this.sellButtons.splice(0)) b.destroy();
    const stack = this.tapped
      ? this.state.inventory.slot(this.slotAt)
      : undefined;
    if (stack && this.takes(stack.id)) {
      const w = (SIDE_W - 8) / 2;
      const y = PACK_Y + 68;
      const sellIt = (all: boolean) => () => this.sellSlot(this.slotAt, all);
      this.sellButtons = [
        button(this, SIDE_X, y, w, 48, "Sell 1", sellIt(false)),
        button(this, SIDE_X + w + 8, y, w, 48, "Sell all", sellIt(true)),
      ];
    }
    this.describe();
  }

  protected close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
