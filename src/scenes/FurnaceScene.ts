import { withArticle } from "../core/itemwords";
import Phaser from "phaser";
import { clockText } from "../core/clock";
import { minutesLeft, ready } from "../core/furnace";
import { itemById } from "../core/items";
import { BARS, coalFor, orePerBatch, QUARTZ } from "../core/ore";
import { reasonText } from "../core/tools";
import type { GameState } from "../core/save";
import { closeWhenDone, dispatch, followGuest } from "./guestlive";
import { frame, Menu, type Row, hintLine } from "./panel";
import { STATE_KEY } from "./state";
import { TEXT, INK } from "./ui-kit";

/** Words for a span of game minutes, such as "2 h 30 min". */
function span(minutes: number): string {
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  return h > 0 ? `${h} h${m > 0 ? ` ${m} min` : ""}` : `${m} min`;
}

/**
 * The furnace the smith gave (note 22): put in 5 ore and 1 coal, wait in game
 * time, take the bar. One batch at a time. The farm is paused behind it.
 */
export class FurnaceScene extends Phaser.Scene {
  private state!: GameState;
  private menu!: Menu;
  private message!: Phaser.GameObjects.Text;
  private status!: Phaser.GameObjects.Text;

  constructor() {
    super("furnace");
  }

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
  }

  create(): void {
    const { message } = frame(this, "Furnace", () => this.close());
    this.message = message;
    this.status = this.add.text(48, 430, "", {
      ...TEXT.body,
      color: INK.ink,
    });
    hintLine(this, "Arrows: move   Enter: choose   Esc: close");
    this.menu = new Menu(this, { x: 24, y: 64, w: 600, title: "Smelt" });
    const kb = this.input.keyboard;
    kb?.on("keydown-UP", () => this.menu.move(-1));
    kb?.on("keydown-DOWN", () => this.menu.move(1));
    kb?.on("keydown-ENTER", () => this.menu.press(0));
    this.menu.setFocus(true);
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
    const left = minutesLeft(g);
    const job = g.furnace.job;
    this.status.setText(
      job === undefined
        ? "The furnace is empty."
        : ready(g)
          ? `Ready: ${withArticle(itemById(job.bar)?.name.toLowerCase() ?? "bar")}.`
          : `Smelting ${withArticle(itemById(job.bar)?.name.toLowerCase() ?? "bar")}: ${span(left ?? 0)} left (it is ${clockText(g.day.clock.minutes)}).`,
    );
    const rows: Row[] = [];
    if (job)
      rows.push({
        label: ready(g) ? "Take the bar" : "Still smelting",
        dim: !ready(g),
        buttons: [
          {
            text: "Take",
            run: () => {
              const bar = g.furnace.job?.bar;
              const why = dispatch(g, { kind: "furnace-take" });
              // A guest's request is on its way: the screen redraws when the host answers.
              if (why === "sent") return;
              this.say(
                why
                  ? reasonText(why)
                  : `You take ${withArticle(itemById(bar ?? "")?.name.toLowerCase() ?? "bar")}.`,
              );
            },
          },
        ],
      });
    for (const bar of BARS)
      rows.push({
        label: bar.name,
        detail: `${orePerBatch(bar)} ${bar.ore === QUARTZ ? "quartz" : "ore"}, ${coalFor(bar)} coal, ${span(bar.minutes)}   have ${g.inventory.count(bar.ore)}`,
        dim: job !== undefined,
        buttons: [
          {
            text: "Smelt",
            run: () => {
              const why = dispatch(g, { kind: "smelt", bar: bar.id });
              if (why === "sent") return;
              this.say(
                why
                  ? reasonText(why)
                  : `The furnace is lit. ${bar.name} in ${span(bar.minutes)}.`,
              );
            },
          },
        ],
      });
    this.menu.setRows(rows);
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
