import { withArticle } from "../core/itemwords";
import Phaser from "phaser";
import { clockText } from "../core/clock";
import {
  barsReady,
  FURNACE_HOLDS,
  minutesLeft,
  nextBarIn,
} from "../core/furnace";
import { leastStack, recoveryFee } from "../core/combat";
import { itemById } from "../core/items";
import { BARS, COAL, coalFor, orePerBatch } from "../core/ore";
import { smeltMinutes } from "../core/professions";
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

/** "a copper bar", or "3 copper bars". */
function barWords(id: string, n: number): string {
  const name = itemById(id)?.name.toLowerCase() ?? "bar";
  return n === 1
    ? withArticle(name)
    : `${n} ${name}${name.endsWith("s") ? "" : "s"}`;
}

/** "copper ore", "quartz crystal": the ore by its own name. */
const oreName = (id: string): string =>
  (itemById(id)?.name ?? id).toLowerCase();

/** Bars in the furnace, done or not. */
const barsWaiting = (g: GameState): number => g.furnace.job?.count ?? 0;

/**
 * The furnace the smith gave (note 22): put in 5 ore and 1 coal, wait in game
 * time, take the bar. Up to five batches of one bar go in together. The farm is paused behind it.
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
    const job = g.furnace.job;
    const done = barsReady(g);
    const next = nextBarIn(g);
    this.status.setText(
      job === undefined
        ? `The furnace is empty. It holds ${FURNACE_HOLDS} of one bar.`
        : [
            done > 0 ? `Ready: ${barWords(job.bar, done)}.` : "",
            // Said before Take is pressed: a player closed the screen on the refusal and never knew (note 148).
            done > 0 && g.inventory.room(job.bar) < done
              ? this.spare()
                ? "Your backpack is full: the last row makes room."
                : reasonText("backpack full")
              : "",
            next === undefined
              ? ""
              : `Smelting ${barWords(job.bar, job.count - done)}: ${
                  job.count - done > 1
                    ? `the next in ${span(next)}, all in ${span(minutesLeft(g) ?? 0)}`
                    : `${span(next)} left`
                } (it is ${clockText(g.day.clock.minutes)}).`,
          ]
            .filter(Boolean)
            .join(" "),
    );
    // This row always stands here: when it came and went, the rows moved under the finger (note 148, player 24).
    const rows: Row[] = [
      {
        label:
          done > 0
            ? `Take ${barWords(job!.bar, done)}`
            : job
              ? "Still smelting"
              : "Nothing in the furnace",
        dim: done === 0,
        buttons: [
          {
            text: "Take",
            run: () => {
              const bar = g.furnace.job?.bar;
              const n = barsReady(g);
              const why = dispatch(g, { kind: "furnace-take" });
              // A guest's request is on its way: the screen redraws when the host answers.
              if (why === "sent") return;
              this.say(
                // The line below says what to do about a full backpack already.
                why === "backpack full"
                  ? "They do not fit yet."
                  : why
                    ? reasonText(why)
                    : `You take ${barWords(bar ?? "", n)}.`,
              );
            },
          },
        ],
      },
    ];
    for (const bar of BARS)
      rows.push({
        label: bar.name,
        // Greyed with no word why, while bars of another kind lay in it (note 148, player m9).
        detail:
          job !== undefined && job.bar !== bar.id
            ? "Take the other bars out first: it holds one kind."
            : `${orePerBatch(bar)} ${oreName(bar.ore)}, ${coalFor(bar)} coal, ${span(smeltMinutes(g.skills, bar.minutes))}   (you have ${g.inventory.count(bar.ore)})`,
        dim:
          g.inventory.count(bar.ore) < orePerBatch(bar) ||
          g.inventory.count(COAL) < coalFor(bar) ||
          (job !== undefined &&
            (job.bar !== bar.id || job.count >= FURNACE_HOLDS)),
        buttons: [
          {
            text: "Smelt",
            run: () => {
              const why = dispatch(g, { kind: "smelt", bar: bar.id });
              if (why === "sent") return;
              // Said now, not when the bar is done and nothing can be carried (note 148, player m9).
              const full =
                g.inventory.room(bar.id) < barsWaiting(g)
                  ? " Your backpack has no room for it yet."
                  : "";
              const said = why
                ? reasonText(why)
                : (g.furnace.job?.count ?? 1) > 1
                  ? `One more goes in: ${g.furnace.job!.count} of ${FURNACE_HOLDS}.`
                  : `The furnace is lit. ${bar.name} in ${span(smeltMinutes(g.skills, bar.minutes))}.`;
              this.say(why ? said : said + full);
            },
          },
        ],
      });
    // A player threw a thing away for want of a slot (note 148, player m15). Last, so no row moves under the finger.
    const least = this.spare();
    if (done > 0 && g.inventory.room(job!.bar) < done && least) {
      const what = `${least.count} ${itemById(least.id)?.name ?? least.id}`;
      rows.push({
        label: `Make room: ${what}`,
        detail: `Into the shipping bin, for ${recoveryFee(least)}g or more tonight.`,
        dim: false,
        buttons: [
          {
            text: "Ship",
            run: () => {
              const why = dispatch(g, {
                kind: "ship",
                id: least.id,
                n: least.count,
              });
              if (why === "sent") return;
              // Back to the bar that waits: the row under the cursor is gone.
              if (!why) this.menu.cursor = 0;
              this.say(
                why
                  ? reasonText(why)
                  : `${what} went into the shipping bin. Now there is room.`,
              );
            },
          },
        ],
      });
    }
    this.menu.setRows(rows);
  }

  /** What can go into the shipping bin to make room: the stack worth least that sells at all. */
  private spare() {
    const least = leastStack(this.state);
    return least && recoveryFee(least) > 0 ? least : undefined;
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
