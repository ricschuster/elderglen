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
  slotInfo,
  slotNote,
  slotStores,
  resumeLine,
  type SlotInfo,
} from "../core/slots";
import { startGame } from "../core/toolbar";
import { makeNativePipe } from "../net/nativepipe";
import { setSession, startHostSession, takeLostNotice } from "../net/session";
import { warmUp } from "./art-options";
import type { BakeAhead } from "./bake-ahead";
import { PROFILE_NAMES } from "./OptionsScene";
import { browserKv, loadDeviceSettings, useSlot } from "./storage";
import { STATE_KEY } from "./state";
import { fullPanel } from "./panel";
import { TEXT, INK, button, fontPx, inset, type UiButton } from "./ui-kit";

/** The page of slot cards last shown, kept across scene restarts. */
let titlePage: number | undefined;
/** Slot cards on one page. */
const PAGE_SIZE = 5;

/**
 * The first screen: save slots, five to a page (note 52). A used slot shows its farm and
 * has Continue, and Restart this day while a day is in progress; an
 * empty one starts a new game. `?new` skips this screen and starts
 * fresh, for development.
 */
export class TitleScene extends Phaser.Scene {
  private note!: Phaser.GameObjects.Text;
  private warm?: BakeAhead;

  constructor() {
    super("title");
  }

  create(data?: { play?: number }): void {
    this.warm = undefined;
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

    // Play, pressed on a card of the Saves screen.
    const chosen = data?.play && slotInfo(browserKv, data.play);
    if (chosen && chosen.status === "used")
      return this.play(chosen.slot, chosen.game);

    const slots = allSlots(browserKv);
    const last = activeSlot(browserKv);
    fullPanel(this);
    this.add
      .text(480, 66, "Elderglen", { ...fontPx(4), color: INK.ink })
      .setOrigin(0.5);
    this.add
      .text(480, 100, "A quiet farm in a valley.", TEXT.small)
      .setOrigin(0.5);
    this.note = this.add
      .text(480, 414, takeLostNotice() ?? "", {
        ...TEXT.body,
        color: INK.danger,
      })
      .setOrigin(0.5);

    this.button(780, 66, "Play together", () => this.scene.start("lobby"), 200);
    this.button(180, 66, "Saves", () => this.scene.start("saves"), 200);
    const pages = Math.ceil(slots.length / PAGE_SIZE);
    const lastPage = Math.floor((last - 1) / PAGE_SIZE);
    const page = Math.min(pages - 1, Math.max(0, titlePage ?? lastPage));
    slots
      .slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE)
      .forEach((info, i) => this.card(info, 142 + i * 56));
    if (pages > 1) {
      const go = (p: number) => {
        titlePage = p;
        this.scene.restart();
      };
      if (page > 0) this.button(250, 478, "Previous", () => go(page - 1), 110);
      if (page < pages - 1)
        this.button(710, 478, "Next", () => go(page + 1), 110);
      this.add
        .text(480, 430, `Page ${page + 1} of ${pages}`, TEXT.small)
        .setOrigin(0.5);
    }

    this.button(
      480,
      478,
      `Options (${PROFILE_NAMES[loadDeviceSettings().profile]})`,
      () => this.scene.start("options"),
      260,
    );
    const resume = slots.find((i) => i.slot === last && i.status === "used");
    const first = resume ?? slots.find((i) => i.status === "used");
    // The maps the game goes on at are painted while the player reads (note 147 W3).
    this.warm = warmUp(
      this,
      first?.status === "used" ? first.game : startGame(),
    );
    const kb = this.input.keyboard;
    kb?.on("keydown-ENTER", () => {
      if (first?.status === "used") this.play(first.slot, first.game);
    });
    kb?.on("keydown-O", () => this.scene.start("options"));
    kb?.on("keydown-S", () => this.scene.start("saves"));
    this.add
      .text(
        480,
        446,
        first
          ? "Enter: continue   S: saves   O: options"
          : "S: saves   O: options",
        TEXT.small,
      )
      .setOrigin(0.5);
  }

  update(): void {
    this.warm?.step("resting");
  }

  /** One slot: what it holds, with Continue and Restart, or New game when empty. */
  private card(info: SlotInfo, y: number): void {
    inset(this, 44, y - 26, 872, 52);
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
    this.add.text(60, second ? y - 11 : y, label, TEXT.body).setOrigin(0, 0.5);
    if (second)
      this.add
        .text(60, y + 9, second, { ...TEXT.small, color: INK.gold })
        .setOrigin(0, 0.5);
    if (info.status === "used")
      this.button(
        670,
        y,
        "Continue",
        () => this.play(info.slot, info.game),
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
          useSlot(info.slot);
          this.scene.start("creator");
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
        if (night) this.play(slot, night);
        else this.scene.restart();
      },
      150,
    );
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
