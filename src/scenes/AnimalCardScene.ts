import Phaser from "phaser";
import { type Animal, mealOf } from "../core/animals";
import type { GameState } from "../core/save";
import { ANIMAL_CARD, drawAnimalCard } from "./animal-card";
import { dispatch, followGuest } from "./guestlive";
import type { NameAsk } from "./NameScene";
import { closeButton, panel, TEXT, INK } from "./ui-kit";
import { STATE_KEY } from "./state";

const PAD = 36;
const W = ANIMAL_CARD.w + 2 * PAD;
const H = ANIMAL_CARD.h + 2 * PAD;
const X = (960 - W) / 2;
const Y = (540 - H) / 2;

/**
 * The card of one animal (note 167): a press on an animal that has had its fuss today opens it over the room. It shows
 * how the animal is and gives it a name, nothing else. A press beside it closes it. The farm is paused behind it.
 */
export class AnimalCardScene extends Phaser.Scene {
  private id = 0;
  private drawn: Phaser.GameObjects.GameObject[] = [];
  private message!: Phaser.GameObjects.Text;

  constructor() {
    super("animal-card");
  }

  init(data: { id: number }): void {
    this.id = data.id;
    this.drawn = [];
  }

  create(): void {
    // The press that opened it must be let go first, or it would close the card again.
    const away = this.add.zone(-2000, -2000, 5000, 5000).setOrigin(0);
    away.setInteractive().on("pointerdown", () => this.close());
    panel(this, X, Y, W, H).setInteractive();
    closeButton(this, X + W - 60, Y + 20, () => this.close());
    this.message = this.add
      .text(480, Y + H + 12, "", { ...TEXT.small, color: INK.light })
      .setOrigin(0.5, 0);
    const kb = this.input.keyboard;
    kb?.on("keydown-ESC", () => this.close());
    kb?.on("keydown-ENTER", () => this.name());
    followGuest(
      this,
      () => this.refresh(),
      (text) => this.message.setText(text),
    );
    this.refresh();
  }

  private get animal(): Animal | undefined {
    const g = this.registry.get(STATE_KEY) as GameState;
    return g.animals.animals.find((a) => a.id === this.id);
  }

  private refresh(): void {
    for (const o of this.drawn) o.destroy();
    this.drawn = [];
    const a = this.animal;
    // Sold by the other player meanwhile.
    if (!a) return this.close();
    this.drawn = drawAnimalCard(
      this,
      X + PAD,
      Y + PAD,
      a,
      mealOf(this.registry.get(STATE_KEY) as GameState, a),
      () => this.name(),
    );
  }

  private name(): void {
    const a = this.animal;
    if (!a) return;
    const ask: NameAsk = {
      title: "Name this animal",
      value: a.name,
      back: this.scene.key,
      done: (name) => {
        if (!name) return;
        const g = this.registry.get(STATE_KEY) as GameState;
        const why = dispatch(g, { kind: "animal-name", id: this.id, name });
        // A guest's card is redrawn when the host's answer comes.
        if (why === "sent") return;
        this.message.setText(why ?? "");
        this.refresh();
      },
    };
    this.scene.launch("name-horse", { ask });
    this.scene.pause();
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
