import Phaser from "phaser";
import { SKILLS } from "../core/skills";
import { dateOf } from "../core/calendar";
import { newGame, type GameState } from "../core/save";
import { nightSave } from "./storage";
import { STATE_KEY } from "./state";
import { footWords, fullPanel } from "./panel";
import type { FarmScene } from "./FarmScene";
import { button, TEXT, INK } from "./ui-kit";

/**
 * Shown once, when the last bundle is handed in. Placeholder text: the feast
 * scene is settled in `09_story_and_lore.md` and comes with the cast in M3. The
 * player can keep playing, which closes the day into the next morning (note 112), or start over.
 */
export class EndScene extends Phaser.Scene {
  private state!: GameState;

  constructor() {
    super("end");
  }

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
  }

  create(): void {
    const g = this.state;
    fullPanel(this);
    this.add
      .text(480, 84, "The valley is restored", {
        ...TEXT.title,
        color: INK.gold,
      })
      .setOrigin(0.5);
    this.add
      .text(480, 150, "Every bundle is complete. Thank you for playing.", {
        ...TEXT.body,
        color: INK.ink,
      })
      .setOrigin(0.5);
    const { year, season, dayOfSeason } = dateOf(g.day.clock.day);
    const lines = [
      `Days played: ${g.day.clock.day}`,
      `Date: year ${year}, ${season} ${dayOfSeason}`,
      `Money: ${g.money}g`,
      ...SKILLS.map((k) => `${k}: level ${g.skills.level(k)}`),
    ];
    this.add
      .text(480, 270, lines.join("\n"), {
        ...TEXT.body,
        color: INK.ink,
        lineSpacing: 8,
        align: "center",
      })
      .setOrigin(0.5);
    button(this, 230, 414, 220, 52, "Keep playing", () => this.resume());
    button(this, 510, 414, 220, 52, "Start over", () => this.startOver(), {
      danger: true,
    });
    this.add
      .text(480, 480, footWords("Enter: keep playing"), {
        ...TEXT.body,
        color: INK.inkSoft,
      })
      .setOrigin(0.5);
    this.input.keyboard?.on("keydown-ENTER", () => this.resume());
  }

  /** Play on (note 112 rule 1): the evening closes and the player wakes the next morning, the bridge mended. */
  private resume(): void {
    this.scene.stop();
    const farm = this.scene.get("farm") as FarmScene;
    this.scene.resume("farm");
    farm.endDay();
  }

  /** Replace the save with a new game and reload, so every scene resets. */
  private startOver(): void {
    nightSave(newGame());
    location.href = `${location.pathname}?new`;
  }
}
