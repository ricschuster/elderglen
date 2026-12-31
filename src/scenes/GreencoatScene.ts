import Phaser from "phaser";
import { GREENCOAT_LINES, hearGreencoat } from "../core/camp";
import type { GameState } from "../core/save";
import type { DialogueData } from "./DialogueScene";
import { STATE_KEY } from "./state";

/**
 * Old Greencoat at the farm door on the morning the mines open (note 22). He
 * brings the news and gives nothing. Placeholder words and no portrait until
 * the dialogue and art notes. The farm is paused behind it.
 */
export class GreencoatScene extends Phaser.Scene {
  constructor() {
    super("greencoat");
  }

  create(): void {
    const g = this.registry.get(STATE_KEY) as GameState;
    hearGreencoat(g);
    // Spoken like everyone else: the dialogue box, which wakes the farm when it closes.
    const said: DialogueData = {
      name: "Old Greencoat",
      text: GREENCOAT_LINES.join(" "),
    };
    this.scene.start("dialogue", said);
  }
}
