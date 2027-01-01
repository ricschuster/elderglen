import Phaser from "phaser";
import { clockText } from "../core/clock";
import { restartDay } from "../core/records";
import type { GameState } from "../core/save";
import { farmTitle } from "../core/savemanager";
import {
  activeSlot,
  allSlots,
  slotNote,
  slotStores,
  type SlotInfo,
} from "../core/slots";
import { makeNativePipe } from "../net/nativepipe";
import { setSession, startHostSession } from "../net/session";
import { fullPanel } from "./panel";
import { dayAndMoney, saveFigure } from "./save-card";
import { browserKv } from "./storage";
import { playSlot, titleBackdrop } from "./title-flow";
import { TEXT, INK, button, inset, type UiButton } from "./ui-kit";

/** Slot cards on one page. */
const PAGE_SIZE = 5;

/**
 * The Load page of the title (notes 52 and 148): save slots, five to a page. A used slot
 * shows its farm and has Continue, and Restart this day while a day is in progress; an
 * empty one starts a new game. Copies, files and backups are on the Saves screen.
 */
export class SlotsScene extends Phaser.Scene {
  private note!: Phaser.GameObjects.Text;
  private page: number | undefined;

  constructor() {
    super("slots");
  }

  init(data?: { page?: number }): void {
    this.page = data?.page;
  }

  create(): void {
    const slots = allSlots(browserKv);
    titleBackdrop(this);
    fullPanel(this);
    this.add.text(48, 44, "Load a farm", TEXT.title);
    this.button(812, 62, "Manage saves", () => this.toSaves(), 200);
    this.note = this.add
      .text(480, 438, "", { ...TEXT.body, color: INK.danger })
      .setOrigin(0.5);
    const pages = Math.ceil(slots.length / PAGE_SIZE);
    const last = Math.floor((activeSlot(browserKv) - 1) / PAGE_SIZE);
    const page = Math.min(pages - 1, Math.max(0, this.page ?? last));
    slots
      .slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE)
      .forEach((info, i) => this.card(info, 120 + i * 66));
    const go = (p: number) => {
      if (p >= 0 && p < pages) this.scene.restart({ page: p });
    };
    if (pages > 1) {
      if (page > 0) this.button(330, 478, "Previous", () => go(page - 1), 110);
      if (page < pages - 1)
        this.button(630, 478, "Next", () => go(page + 1), 110);
      this.add
        .text(480, 478, `Page ${page + 1} of ${pages}`, TEXT.small)
        .setOrigin(0.5);
    }
    this.button(860, 478, "Back", () => this.back(), 104);
    const kb = this.input.keyboard;
    kb?.on("keydown-ESC", () => this.back());
    kb?.on("keydown-S", () => this.toSaves());
    kb?.on("keydown-LEFT", () => go(page - 1));
    kb?.on("keydown-RIGHT", () => go(page + 1));
  }

  private back(): void {
    this.scene.start("title");
  }

  private toSaves(): void {
    this.scene.start("saves", { from: "slots" });
  }

  /** One slot: what it holds, with Continue and Restart, or New game when empty. */
  private card(info: SlotInfo, y: number): void {
    inset(this, 44, y - 32, 872, 64);
    let label = `Slot ${info.slot}: empty`;
    let second = "";
    if (info.status === "broken")
      label = `Slot ${info.slot}: could not be read`;
    if (info.status === "newer") {
      label = `Slot ${info.slot}: saved by a newer version of the game`;
      second = "Update the game to open it. It has not been changed.";
    }
    if (info.status === "used") {
      // What Continue plays: the day in progress, if there is one.
      const g = info.game;
      label = `Slot ${info.slot}: ${farmTitle(g)}`;
      second = info.resume
        ? `Day in progress, ${clockText(info.resume.day.clock.minutes)}`
        : "";
      const note = slotNote(info.note);
      if (note) second = note;
      // The farmer, the season and the coin: what the card said in words.
      saveFigure(this, g, 80, y + 30, `load-${info.slot}`, 2);
      const x = 112;
      this.add.text(x, y - 13, label, TEXT.body).setOrigin(0, 0.5);
      const end = dayAndMoney(this, x, y + 12, g.day.clock.day, g.money);
      // The day in progress, or what went wrong, past the numbers.
      if (second)
        this.add
          .text(end + 20, y + 12, second, {
            ...TEXT.small,
            color: INK.gold,
            wordWrap: { width: 500 - end - 20 },
          })
          .setOrigin(0, 0.5);
    } else {
      this.add
        .text(60, second ? y - 11 : y, label, TEXT.body)
        .setOrigin(0, 0.5);
      if (second)
        this.add
          .text(60, y + 9, second, { ...TEXT.small, color: INK.gold })
          .setOrigin(0, 0.5);
    }
    if (info.status === "used")
      this.button(
        670,
        y,
        "Continue",
        () => playSlot(this, info.slot, info.game),
        110,
      );
    if (info.status === "used" && makeNativePipe)
      this.button(
        560,
        y,
        "Host",
        () => void this.host(info.slot, info.game),
        90,
      );
    if (info.status === "used" && info.resume && info.night)
      this.restartButton(info.slot, 830, y);
    if (info.status === "empty")
      this.button(
        830,
        y,
        "New game",
        () => {
          this.scene.start("creator", { slot: info.slot });
        },
        130,
      );
  }

  /** Restart this day drops the day in progress for the morning. It asks twice. */
  private restartButton(slot: number, x: number, y: number): void {
    let asked = false;
    const b = this.button(
      x,
      y,
      "Restart this day",
      () => {
        if (!asked) {
          asked = true;
          b.setLabel("Sure?");
          this.note.setText(
            `Restart this day in slot ${slot}? Today's progress is lost. Press Sure? to confirm.`,
          );
          return;
        }
        const night = restartDay(slotStores(browserKv, slot));
        if (night) playSlot(this, slot, night);
        else this.scene.restart({ page: this.page });
      },
      150,
    );
  }

  /** Start the farm and the host together: the room judges the very state this player walks in. */
  private async host(slot: number, state: GameState): Promise<void> {
    if (!makeNativePipe) return;
    this.note.setText("Starting the host...");
    try {
      const session = await startHostSession(state, {
        makePipe: makeNativePipe,
        announceName: `Slot ${slot} farm`,
      });
      setSession(session);
      playSlot(this, slot, state);
    } catch {
      this.note.setText("Could not start hosting. Is another host running?");
    }
  }

  /** A kit button centred on (x, y), 40 tall (the touch minimum). */
  private button(
    x: number,
    y: number,
    text: string,
    run: () => void,
    width = 260,
    danger = false,
  ): UiButton {
    return button(this, x - width / 2, y - 20, width, 40, text, run, {
      danger,
    });
  }
}
