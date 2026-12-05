import Phaser from "phaser";
import { DEFAULT_HORSE_NAME, nameHorse, typeName } from "../core/horse";
import { NAME_MAX } from "../core/guards";
import type { GameState } from "../core/save";
import { DEFAULT_PET_NAMES, PET_NAME_MAX, adoptPet } from "../core/pet";
import { STATE_KEY } from "./state";
import { WINDOW_FILL } from "./panel";
import { TEXT } from "./ui-kit";

const ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm'-"];
const KEY_W = 64;
const KEY_H = 52;
const GAP = 8;

/**
 * Names the horse on the first ride (`docs/design/59_horse.md`). A modal with an
 * on-screen keyboard, so it works by touch and mouse, and a physical keyboard
 * types into it as well. Done with nothing typed, or Esc, takes "Clover". The
 * farm is paused behind it and resumes when it closes. Launched with `{ pet: true }` it names
 * the pet instead (note 122).
 */
export class NameScene extends Phaser.Scene {
  private text = "";
  private pet = false;
  private shown!: Phaser.GameObjects.Text;

  constructor() {
    super("name-horse");
  }

  init(data?: { pet?: boolean }): void {
    this.text = "";
    this.pet = data?.pet === true;
  }

  create(): void {
    this.add
      .rectangle(480, 270, WINDOW_FILL, WINDOW_FILL, 0x10201a, 0.92)
      .setInteractive();
    const g0 = this.registry.get(STATE_KEY) as GameState;
    const fallback = this.pet
      ? DEFAULT_PET_NAMES[g0.look.pet.kind]
      : DEFAULT_HORSE_NAME;
    this.add
      .text(480, 50, this.pet ? "Name your pet" : "Name your horse", {
        ...TEXT.title,
        color: "#ffe9a0",
      })
      .setOrigin(0.5);
    this.add
      .text(
        480,
        92,
        `Up to ${this.pet ? PET_NAME_MAX : NAME_MAX} letters. Leave it empty for ${fallback}.`,
        { ...TEXT.body, color: "#ffffffcc" },
      )
      .setOrigin(0.5);
    this.add
      .rectangle(480, 150, 440, 56, 0x1c2c24, 1)
      .setStrokeStyle(2, 0xffffff, 0.8);
    this.shown = this.add
      .text(480, 150, "", { ...TEXT.title, color: "#ffffff" })
      .setOrigin(0.5);
    ROWS.forEach((row, r) => {
      const w = row.length * (KEY_W + GAP) - GAP;
      [...row].forEach((ch, i) =>
        this.key(
          480 - w / 2 + KEY_W / 2 + i * (KEY_W + GAP),
          230 + r * (KEY_H + GAP),
          KEY_W,
          ch,
          0x3a4a5a,
          () => this.press(ch),
        ),
      );
    });
    const y = 230 + 3 * (KEY_H + GAP);
    this.key(260, y, 150, "Space", 0x3a4a5a, () => this.press(" "));
    this.key(430, y, 150, "Delete", 0xa0482e, () => this.press("Backspace"));
    this.key(640, y, 200, "Done", 0x3f7d3a, () => this.done());
    this.input.keyboard?.on("keydown", (e: KeyboardEvent) => {
      if (e.key === "Enter") return this.done();
      if (e.key === "Escape") {
        this.text = "";
        return this.done();
      }
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      this.press(e.key);
    });
    this.refresh();
  }

  private key(
    x: number,
    y: number,
    w: number,
    label: string,
    color: number,
    run: () => void,
  ): void {
    this.add
      .rectangle(x, y, w, KEY_H, color, 1)
      .setStrokeStyle(2, 0xffffff, 0.6)
      .setInteractive({ useHandCursor: true })
      .on("pointerdown", run);
    this.add
      .text(x, y, label, { ...TEXT.title, color: "#ffffff" })
      .setOrigin(0.5);
  }

  private press(key: string): void {
    this.text = typeName(this.text, key);
    this.refresh();
  }

  private refresh(): void {
    this.shown.setText(this.text === "" ? "|" : `${this.text}|`);
  }

  private done(): void {
    const g = this.registry.get(STATE_KEY) as GameState;
    if (this.pet) adoptPet(g, this.text);
    else nameHorse(g, this.text);
    this.scene.stop();
    this.scene.resume("farm");
  }
}
