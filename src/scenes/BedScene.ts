import { audio } from "../audio/engine";
import Phaser from "phaser";
import { festivalToday } from "../core/festivals";
import { weatherIcon } from "../core/hudpanel";
import { forecastWords } from "../core/roadnews";
import type { GameState } from "../core/save";
import { tipOn } from "./marks";
import { STATE_KEY } from "./state";
import { fullPanel, hintLine } from "./panel";
import { button, icon, TEXT, INK } from "./ui-kit";

/**
 * Asked when the player uses the bed: go to sleep now, or not. The farm is
 * paused behind it. Yes hands the farm a sleep request when it resumes.
 */
export class BedScene extends Phaser.Scene {
  constructor() {
    super("bed");
  }

  create(): void {
    fullPanel(this);
    this.add
      .text(480, 200, "Go to sleep?", { ...TEXT.title, color: INK.gold })
      .setOrigin(0.5);
    this.tomorrow();
    button(this, 230, 310, 220, 60, "Yes", () => this.close(true));
    button(this, 510, 310, 220, 60, "No", () => this.close(false));
    hintLine(this, "Enter: yes   Esc: no", { y: 472, centre: true });
    const kb = this.input.keyboard;
    kb?.on("keydown-ENTER", () => this.close(true));
    kb?.on("keydown-ESC", () => this.close(false));
  }

  /** Tomorrow's weather as its picture, the forecast's words on it, and a festival's name. */
  private tomorrow(): void {
    const g = this.registry.get(STATE_KEY) as GameState;
    const day = g.day.clock.day;
    this.add
      .text(468, 254, "Tomorrow", { ...TEXT.body, color: INK.ink })
      .setOrigin(1, 0.5);
    const sky = icon(this, 492, 230, `ui-weather-${weatherIcon(g.tomorrow)}`);
    sky.setDisplaySize(48, 48);
    tipOn(sky, `Forecast: ${forecastWords(day, g.tomorrow)}`);
    const f = festivalToday(day + 1);
    if (f)
      this.add
        .text(480, 292, `Tomorrow is the ${f.name}.`, {
          ...TEXT.small,
          color: INK.ink,
        })
        .setOrigin(0.5);
  }

  private close(sleep: boolean): void {
    if (sleep) audio.sfx("bed.sleep");
    this.scene.stop();
    this.scene.resume("farm", { sleep });
  }
}
