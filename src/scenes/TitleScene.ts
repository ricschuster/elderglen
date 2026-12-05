import { respawnAreaForage } from "../core/areas";
import Phaser from "phaser";
import { dateOf } from "../core/calendar";
import { farmMapOf, farmTypeById } from "../core/farmtypes";
import { resumeAt } from "../core/house";
import type { GameState } from "../core/save";
import { restartDay } from "../core/records";
import {
  activeSlot,
  allSlots,
  deleteSlot,
  slotNote,
  slotStores,
  resumeLine,
  type SlotInfo,
} from "../core/slots";
import { startGame } from "../core/toolbar";
import { makeNativePipe } from "../net/nativepipe";
import { setSession, startHostSession, takeLostNotice } from "../net/session";
import { PROFILE_NAMES } from "./OptionsScene";
import { browserKv, loadDeviceSettings, useSlot } from "./storage";
import { STATE_KEY } from "./state";
import { TEXT, fontPx, textAt } from "./ui-kit";

/** The page of slot cards last shown, kept across scene restarts. */
let titlePage: number | undefined;
/** Slot cards on one page. */
const PAGE_SIZE = 5;

/**
 * The first screen: save slots, five to a page (note 52). A used slot shows its farm and
 * has Continue and Delete, and Restart this day while a day is in progress; an
 * empty one starts a new game. `?new` skips this screen and starts
 * fresh, for development.
 */
export class TitleScene extends Phaser.Scene {
  private note!: Phaser.GameObjects.Text;

  constructor() {
    super("title");
  }

  create(): void {
    // Back at the title: leave any game being hosted or joined.
    setSession(undefined);
    if (location.search.includes("new")) {
      // Drop `?new` so a later reload continues instead of starting over.
      // `?new&farm=woodland` picks the farm type; Standard otherwise.
      const farm =
        new URLSearchParams(location.search).get("farm") ?? undefined;
      history.replaceState(null, "", location.pathname);
      return this.begin(startGame(farm));
    }

    const slots = allSlots(browserKv);
    const last = activeSlot(browserKv);
    this.add
      .text(480, 46, "Elderglen", { ...fontPx(4), color: "#ffe9a0" })
      .setOrigin(0.5);
    this.add
      .text(480, 88, "A quiet farm in a valley.", {
        ...TEXT.body,
        color: "#ffffff",
      })
      .setOrigin(0.5);
    this.note = this.add
      .text(480, 456, takeLostNotice() ?? "", {
        ...TEXT.body,
        color: "#ffe9a0",
      })
      .setOrigin(0.5);

    this.button(
      840,
      46,
      "Play together",
      0x4a5a7a,
      () => this.scene.start("lobby"),
      200,
      44,
      18,
    );
    const pages = Math.ceil(slots.length / PAGE_SIZE);
    const lastPage = Math.floor((last - 1) / PAGE_SIZE);
    const page = Math.min(pages - 1, Math.max(0, titlePage ?? lastPage));
    slots
      .slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE)
      .forEach((info, i) => this.card(info, 142 + i * 64));
    if (pages > 1) {
      const go = (p: number) => {
        titlePage = p;
        this.scene.restart();
      };
      if (page > 0)
        this.button(
          250,
          496,
          "Previous",
          0x4a5a7a,
          () => go(page - 1),
          110,
          40,
          16,
        );
      if (page < pages - 1)
        this.button(
          710,
          496,
          "Next",
          0x4a5a7a,
          () => go(page + 1),
          110,
          40,
          16,
        );
      this.add
        .text(480, 470, `Page ${page + 1} of ${pages}`, {
          ...TEXT.small,
          color: "#ffffffaa",
        })
        .setOrigin(0.5);
    }

    this.button(
      480,
      496,
      `Options (${PROFILE_NAMES[loadDeviceSettings().profile]})`,
      0x4a5a7a,
      () => this.scene.start("options"),
      260,
      40,
    );
    const resume = slots.find((i) => i.slot === last && i.status === "used");
    const first = resume ?? slots.find((i) => i.status === "used");
    const kb = this.input.keyboard;
    kb?.on("keydown-ENTER", () => {
      if (first?.status === "used") this.play(first.slot, first.game);
    });
    kb?.on("keydown-O", () => this.scene.start("options"));
    this.add
      .text(480, 526, first ? "Enter: continue   O: options" : "O: options", {
        ...TEXT.small,
        color: "#ffffffaa",
      })
      .setOrigin(0.5);
  }

  /** One slot: what it holds, with Continue, Restart and Delete, or New game when empty. */
  private card(info: SlotInfo, y: number): void {
    this.add
      .rectangle(480, y, 920, 58, 0x1f2a22, 0.9)
      .setStrokeStyle(2, 0xffffff, 0.35);
    let label = `Slot ${info.slot}: empty`;
    let second = "";
    if (info.status === "broken")
      label = `Slot ${info.slot}: could not be read`;
    if (info.status === "newer") {
      label = `Slot ${info.slot}: saved by a newer version of the game`;
      second = "Update the game to open it. It has not been changed.";
    }
    if (info.status === "used") {
      const g = info.night ?? info.game;
      const { season, dayOfSeason, year } = dateOf(g.day.clock.day);
      label = `Slot ${info.slot}: ${farmTypeById(g.farmType).name} farm, ${season} ${dayOfSeason}, year ${year}, ${g.money}g`;
      second = (info.resume ? resumeLine(info.resume) : "") || "";
      const note = slotNote(info.note);
      if (note) second = note;
    }
    this.add
      .text(40, second ? y - 10 : y, label, {
        ...TEXT.body,
        color: "#d8e8c8",
      })
      .setOrigin(0, 0.5);
    if (second)
      this.add
        .text(40, y + 12, second, { ...TEXT.small, color: "#ffe9a0" })
        .setOrigin(0, 0.5);
    if (info.status === "used")
      this.button(
        600,
        y,
        "Continue",
        0x3f7d3a,
        () => this.play(info.slot, info.game),
        110,
        40,
        16,
      );
    if (info.status === "used" && makeNativePipe)
      this.button(
        490,
        y,
        "Host",
        0x4a5a7a,
        () => void this.host(info.slot, info.game),
        90,
        40,
        16,
      );
    if (info.status === "used" && info.resume && info.night)
      this.restartButton(info.slot, 745, y);
    if (info.status === "empty")
      this.button(
        745,
        y,
        "New game",
        0x3f7d3a,
        () => {
          useSlot(info.slot);
          this.scene.start("creator");
        },
        130,
        40,
        16,
      );
    if (info.status !== "empty") this.deleteButton(info.slot, 880, y);
  }

  /** Restart this day drops the day in progress for the morning. It asks twice. */
  private restartButton(slot: number, x: number, y: number): void {
    let asked = false;
    this.add
      .rectangle(x, y, 150, 40, 0x4a5a7a, 1)
      .setStrokeStyle(2, 0xffffff, 0.8)
      .setInteractive({ useHandCursor: true })
      .on("pointerdown", () => {
        if (!asked) {
          asked = true;
          label.setText("Sure?");
          this.note.setText(
            `Restart this day in slot ${slot}? Today's progress is lost. Press Sure? to confirm.`,
          );
          return;
        }
        const night = restartDay(slotStores(browserKv, slot));
        if (night) this.play(slot, night);
        else this.scene.restart();
      });
    const label = this.add
      .text(x, y, "Restart this day", { ...TEXT.body, color: "#ffffff" })
      .setOrigin(0.5);
  }

  /** Delete asks twice, so one stray tap cannot erase a save. */
  private deleteButton(slot: number, x: number, y: number): void {
    let asked = false;
    this.add
      .rectangle(x, y, 90, 40, 0xa0482e, 1)
      .setStrokeStyle(2, 0xffffff, 0.8)
      .setInteractive({ useHandCursor: true })
      .on("pointerdown", () => {
        if (!asked) {
          asked = true;
          label.setText("Sure?");
          this.note.setText(`Delete slot ${slot}? Press Sure? to confirm.`);
          return;
        }
        deleteSlot(browserKv, slot);
        this.scene.restart();
      });
    const label = this.add
      .text(x, y, "Delete", { ...TEXT.body, color: "#ffffff" })
      .setOrigin(0.5);
  }

  private play(slot: number, state: GameState): void {
    useSlot(slot);
    this.begin(state);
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
      this.play(slot, state);
    } catch {
      this.note.setText("Could not start hosting. Is another host running?");
    }
  }

  private begin(state: GameState): void {
    // A save holds the day's forage; roll only when it is missing (older saves).
    if (!state.forage.loaded)
      state.forage.respawn(
        dateOf(state.day.clock.day).season,
        farmMapOf(state).forageSpots,
        Math.random,
      );
    respawnAreaForage(state, Math.random, true);
    this.registry.set(STATE_KEY, state);
    this.scene.start("farm", resumeAt(state));
  }

  private button(
    x: number,
    y: number,
    text: string,
    color: number,
    run: () => void,
    width = 260,
    height = 52,
    size = 22,
  ): void {
    this.add
      .rectangle(x, y, width, height, color, 1)
      .setStrokeStyle(2, 0xffffff, 0.8)
      .setInteractive({ useHandCursor: true })
      .on("pointerdown", run);
    this.add
      .text(x, y, text, { ...textAt(size), color: "#ffffff" })
      .setOrigin(0.5);
  }
}
