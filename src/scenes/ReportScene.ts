import { audio } from "../audio/engine";
import Phaser from "phaser";
import { morningCues } from "../core/audio";
import { newsIcon, reportLines, seasonNotice } from "../core/report";
import type { SleepReport } from "../core/sleep";
import { dateOf } from "../core/calendar";
import type { GameState } from "../core/save";
import { engagedWith, marriageReportLines } from "../core/playermarriage";
import { engagedReportLine } from "../core/courtship";
import { currentSession, HostSession, playerNameOf } from "../net/session";
import { STATE_KEY } from "./state";
import { fullPanel } from "./panel";
import { button, COLOR, TEXT, INK } from "./ui-kit";
import { drawWeather } from "./hudpanel";
import { itemIcon } from "./ui-items";
import { Pager } from "./pager";

/** The news stands between these, under the date or the season notice. */
const NEWS_TOP = 148;
const NOTICE_TOP = 208;
const NEWS_BOTTOM = 402;
const ICON_W = 40;

/** The morning report, drawn over the paused farm after every night. */
export class ReportScene extends Phaser.Scene {
  private report: SleepReport | undefined;
  /** A guest's report arrives as words from the host (the `night` message). */
  private guestLines: string[] | undefined;
  private day: number | undefined;
  private state!: GameState;

  constructor() {
    super("report");
  }

  init(data: { report?: SleepReport; lines?: string[]; day?: number }): void {
    this.report = data.report;
    this.day = data.day;
    this.guestLines = data.lines;
    this.state = this.registry.get(STATE_KEY) as GameState;
  }

  /** The engaged notice and a told divorce, in a multiplayer game (note 12). */
  private marriageLines(): string[] {
    const net = currentSession();
    const today = this.state.day.clock.day;
    // Engaged to a villager: the notice shows in single player too (owner, 2026-11-21).
    const villager = engagedReportLine(
      this.state.marriage,
      today,
      !!net && !!engagedWith(this.state.playerMarriage, net.localId),
    );
    if (!net) return villager ? [villager] : [];
    const lines = marriageReportLines(
      this.state.playerMarriage,
      net.localId,
      this.state.day.clock.day,
      (id) => playerNameOf(net, id),
      net instanceof HostSession ? net.world.lastDivorces : [],
      net instanceof HostSession ? net.world.lastWeddings : [],
    );
    return villager ? [villager, ...lines] : lines;
  }

  /** The morning's sounds, a beat apart so each can be heard: sprinklers, animals, letters, achievements. */
  private morningSounds(): void {
    const r = this.report;
    if (!r) return;
    const cues = morningCues({
      newMail: r.newMail,
      achievements: r.achievements,
      sprinklers:
        this.state.sprinklers.count + this.state.greenhouseSprinklers.count,
      eggs: r.animals.eggs,
      barn: r.animals.barn,
    });
    cues.forEach((id, i) =>
      this.time.delayedCall(350 + i * 650, () => audio.sfx(id)),
    );
  }

  create(): void {
    this.morningSounds();
    fullPanel(this);
    // A guest's copy of the farm may not hold the new day yet: the night news carries it.
    const day = this.day ?? this.state.day.clock.day;
    const { season, dayOfSeason, year } = dateOf(day);
    this.add
      .text(480, 76, `Day ${day}`, {
        ...TEXT.title,
        color: INK.ink,
      })
      .setOrigin(0.5);
    this.add
      .text(480, 122, `Year ${year}, ${season} ${dayOfSeason}`, {
        ...TEXT.body,
        color: INK.gold,
      })
      .setOrigin(0.5);
    const notice = this.report ? seasonNotice(this.report) : undefined;
    if (notice) {
      this.add
        .text(480, 180, notice, { ...TEXT.title, color: INK.gold })
        .setOrigin(0.5);
    }
    this.news(
      this.report
        ? [...reportLines(this.report), ...this.marriageLines()]
        : (this.guestLines ?? []),
      notice ? NOTICE_TOP : NEWS_TOP,
    );
    button(this, 360, 412, 240, 52, "Start the day", () => this.close());
    this.add
      .text(480, 484, "Enter: start the day", {
        ...TEXT.body,
        color: INK.inkSoft,
      })
      .setOrigin(0.5);
    this.input.keyboard?.on("keydown-ENTER", () => this.close());
  }

  /** One row for each line of news, its picture at the left; pages when there are many. */
  private news(lines: string[], top: number): void {
    const room = NEWS_BOTTOM - top;
    const texts = lines.map((line) =>
      this.add.text(0, 0, line, {
        ...TEXT.body,
        color: INK.ink,
        wordWrap: { width: 680 },
      }),
    );
    const tall = (i: number) => Math.max(32, (texts[i]?.height ?? 0) + 6);
    const pages: number[][] = [[]];
    let used = 0;
    texts.forEach((_, i) => {
      if (used + tall(i) > room && used > 0) {
        pages.push([]);
        used = 0;
      }
      pages[pages.length - 1]?.push(i);
      used += tall(i);
    });
    const wide = Math.max(0, ...texts.map((t) => t.width));
    const x = Math.round(480 - (wide + ICON_W) / 2);
    const pictures: { destroy(): void }[] = [];
    const show = (page: number) => {
      for (const o of pictures.splice(0)) o.destroy();
      texts.forEach((t) => t.setVisible(false));
      const rows = pages[page] ?? [];
      const height = rows.reduce((n, i) => n + tall(i), 0);
      // A short report sits in the middle of its room, a long one fills it.
      let y = pages.length > 1 ? top : top + Math.round((room - height) / 2);
      for (const i of rows) {
        const mid = y + tall(i) / 2;
        texts[i]
          ?.setPosition(x + ICON_W, Math.round(mid))
          .setOrigin(0, 0.5)
          .setVisible(true);
        const picture = this.picture(x + 14, mid, lines[i] ?? "");
        if (picture) pictures.push(picture);
        y += tall(i);
      }
    };
    new Pager(this, pages.length, 414, show);
  }

  private picture(
    x: number,
    y: number,
    line: string,
  ): { destroy(): void } | undefined {
    const icon = newsIcon(line);
    if (!icon) return undefined;
    if (icon === "coin" || icon === "heart")
      return this.add
        .image(x, y, icon === "coin" ? "ui-coin" : "ui-heart-full")
        .setScale(2);
    if ("item" in icon) return itemIcon(this, x, y, icon.item, 28);
    if ("tab" in icon)
      return this.add.image(x, y, `ui-tabicon-${icon.tab}`).setScale(2);
    const g = this.add.graphics();
    // The cloud is pale: it needs a dark ground on the vellum.
    g.fillStyle(COLOR.ink, 1).fillRoundedRect(x - 14, y - 14, 28, 28, 4);
    drawWeather(g, icon.weather, x, icon.weather === "sun" ? y : y - 1);
    return g;
  }

  private close(): void {
    audio.sfx("day.start");
    this.scene.stop();
    // The steward's call is owed a scene (note 39, step 4): the stub takes it.
    if (this.state.summit.scenePending) this.scene.launch("summit");
    // The ancestors' evaluation, owed from year 3 (note 83).
    else if (this.state.shrine.pending)
      this.scene.launch("shrine", { mode: "first" });
    else this.scene.resume("farm");
  }
}
