import Phaser from "phaser";
import type { GameState } from "../core/save";
import { TIDE_BRIDGE_WOOD } from "../core/tidebridge";
import { footWords, fullPanel } from "./panel";
import { STATE_KEY } from "./state";
import { button, INK, TEXT } from "./ui-kit";

/**
 * Asked at the ruined tide pool footbridge (note 75): hand in the wood, or not. The farm is
 * paused behind it and mends the bridge when it resumes with a yes.
 */
export class MendScene extends Phaser.Scene {
  constructor() {
    super("mend");
  }

  create(): void {
    const g = this.registry.get(STATE_KEY) as GameState;
    const enough = g.inventory.count("wood") >= TIDE_BRIDGE_WOOD;
    fullPanel(this);
    this.add
      .text(480, 200, "Mend the footbridge?", {
        ...TEXT.title,
        color: INK.gold,
      })
      .setOrigin(0.5);
    this.add
      .text(
        480,
        250,
        `It takes ${TIDE_BRIDGE_WOOD} wood. You have ${g.inventory.count("wood")}.`,
        { ...TEXT.body, color: INK.ink },
      )
      .setOrigin(0.5);
    const yes = () => enough && this.close(true);
    const no = () => this.close(false);
    button(this, 230, 310, 220, 60, "Yes", yes).setDisabled(!enough);
    button(this, 510, 310, 220, 60, "No", no, { danger: true });
    this.add
      .text(480, 484, footWords(enough ? "Enter: yes   Esc: no" : "Esc: no"), {
        ...TEXT.body,
        color: INK.inkSoft,
      })
      .setOrigin(0.5);
    this.input.keyboard?.on("keydown-ENTER", yes);
    this.input.keyboard?.on("keydown-ESC", no);
  }

  private close(mend: boolean): void {
    this.scene.stop();
    this.scene.resume("farm", { mend });
  }
}
