import Phaser from "phaser";
import { SUMMIT_SCENE } from "../core/summit";
import {
  hatColor,
  summitBeatsAfterChoice,
  summitBeatsBeforeChoice,
  summitCast,
  type SummitBeat,
} from "../core/summitscene";
import type { GameState } from "../core/save";
import { resumeSave } from "./storage";
import { STATE_KEY } from "./state";
import { fullPanel } from "./panel";
import { button, COLOR, TEXT, INK } from "./ui-kit";

/**
 * The summit scene (note 39, build step 4): the Long Table, everyone in their
 * usual hat, the steward's toast, Old Greencoat, the household lines and the
 * player's one choice of how to take the toast. Placeholder lines come from
 * `src/content/summit.json`. Launched by `ReportScene` while
 * `state.summit.scenePending` is set. Ends with `summit.finish()`, a save and
 * play resuming on the farm (step 5). Enter or a tap advances.
 */
export class SummitScene extends Phaser.Scene {
  private state!: GameState;
  private beats: SummitBeat[] = [];
  private index = 0;
  private done = false;
  private speakerText!: Phaser.GameObjects.Text;
  private lineText!: Phaser.GameObjects.Text;
  private hint!: Phaser.GameObjects.Text;
  private choiceObjs: { destroy(): void }[] = [];
  private figures: Phaser.GameObjects.Rectangle[] = [];
  private castNames: string[] = [];

  constructor() {
    super("summit");
  }

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.beats = summitBeatsBeforeChoice();
    this.index = 0;
    this.done = false;
    this.choiceObjs = [];
    this.figures = [];
  }

  create(): void {
    fullPanel(this);
    this.add
      .text(480, 68, SUMMIT_SCENE.sceneTitle, {
        ...TEXT.title,
        color: INK.gold,
      })
      .setOrigin(0.5);
    this.drawTable();
    this.speakerText = this.add
      .text(480, 290, "", { ...TEXT.body, color: INK.gold })
      .setOrigin(0.5);
    this.lineText = this.add
      .text(480, 350, "", {
        ...TEXT.body,
        color: INK.ink,
        align: "center",
        wordWrap: { width: 720 },
      })
      .setOrigin(0.5);
    this.hint = this.add
      .text(480, 484, "Enter or tap: go on", {
        ...TEXT.body,
        color: INK.inkSoft,
      })
      .setOrigin(0.5);
    this.input.keyboard?.on("keydown-ENTER", () => this.advance());
    this.input.on("pointerdown", () => this.advance());
    this.show();
  }

  /** The household in two rows of small figures, each in a usual hat. */
  private drawTable(): void {
    const cast = summitCast();
    this.castNames = cast.map((p) => p.name);
    const perRow = Math.ceil(cast.length / 2);
    this.add.rectangle(480, 190, 800, 24, 0x6b4a2e, 1);
    cast.forEach((p, i) => {
      const row = i < perRow ? 0 : 1;
      const col = row === 0 ? i : i - perRow;
      const x = 480 + (col - (perRow - 1) / 2) * 44;
      const y = row === 0 ? 135 : 235;
      this.add.rectangle(x, y + 10, 26, 28, 0xd8b890, 1);
      const hat = Phaser.Display.Color.HexStringToColor(hatColor(p.hat)).color;
      this.figures.push(
        this.add
          .rectangle(x, y - 10, 30, 12, hat, 1)
          .setStrokeStyle(1, 0x000000, 0),
      );
    });
  }

  private highlight(speaker: string | undefined): void {
    this.figures.forEach((f, i) =>
      f.setStrokeStyle(2, COLOR.gold, this.castNames[i] === speaker ? 1 : 0),
    );
  }

  private show(): void {
    const beat = this.beats[this.index];
    if (!beat) return;
    for (const o of this.choiceObjs) o.destroy();
    this.choiceObjs = [];
    if (beat.kind === "line") {
      this.speakerText.setText(beat.speaker);
      this.lineText.setText(beat.text);
      this.highlight(beat.speaker);
      this.hint.setVisible(true);
      return;
    }
    this.speakerText.setText("How do you take the toast?");
    this.lineText.setText("");
    this.highlight(undefined);
    this.hint.setVisible(false);
    beat.options.forEach((opt, i) => {
      const y = 360 + i * 56;
      this.choiceObjs.push(
        button(this, 200, y - 22, 560, 44, `${i + 1}. ${opt.label}`, () =>
          this.choose(opt.id),
        ),
      );
    });
    this.input.keyboard?.once("keydown-ONE", () => this.pick(0));
    this.input.keyboard?.once("keydown-TWO", () => this.pick(1));
    this.input.keyboard?.once("keydown-THREE", () => this.pick(2));
  }

  private pick(i: number): void {
    const beat = this.beats[this.index];
    if (beat?.kind === "choice" && beat.options[i])
      this.choose(beat.options[i].id);
  }

  private choose(id: string): void {
    const beat = this.beats[this.index];
    if (beat?.kind !== "choice") return;
    this.beats = [
      ...this.beats.slice(0, this.index),
      ...summitBeatsAfterChoice(id),
    ];
    this.show();
  }

  private advance(): void {
    if (this.done) return;
    const beat = this.beats[this.index];
    if (!beat || beat.kind === "choice") return;
    this.index += 1;
    if (this.index >= this.beats.length) {
      this.close();
      return;
    }
    this.show();
  }

  /** Step 5: the scene is played, so play resumes. */
  private close(): void {
    this.done = true;
    this.state.summit.finish();
    resumeSave(this.state);
    this.scene.stop();
    this.scene.resume("farm");
  }
}
