import { audio } from "../audio/engine";
import Phaser from "phaser";
import { morningCues } from "../core/audio";
import {
  newsRows,
  reportLines,
  seasonNotice,
  type NewsPicture,
} from "../core/report";
import type { CardPicture } from "../core/goals";
import { animalSheet } from "../core/animals";
import type { SleepReport } from "../core/sleep";
import { dateOf } from "../core/calendar";
import type { GameState } from "../core/save";
import { engagedWith, marriageReportLines } from "../core/playermarriage";
import { engagedReportLine } from "../core/courtship";
import { currentSession, HostSession, playerNameOf } from "../net/session";
import { STATE_KEY } from "./state";
import { fullPanel, hintLine } from "./panel";
import { button, TEXT, INK } from "./ui-kit";
import { animalCell, animalTexture } from "./art-animal";
import { cardPicture } from "./card-picture";
import { carpenterPictures } from "./carpenter-pictures";
import { fitIcon } from "./icon-fit";
import { tipOn, type Tip } from "./marks";
import { Pager } from "./pager";

/** The news stands between these, under the date or the season notice. */
const NEWS_TOP = 148;
const NOTICE_TOP = 208;
const NEWS_BOTTOM = 402;
/** A card's picture, its line, the space between cards and the widest a line and its words get. */
const PICTURE = 40;
const ROW_H = 44;
const GAP = 32;
const WIDE = 800;
const TEXT_W = 700;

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
      .text(
        480,
        76,
        `${season[0]!.toUpperCase()}${season.slice(1)} ${dayOfSeason}`,
        {
          ...TEXT.title,
          color: INK.ink,
        },
      )
      .setOrigin(0.5);
    this.add
      .text(480, 122, `Year ${year}, day ${day} on the farm`, {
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
    hintLine(this, "Enter: start the day   Tab: words", {
      y: 472,
      centre: true,
    });
    this.input.keyboard?.on("keydown-ENTER", () => this.close());
  }

  /**
   * The news as pictures with a few words, lines of one kind side by side; pages when there is much.
   * The whole line shows on hover, on a held finger and on the cell Tab is on.
   */
  private news(lines: string[], top: number): void {
    const room = NEWS_BOTTOM - top;
    type Card = ReturnType<typeof newsRows>[number][number];
    const flow: { card: Card; w: number; x: number }[][] = [];
    for (const row of newsRows(lines)) {
      let line: (typeof flow)[number] = [];
      let used = 0;
      for (const card of row) {
        const probe = this.add.text(0, 0, card.short, TEXT.body);
        const w = PICTURE + 8 + Math.min(probe.width, TEXT_W);
        probe.destroy();
        if (line.length > 0 && used + GAP + w > WIDE) {
          flow.push(line);
          line = [];
          used = 0;
        }
        const x = line.length > 0 ? used + GAP : 0;
        line.push({ card, w, x });
        used = x + w;
      }
      flow.push(line);
    }
    const perPage = Math.max(1, Math.floor(room / ROW_H));
    const wide = Math.max(
      0,
      ...flow.map((l) => (l.at(-1)?.x ?? 0) + (l.at(-1)?.w ?? 0)),
    );
    const left = Math.round(480 - wide / 2);
    let parts: Phaser.GameObjects.GameObject[] = [];
    let tips: Tip[] = [];
    let at = -1;
    const show = (page: number) => {
      for (const o of parts) o.destroy();
      parts = [];
      tips = [];
      at = -1;
      const rows = flow.slice(page * perPage, (page + 1) * perPage);
      // A short report sits in the middle of its room, a long one fills it.
      const y0 =
        flow.length > perPage
          ? top
          : top + Math.round((room - rows.length * ROW_H) / 2);
      rows.forEach((line, i) => {
        const y = y0 + i * ROW_H;
        for (const { card, w, x } of line) {
          parts.push(
            ...this.picture(left + x, y + (ROW_H - PICTURE) / 2, card.picture),
          );
          const words = this.add
            .text(left + x + PICTURE + 8, y + ROW_H / 2, card.short, {
              ...TEXT.body,
              color: INK.ink,
              wordWrap: { width: TEXT_W },
            })
            .setOrigin(0, 0.5);
          const zone = this.add.zone(left + x, y, w, ROW_H).setOrigin(0);
          parts.push(words, zone);
          tips.push(tipOn(zone, card.words));
        }
      });
    };
    new Pager(this, Math.ceil(flow.length / perPage) || 1, 414, show);
    this.input.keyboard?.on("keydown-TAB", (e: KeyboardEvent) => {
      e.preventDefault();
      tips[at]?.focus(false);
      at = (at + 1) % Math.max(1, tips.length);
      tips[at]?.focus(true);
    });
  }

  /** A card's picture in a square of `PICTURE` units. */
  private picture(
    x: number,
    y: number,
    picture: NewsPicture,
  ): Phaser.GameObjects.GameObject[] {
    const cx = x + PICTURE / 2;
    const cy = y + PICTURE / 2;
    const at = picture.indexOf(":");
    const kind = at < 0 ? picture : picture.slice(0, at);
    const id = picture.slice(at + 1);
    const image = (key: string) => [this.add.image(cx, cy, key).setScale(2)];
    if (kind === "heart") return image("ui-heart-full");
    if (kind === "tab") return image(`ui-tabicon-${id}`);
    if (kind === "weather") return image(`ui-weather-${id}`);
    if (kind === "animal") {
      const animal = this.state.animals.animals.find((a) => a.name === id);
      if (!animal) return image("ui-tabicon-animals");
      const scale = Math.floor(PICTURE / animalCell(animalSheet(animal)));
      return [
        this.add
          .image(cx, cy, animalTexture(this, animal), "down-0")
          .setScale(Math.max(1, scale)),
      ];
    }
    if (kind === "farm") {
      const farm = carpenterPictures(this, this.state);
      const key =
        id === "house"
          ? farm.house(this.state.houseTier)
          : id === "coop"
            ? farm.coop(1)
            : id === "barn"
              ? farm.barn(1)
              : id === "silo"
                ? farm.silo()
                : farm.stable();
      return key
        ? [fitIcon(this.add.image(cx, cy, key), key, PICTURE)]
        : image("ui-tabicon-animals");
    }
    return cardPicture(
      this,
      this.state,
      picture as CardPicture,
      x,
      y,
      kind === "face" ? PICTURE : 32,
    );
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
