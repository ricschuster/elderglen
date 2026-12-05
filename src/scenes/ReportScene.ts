import { audio } from "../audio/engine";
import Phaser from "phaser";
import { morningCues } from "../core/audio";
import { reportLines, seasonNotice } from "../core/report";
import type { SleepReport } from "../core/sleep";
import { dateOf } from "../core/calendar";
import type { GameState } from "../core/save";
import { engagedWith, marriageReportLines } from "../core/playermarriage";
import { engagedReportLine } from "../core/courtship";
import { currentSession, HostSession, playerNameOf } from "../net/session";
import { STATE_KEY } from "./state";
import { fullPanel } from "./panel";
import { button, TEXT, INK } from "./ui-kit";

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
    this.add
      .text(
        480,
        290,
        (this.report
          ? [...reportLines(this.report), ...this.marriageLines()]
          : (this.guestLines ?? [])
        ).join("\n"),
        {
          ...TEXT.body,
          color: INK.ink,
          align: "center",
          lineSpacing: 10,
          wordWrap: { width: 760 },
        },
      )
      .setOrigin(0.5);
    button(this, 360, 412, 240, 52, "Start the day", () => this.close());
    this.add
      .text(480, 484, "Enter: start the day", {
        ...TEXT.body,
        color: INK.inkSoft,
      })
      .setOrigin(0.5);
    this.input.keyboard?.on("keydown-ENTER", () => this.close());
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
