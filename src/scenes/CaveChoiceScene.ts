import Phaser from "phaser";
import {
  BAT_ODDS,
  CAVE_MARK,
  MUSHROOM_BOXES,
  MUSHROOM_DAYS,
} from "../core/cave";
import type { GameState } from "../core/save";
import { footWords, frame } from "./panel";
import { STATE_KEY } from "./state";
import { button, inset, TEXT, INK } from "./ui-kit";

/**
 * The farm cave choice (note 66). A villager at the door asks to use the cave
 * and the player picks fruit bats or mushrooms. The choice is permanent, so
 * the panel says what each does, and "Not yet" leaves it for another morning.
 */
export class CaveChoiceScene extends Phaser.Scene {
  private state!: GameState;
  private note!: Phaser.GameObjects.Text;

  constructor() {
    super("cave-choice");
  }

  create(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    frame(this, "The cave on your farm", () => this.later());
    this.add
      .text(
        480,
        110,
        `A neighbour comes to the door. Your farm has earned ${CAVE_MARK}g, and the empty cave in the north wall could be put to use. She asks which you would like. The choice is for good, but there is no hurry: close this, and she asks again in a week.`,
        {
          ...TEXT.body,
          color: INK.ink,
          align: "center",
          wordWrap: { width: 760 },
        },
      )
      .setOrigin(0.5, 0);
    this.choice(
      250,
      "Fruit bats",
      `Each night the bats may leave fruit on the cave floor (about ${Math.round((1 - BAT_ODDS[0]) * 100)} nights in 100 bring some, up to 4). Pick it up by hand. Botanists get the best grade.`,
      () => this.pick("bats"),
    );
    this.choice(
      710,
      "Mushrooms",
      `${MUSHROOM_BOXES} growing boxes, each making a mushroom every ${MUSHROOM_DAYS} days, in any season. A free dehydrator comes with the cave.`,
      () => this.pick("mushrooms"),
    );
    this.note = this.add
      .text(480, 452, "", { ...TEXT.body, color: INK.gold })
      .setOrigin(0.5);
    this.add
      .text(480, 484, footWords("Esc: not yet"), {
        ...TEXT.body,
        color: INK.inkSoft,
      })
      .setOrigin(0.5);
  }

  private choice(
    x: number,
    title: string,
    text: string,
    run: () => void,
  ): void {
    inset(this, x - 190, 210, 380, 220);
    this.add
      .text(x, 230, title, { ...TEXT.title, color: INK.gold })
      .setOrigin(0.5);
    this.add
      .text(x, 300, text, {
        ...TEXT.body,
        color: INK.ink,
        align: "center",
        wordWrap: { width: 350 },
      })
      .setOrigin(0.5, 0.5);
    button(this, x - 110, 378, 220, 44, `Choose ${title.toLowerCase()}`, run);
  }

  private pick(choice: "bats" | "mushrooms"): void {
    if (!this.state.cave.choose(choice)) return;
    this.note.setText(
      choice === "bats"
        ? "The bats move in tonight. The cave is in the north wall of the farm."
        : "The boxes are set up. The cave is in the north wall of the farm.",
    );
    this.time.delayedCall(1400, () => this.close());
  }

  private later(): void {
    this.state.cave.putOff(this.state.day.clock.day);
    this.close();
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
