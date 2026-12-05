import Phaser from "phaser";
import { frame } from "./panel";
import { button, TEXT, INK } from "./ui-kit";

/**
 * The Exit tab (note 49, note 52): saves the day in progress, then goes to the
 * title. Continue picks the day up where it was, so no confirm is needed.
 */
export class ExitScene extends Phaser.Scene {
  constructor() {
    super("exit");
  }

  create(): void {
    frame(this, "Exit", () => undefined);
    this.add.text(48, 96, "Exit", { ...TEXT.title, color: INK.gold });
    this.add.text(
      48,
      150,
      "Save the day as it stands and go back to the title screen. Continue picks it up where you left off.",
      { ...TEXT.body, color: INK.ink, wordWrap: { width: 840 } },
    );
    button(this, 48, 280, 300, 56, "Save and exit", () => this.press(), {
      danger: true,
    });
    this.input.keyboard?.on("keydown-ENTER", () => this.press());
  }

  private press(): void {
    (
      this.scene.get("farm") as unknown as { saveResume(force: boolean): void }
    ).saveResume(true);
    this.scene.stop("menu");
    this.scene.stop("farm");
    this.scene.start("title");
  }
}
