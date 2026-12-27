import Phaser from "phaser";
import { describeSave, slotToContinue } from "../core/savemanager";
import { activeSlot, allSlots } from "../core/slots";
import { startGame } from "../core/toolbar";
import { setSession, takeLostNotice } from "../net/session";
import { audio } from "../audio/engine";
import { warmUp } from "./art-options";
import type { BakeAhead } from "./bake-ahead";
import { browserKv } from "./storage";
import {
  beginGame,
  playSlot,
  titleBackdrop,
  titleLife,
  titleName,
} from "./title-flow";
import { COLOR, INK, TEXT, button, inset } from "./ui-kit";

interface Choice {
  x: number;
  y: number;
  w: number;
  h: number;
  run: () => void;
}

/**
 * The first screen (note 148): the valley at dawn, and what to do. Continue goes on with
 * the farm played last and is there only when there is one; New game takes the first empty
 * slot; Load has every slot. Mouse, touch, and the arrow keys with Enter all reach every
 * button. `?new` skips this screen and starts fresh, for development.
 */
export class TitleScene extends Phaser.Scene {
  private warm?: BakeAhead;
  private choices: Choice[] = [];
  private focus = 0;
  private ring!: Phaser.GameObjects.Rectangle;

  constructor() {
    super("title");
  }

  create(): void {
    this.warm = undefined;
    this.choices = [];
    // Back at the title: leave any game being hosted or joined.
    setSession(undefined);
    if (location.search.includes("new")) {
      // Drop `?new` so a later reload continues instead of starting over.
      // `?new&farm=woodland` picks the farm type; Standard otherwise.
      const farm =
        new URLSearchParams(location.search).get("farm") ?? undefined;
      history.replaceState(null, "", location.pathname);
      return beginGame(this, startGame(farm));
    }

    const slots = allSlots(browserKv);
    const used = slots.filter((i) => i.status === "used");
    const last = slotToContinue(
      browserKv,
      activeSlot(browserKv),
      used.map((i) => i.slot),
    );
    const first = used.find((i) => i.slot === last);
    const free = slots.find((i) => i.status === "empty");
    const anySave = slots.some((i) => i.status !== "empty");

    titleLife(this, titleBackdrop(this));
    titleName(this);
    let y = 236;
    if (first) {
      const d = describeSave(first.game);
      inset(this, 300, y, 360, 32);
      this.add
        .text(480, y + 15, `${d.farm}, ${d.date}`, TEXT.body)
        .setOrigin(0.5);
      y += 36;
      this.choice(340, y, 280, 52, "Continue", () =>
        playSlot(this, first.slot, first.game),
      );
      y += 60;
    }
    this.choice(340, y, 280, 48, "New game", () => {
      // Every slot taken: the Load page shows them, with the way to clear one.
      if (!free) return void this.scene.start("slots");
      this.scene.start("creator", { slot: free.slot });
    });
    y += 56;
    if (anySave) {
      this.choice(340, y, 280, 48, "Load", () => this.scene.start("slots"));
      y += 56;
    }
    this.choice(340, y, 136, 48, "Play together", () =>
      this.scene.start("lobby"),
    );
    this.choice(484, y, 136, 48, "Options", () => this.scene.start("options"));

    const lost = takeLostNotice();
    if (lost) {
      inset(this, 180, 196, 600, 34);
      this.add
        .text(480, 212, lost, { ...TEXT.body, color: INK.danger })
        .setOrigin(0.5);
    }

    this.ring = this.add
      .rectangle(0, 0, 10, 10)
      .setOrigin(0)
      .setStrokeStyle(4, COLOR.gold);
    this.look(0);
    const kb = this.input.keyboard;
    kb?.on("keydown-UP", () => this.move(0, -1));
    kb?.on("keydown-DOWN", () => this.move(0, 1));
    kb?.on("keydown-LEFT", () => this.move(-1, 0));
    kb?.on("keydown-RIGHT", () => this.move(1, 0));
    kb?.on("keydown-W", () => this.move(0, -1));
    kb?.on("keydown-S", () => this.move(0, 1));
    const press = () => {
      audio.sfx("ui.click");
      this.choices[this.focus]?.run();
    };
    kb?.on("keydown-ENTER", press);
    kb?.on("keydown-SPACE", press);

    // The maps the game goes on at are painted while the player reads (note 147 W3).
    this.warm = warmUp(this, first ? first.game : startGame());
  }

  update(): void {
    this.warm?.step("resting");
  }

  private choice(
    x: number,
    y: number,
    w: number,
    h: number,
    words: string,
    run: () => void,
  ): void {
    const index = this.choices.length;
    this.choices.push({ x, y, w, h, run });
    button(this, x, y, w, h, words, run).hit.on("pointerover", () =>
      this.look(index),
    );
  }

  /** Put the gold ring round a button. */
  private look(index: number): void {
    const c = this.choices[index];
    if (!c || !this.ring) return;
    this.focus = index;
    this.ring.setPosition(c.x - 2, c.y - 2).setSize(c.w + 4, c.h + 4);
  }

  /** Up and Down go to the nearest row that way; Left and Right along a row. */
  private move(dx: number, dy: number): void {
    const from = this.choices[this.focus];
    if (!from) return;
    const ahead = this.choices
      .filter((c) =>
        dx
          ? c.y === from.y && (c.x - from.x) * dx > 0
          : (c.y - from.y) * dy > 0,
      )
      .sort((a, b) => Math.abs(a.y - from.y) - Math.abs(b.y - from.y));
    const next = ahead[0];
    if (!next) return;
    audio.sfx("ui.move");
    this.look(this.choices.indexOf(next));
  }
}
