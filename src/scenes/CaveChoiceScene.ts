import Phaser from "phaser";
import {
  BAT_FRUIT,
  BAT_ODDS,
  CAVE_MARK,
  MUSHROOM_BOXES,
  MUSHROOM_DAYS,
  MUSHROOM_WEIGHTS,
} from "../core/cave";
import { itemById } from "../core/items";
import type { GameState } from "../core/save";
import { frame, hintLine } from "./panel";
import { STATE_KEY } from "./state";
import { creatureTexture } from "./art-creatures";
import { tipOn, type Tip } from "./marks";
import { button, inset, TEXT, INK } from "./ui-kit";
import { itemCell, itemIcon } from "./ui-items";

/**
 * The farm cave choice (note 66). A villager at the door asks to use the cave
 * and the player picks fruit bats or mushrooms. The choice is permanent, so
 * the panel says what each does, and "Not yet" leaves it for another morning.
 */
export class CaveChoiceScene extends Phaser.Scene {
  private state!: GameState;
  private note!: Phaser.GameObjects.Text;
  private tips: Tip[] = [];
  private at = -1;

  constructor() {
    super("cave-choice");
  }

  create(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    frame(this, "The cave on your farm", () => this.later());
    this.tips = [];
    this.at = -1;
    this.add
      .text(912, 62, `${CAVE_MARK}g earned. Who moves into your cave?`, {
        ...TEXT.body,
        color: INK.ink,
      })
      .setOrigin(1, 0);
    this.choice(
      250,
      "Fruit bats",
      `Fruit on ${Math.round((1 - BAT_ODDS[0]) * 100)} nights in 100, up to 4.`,
      BAT_FRUIT,
      () => this.pick("bats"),
    );
    this.choice(
      710,
      "Mushrooms",
      `${MUSHROOM_BOXES} boxes, one each ${MUSHROOM_DAYS} days.`,
      MUSHROOM_WEIGHTS.map((m) => m.id),
      () => this.pick("mushrooms"),
    );
    this.note = this.add
      .text(480, 450, "For good. Close this and she asks again in a week.", {
        ...TEXT.small,
        color: INK.gold,
      })
      .setOrigin(0.5);
    const kb = this.input.keyboard;
    kb?.on("keydown-LEFT", () => this.step(-1));
    kb?.on("keydown-RIGHT", () => this.step(1));
    hintLine(this, "Left/Right: look   Esc: not yet", { y: 474, centre: true });
  }

  /** The key cursor over the things each cave gives. */
  private step(by: number): void {
    this.tips[this.at]?.focus(false);
    this.at = this.tips.length
      ? (Math.max(this.at, by > 0 ? -1 : 0) + by + this.tips.length) %
        this.tips.length
      : -1;
    this.tips[this.at]?.focus(true);
  }

  private choice(
    x: number,
    title: string,
    text: string,
    gives: readonly string[],
    run: () => void,
  ): void {
    const bats = title === "Fruit bats";
    inset(this, x - 200, 88, 400, 346);
    this.add
      .text(x, 108, title, { ...TEXT.title, color: INK.gold })
      .setOrigin(0.5);
    this.vignette(x - 176, 128, bats);
    const shown = gives.length > 6 ? gives.slice(0, 5) : gives;
    const extra = gives.length - shown.length;
    const slots = shown.length + (extra > 0 ? 1 : 0);
    shown.forEach((id, i) => {
      const cell = itemCell(
        this,
        x - (slots * 56 - 8) / 2 + i * 56,
        276,
        { item: id },
        3,
      );
      this.tips.push(tipOn(cell.hit, itemById(id)?.name ?? id));
    });
    if (extra > 0) {
      const more = this.add
        .text(x + (slots * 56 - 8) / 2 - 24, 300, `+${extra}`, TEXT.body)
        .setOrigin(0.5);
      this.tips.push(
        tipOn(
          more,
          gives
            .slice(5)
            .map((id) => itemById(id)?.name ?? id)
            .join(", "),
        ),
      );
    }
    this.add.text(x, 342, text, TEXT.small).setOrigin(0.5);
    this.add
      .text(
        x,
        362,
        bats ? "Pick it up by hand." : "Free dehydrator too.",
        TEXT.small,
      )
      .setOrigin(0.5);
    button(this, x - 110, 380, 220, 44, `Choose ${title.toLowerCase()}`, run);
  }

  /** A slice of the cave room from its own art: the roost with bats and fruit, or the boxes. */
  private vignette(x: number, y: number, bats: boolean): void {
    this.add
      .image(x, y, "int-cave-cave-shell")
      .setOrigin(0)
      .setCrop(0, 0, 176, 68)
      .setScale(2);
    const put = (px: number, py: number, key: string) =>
      this.add.image(x + px, y + py, key).setScale(2);
    if (bats) {
      put(176, 36, "int-cave-bat-roost");
      const bat = creatureTexture(this, "cave-bat", "loop-0");
      put(84, 44, bat);
      put(262, 58, bat).setFlipX(true);
      BAT_FRUIT.slice(0, 4).forEach((id, i) =>
        itemIcon(this, x + 70 + i * 70, y + 112 - (i % 2) * 10, id, 32),
      );
    } else {
      [56, 116, 176, 236, 296].forEach((px, i) => {
        put(px, 92, `int-cave-mushroom-box${i % 2 ? "-b" : ""}`);
        itemIcon(this, x + px, y + 80, MUSHROOM_WEIGHTS[i]!.id, 32);
      });
    }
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
