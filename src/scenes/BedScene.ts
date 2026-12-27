import { audio } from "../audio/engine";
import Phaser from "phaser";
import { festivalToday } from "../core/festivals";
import type { GameState } from "../core/save";
import { STATE_KEY } from "./state";
import { footWords, fullPanel } from "./panel";
import { button, TEXT, INK } from "./ui-kit";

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
    this.add
      .text(480, 250, this.forecast(), {
        ...TEXT.body,
        color: INK.ink,
        align: "center",
      })
      .setOrigin(0.5);
    button(this, 230, 310, 220, 60, "Yes", () => this.close(true));
    button(this, 510, 310, 220, 60, "No", () => this.close(false), {
      danger: true,
    });
    this.add
      .text(480, 484, footWords("Enter: yes   Esc: no"), {
        ...TEXT.body,
        color: INK.inkSoft,
      })
      .setOrigin(0.5);
    const kb = this.input.keyboard;
    kb?.on("keydown-ENTER", () => this.close(true));
    kb?.on("keydown-ESC", () => this.close(false));
  }

  /** Tomorrow's weather, as the weather glass gives it. */
  private forecast(): string {
    const g = this.registry.get(STATE_KEY) as GameState;
    const f = festivalToday(g.day.clock.day + 1);
    const festival = f ? `\nTomorrow is the ${f.name}.` : "";
    return `The day ends and the night passes.\nForecast for tomorrow: ${g.tomorrow === "stormy" ? "a thunderstorm" : g.tomorrow === "rainy" ? "rain" : g.tomorrow === "snowy" ? "snow" : "clear skies"}.${festival}`;
  }

  private close(sleep: boolean): void {
    if (sleep) audio.sfx("bed.sleep");
    this.scene.stop();
    this.scene.resume("farm", { sleep });
  }
}
