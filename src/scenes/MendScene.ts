import Phaser from "phaser";
import { dateOf } from "../core/calendar";
import type { GameState } from "../core/save";
import { sceneryKey } from "../core/scenery";
import { TIDE_BRIDGE_WOOD } from "../core/tidebridge";
import { itemNeed } from "./marks";
import { fullPanel, hintLine } from "./panel";
import { STATE_KEY } from "./state";
import { button, INK, inset, TEXT } from "./ui-kit";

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
      .text(480, 66, "Mend the footbridge?", {
        ...TEXT.title,
        color: INK.gold,
      })
      .setOrigin(0.5);
    // The bridge as it lies there, in place of a word about its state.
    inset(this, 372, 88, 216, 196);
    const bridge = sceneryKey(
      "tidebridge-ruined",
      dateOf(g.day.clock.day).season,
    );
    if (this.textures.exists(bridge))
      this.add.image(480, 162, bridge).setScale(2);
    itemNeed(
      this,
      448,
      296,
      "wood",
      g.inventory.count("wood"),
      TIDE_BRIDGE_WOOD,
    );
    const yes = () => enough && this.close(true);
    const no = () => this.close(false);
    button(this, 230, 396, 220, 60, "Yes", yes).setDisabled(!enough);
    button(this, 510, 396, 220, 60, "No", no);
    hintLine(this, enough ? "Enter: yes   Esc: no" : "Esc: no", {
      y: 472,
      centre: true,
    });
    this.input.keyboard?.on("keydown-ENTER", yes);
    this.input.keyboard?.on("keydown-ESC", no);
  }

  private close(mend: boolean): void {
    this.scene.stop();
    this.scene.resume("farm", { mend });
  }
}
