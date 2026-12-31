import Phaser from "phaser";
import {
  askText,
  ORDERS_INTRO,
  handInTally,
  orderChest,
  orderById,
  progressOf,
  type ActiveOrder,
  type HandInGoods,
  type OrderDef,
} from "../core/orders";
import type { GameState } from "../core/save";
import { afterLastSeat } from "../core/yeartwo";
import type { Intent } from "../core/protocol";
import { footWords, frame, Menu, type Row, hintLine } from "./panel";
import { itemById } from "../core/items";
import { STATE_KEY } from "./state";
import { closeWhenDone, dispatch, followGuest } from "./guestlive";
import { button, TEXT } from "./ui-kit";
import { RECIPES } from "../core/crafting";
import { GALLERY_LIST } from "../core/gallery";
import { GEM_ITEMS } from "../core/gems";
import { creatureTexture } from "./art-creatures";
import { fitIcon } from "./icon-fit";
import { markImage } from "./keyhelp";
import { dayPips, mark, progressBar, tipOn } from "./marks";
import { coinNumber } from "./row-bits";
import { itemCell } from "./ui-items";

const ROW_H = 100;

/** One thing that stands for each group an order can ask for. */
const GROUP_PICTURE: Record<NonNullable<HandInGoods["group"]>, string> = {
  "keg-drinks": "wine",
  gems: GEM_ITEMS[0]!.id,
  minerals: GALLERY_LIST.find((e) => e.group === "mineral")!.id,
};

/**
 * The Special Orders board (note 65). The first time, a short scene opens it on
 * Fall 2 of year one. After that it lists the posted orders to take, the ones
 * taken (with a way to drop them) and any rewards waiting. The farm is paused
 * behind it.
 */
export class OrdersScene extends Phaser.Scene {
  private state!: GameState;
  private intro = false;
  private menu?: Menu;
  private message!: Phaser.GameObjects.Text;

  constructor() {
    super("orders");
  }

  init(data?: { intro?: boolean }): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.intro = data?.intro === true;
  }

  create(): void {
    const { message } = frame(this, "Orders Board", () => this.close());
    this.message = message;
    const kb = this.input.keyboard;
    if (this.intro) {
      this.add
        .text(480, 100, ORDERS_INTRO.join("\n\n"), {
          ...TEXT.body,
          align: "center",
          wordWrap: { width: 760 },
        })
        .setOrigin(0.5, 0);
      this.add
        .text(
          480,
          476,
          footWords("Enter: read the board   Esc: close"),
          TEXT.small,
        )
        .setOrigin(0.5);
      const next = () => this.scene.restart({ intro: false });
      button(this, 360, 408, 240, 52, "Read the board", next);
      kb?.once("keydown-ENTER", next);
      return;
    }
    hintLine(this, "Arrows: move   Enter: take, drop or collect   Esc: close");
    this.menu = new Menu(this, {
      x: 44,
      y: 82,
      w: 872,
      title: "Posted this week",
      rowH: ROW_H,
    });
    kb?.on("keydown-UP", () => this.menu?.move(-1));
    kb?.on("keydown-DOWN", () => this.menu?.move(1));
    kb?.on("keydown-ENTER", () => this.menu?.press(0));
    this.menu.setFocus(true);
    // A guest's actions go to the host; the board redraws when its answer arrives (note 108 group 4).
    followGuest(
      this,
      () => this.refresh(),
      (text) => this.message.setText(text),
    );
    closeWhenDone(this);
    this.refresh();
  }

  /** Send an action through the dispatcher. `done` is the line when it worked; a guest's answer comes later. */
  private act(intent: Intent, done: string): void {
    const why = dispatch(this.state, intent);
    if (why === "sent") return;
    this.say(why ?? done);
  }

  private say(text: string): void {
    this.message.setText(text);
    this.refresh();
  }

  private refresh(): void {
    const g = this.state;
    const day = g.day.clock.day;
    const o = g.orders;
    const rows: Row[] = [];
    for (const def of o.board(day, afterLastSeat(g)))
      rows.push({
        label: def.title,
        draw: (x, y, _w, h, on) =>
          this.drawCard(def, x, y + h / 2, undefined, on),
        buttons: [
          {
            text: "Take",
            run: () =>
              this.act(
                { kind: "order-take", id: def.id },
                `You took ${def.title}.`,
              ),
          },
        ],
      });
    if (rows.length === 0)
      rows.push({
        label: "Nothing new is posted.",
        dim: true,
        buttons: [],
      });
    for (const a of o.active) {
      const def = orderById(a.id);
      if (!def) continue;
      rows.push({
        label: def.title,
        draw: (x, y, _w, h, on) => this.drawCard(def, x, y + h / 2, a, on),
        buttons: [
          {
            text: "Drop",
            run: () =>
              this.act(
                { kind: "order-drop", id: a.id },
                `You dropped ${def.title}. It costs nothing.`,
              ),
          },
        ],
      });
    }
    for (const r of o.owed.filter(
      (w) => w.to === undefined || w.to === g.players.localId,
    ))
      rows.push({
        label: "Reward waiting",
        draw: (x, y, _w, h) => {
          const cell = itemCell(
            this,
            x + 200,
            y + h / 2 - 32,
            { item: r.id, count: r.count },
            4,
          );
          cell.hit.removeInteractive();
          tipOn(cell.hit, `${r.count} ${itemById(r.id)?.name ?? r.id}`);
          return [cell];
        },
        buttons: [
          {
            text: "Collect",
            run: () =>
              this.act({ kind: "order-collect" }, "You collected your reward."),
          },
        ],
      });
    this.menu?.setRows(rows);
  }

  /** An order's card: what it asks with a count bar, what it pays, and the days. */
  private drawCard(
    def: OrderDef,
    x: number,
    mid: number,
    taken: ActiveOrder | undefined,
    on: boolean,
  ): { destroy(): void }[] {
    const g = this.state;
    const count = def.ask.count;
    const have = !taken
      ? 0
      : def.ask.kind === "hand-in"
        ? handInTally(def, orderChest(g, def)).progress
        : progressOf(def, taken);
    const left = taken
      ? Math.max(taken.due - g.day.clock.day + 1, 0)
      : def.windowDays;
    const days = taken
      ? `${left} day${left === 1 ? "" : "s"} left`
      : `${left} days to do it`;
    const words = `${askText(def)}. ${days}.`;

    const thing = this.askPicture(def, x + 210, mid - 32);
    const tip = tipOn(thing.hit, words);
    const bar = progressBar(this, x + 290, mid - 12, 120, have, count, {
      label: taken ? true : `x${count}`,
      h: 24,
    });
    tipOn(bar.objects[0]!, words);
    const out: { destroy(): void }[] = [
      ...thing.objects,
      ...bar.objects,
      ...coinNumber(this, x + 510, mid, def.gold),
    ];

    const first = g.orders.timesDone(def.id) === 0;
    const gift =
      def.firstReward.item?.id ??
      RECIPES.find((r) =>
        r.sources.some((s) => s.kind === "order" && s.order === def.id),
      )?.result.item;
    if (first && gift) {
      const cell = itemCell(this, x + 600, mid - 24, { item: gift }, 3);
      cell.hit.removeInteractive();
      tipOn(cell.hit, `First time also: ${def.firstReward.text}`);
      out.push(cell);
    }

    // Pips up to a week; past that they are too many to count, so one pip and the number.
    if (def.windowDays <= 7)
      out.push(
        ...dayPips(this, x + 668, mid - 8, left, def.windowDays, {
          size: 16,
          words: days,
        }).objects,
      );
    else
      out.push(
        ...mark(this, x + 680, mid - 16, "day-full", days).objects,
        this.add
          .text(x + 718, mid - 1, String(left), TEXT.body)
          .setOrigin(0, 0.5),
      );
    if (on) tip.focus(true);
    return out;
  }

  /** The thing an order asks for: a picture that stands for it, with a mark for the deed. */
  private askPicture(
    def: OrderDef,
    x: number,
    y: number,
  ): {
    hit: Phaser.GameObjects.GameObject;
    objects: { destroy(): void }[];
  } {
    const a = def.ask;
    const item =
      a.kind === "ship-one-crop"
        ? "parsnip"
        : a.kind === "ship-quality-vegetables"
          ? `parsnip@${a.quality}`
          : a.kind === "hand-in"
            ? (a.goods.items?.[0] ?? GROUP_PICTURE[a.goods.group!])
            : undefined;
    const cell = itemCell(
      this,
      x,
      y,
      {
        item,
        art:
          a.kind === "slay-one"
            ? (cx, cy) => {
                const key = creatureTexture(this, "pebbleback", "down-0");
                return fitIcon(this.add.image(cx, cy, key), key, 48);
              }
            : a.kind === "catch-one-fish" || a.kind === "catch-water"
              ? (cx, cy) =>
                  markImage(
                    this,
                    cx,
                    cy,
                    "fish",
                    48,
                  ) as Phaser.GameObjects.Image
              : undefined,
      },
      4,
    );
    cell.hit.removeInteractive();
    return { hit: cell.hit, objects: [cell] };
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
