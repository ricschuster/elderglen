import Phaser from "phaser";
import { stageSummit } from "../core/storyscenes";

/**
 * The summit scene (note 39): the Long Table at the hall. `ReportScene` launches
 * this while `state.summit.scenePending` is set; it hands over to the story scene
 * runner, which ends with `summit.finish()` and play resuming on the farm.
 */
export class SummitScene extends Phaser.Scene {
  constructor() {
    super("summit");
  }

  create(): void {
    this.scene.launch("heart-event", { id: stageSummit() });
    this.scene.stop();
  }
}
