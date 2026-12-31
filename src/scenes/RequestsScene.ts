import Phaser from "phaser";
import {
  daysLeft,
  ready,
  REQUEST_DAYS,
  wantText,
  type Quest,
} from "../core/quests";
import type { Intent } from "../core/protocol";
import type { GameState } from "../core/save";
import { afterLastSeat } from "../core/yeartwo";
import { frame, Menu, type Row, hintLine } from "./panel";
import { dayPips, mark, progressBar, tipOn } from "./marks";
import { coinNumber } from "./row-bits";
import { itemCell } from "./ui-items";
import { STATE_KEY } from "./state";
import { closeWhenDone, dispatch, followGuest } from "./guestlive";

const ROW_H = 64;

/** What the player does for a request; the pictures say the rest. */
const verb = (q: Quest): string =>
  q.type === "gathering" ? "Gather" : "Hand in";

/**
 * The request board at the general store (note 50), and the list of open
 * requests. At the board: the day's offers with Accept, then each open request
 * with Hand in (or Done, for a gathering) and Cancel. From the hat box only
 * the open list shows, with the counter, days left and Cancel. Every action is
 * a button; nothing needs a drag. The farm is paused behind it.
 */
export class RequestsScene extends Phaser.Scene {
  private state!: GameState;
  private listOnly = false;
  private menu!: Menu;
  private message!: Phaser.GameObjects.Text;

  constructor() {
    super("requests");
  }

  init(data?: { list?: boolean }): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.listOnly = data?.list === true;
  }

  create(): void {
    this.message = frame(
      this,
      this.listOnly ? "Open Requests" : "Request Board",
      () => this.close(),
    ).message;
    hintLine(
      this,
      this.listOnly
        ? "Arrows: move   Enter: cancel   Esc: close"
        : "Arrows: move   Enter: accept or hand in   Esc: close",
    );
    this.menu = new Menu(this, {
      x: 44,
      y: 82,
      w: 872,
      title: this.listOnly ? "Your requests" : "Posted today",
      rowH: ROW_H,
      buttonsOnly: true,
    });
    const kb = this.input.keyboard;
    kb?.on("keydown-UP", () => this.menu.move(-1));
    kb?.on("keydown-DOWN", () => this.menu.move(1));
    kb?.on("keydown-ENTER", () => this.menu.press(0));
    this.menu.setFocus(true);
    // A guest's actions go to the host; the board redraws when its answer arrives (note 108 group 4).
    // The open-requests list from the hat box has no board to open, so it stays host only.
    if (!this.listOnly) {
      followGuest(
        this,
        () => this.refresh(),
        (text) => this.message.setText(text),
      );
      closeWhenDone(this);
    }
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
    const rows: Row[] = [];
    if (!this.listOnly)
      for (const q of g.quests.posted(day, afterLastSeat(g)))
        rows.push({
          label: verb(q),
          draw: (x, y, _w, h, on) => this.drawQuest(q, x, y + h / 2, false, on),
          buttons: [
            {
              text: "Accept",
              run: () =>
                this.act(
                  { kind: "request-accept", id: q.id },
                  "You took the request.",
                ),
            },
          ],
        });
    for (const q of g.quests.open()) rows.push(this.openRow(q));
    if (rows.length === 0)
      rows.push({
        label: this.listOnly
          ? "You have no open requests."
          : "Nothing is posted today. Look again tomorrow.",
        dim: true,
        buttons: [],
      });
    this.menu.setRows(rows);
  }

  private openRow(q: Quest): Row {
    const row: Row = {
      label: verb(q),
      draw: (x, y, _w, h, on) => this.drawQuest(q, x, y + h / 2, true, on),
      buttons: [],
    };
    if (!this.listOnly)
      row.buttons.push({
        text: q.type === "gathering" ? "Done" : "Hand in",
        run: () =>
          this.act(
            { kind: "request-turnin", id: q.id },
            `The request is done. ${q.reward.gold}g paid.`,
          ),
      });
    row.buttons.push({
      text: "Cancel",
      run: () =>
        this.act(
          { kind: "request-cancel", id: q.id },
          "You gave the request up. It costs nothing.",
        ),
    });
    return row;
  }

  /** A request as pictures: the thing and how many, the pay, the days, and how far it has come. */
  private drawQuest(
    q: Quest,
    x: number,
    mid: number,
    taken: boolean,
    on: boolean,
  ): { destroy(): void }[] {
    const g = this.state;
    const left = daysLeft(q, g.day.clock.day);
    const days = `${left} day${left === 1 ? "" : "s"} left`;
    const words = wantText(q);
    const cell = itemCell(
      this,
      x + 120,
      mid - 24,
      { item: q.want.item, count: q.want.count },
      3,
    );
    cell.hit.removeInteractive();
    const tip = tipOn(cell.hit, words);
    const out: { destroy(): void }[] = [
      cell,
      ...coinNumber(this, x + 200, mid, q.reward.gold),
      ...dayPips(this, x + 300, mid - 16, left, Math.max(REQUEST_DAYS, left), {
        words: days,
      }).objects,
    ];
    if (taken) {
      const have =
        q.type === "gathering" ? q.progress : g.inventory.count(q.want.item);
      const bar = progressBar(
        this,
        x + 400,
        mid - 12,
        170,
        Math.min(have, q.want.count),
        q.want.count,
        { label: true, h: 24 },
      );
      out.push(...bar.objects);
      if (ready(g, q))
        out.push(...mark(this, x + 660, mid - 16, "tick", "Ready").objects);
    }
    if (on) tip.focus(true);
    return out;
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
