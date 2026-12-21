import Phaser from "phaser";
import { DEFAULT_HORSE_NAME, nameHorse, typeOver } from "../core/horse";
import { NAME_MAX } from "../core/guards";
import type { GameState } from "../core/save";
import { DEFAULT_PET_NAMES, PET_NAME_MAX, adoptPet } from "../core/pet";
import { STATE_KEY } from "./state";
import { fullPanel } from "./panel";
import { TEXT, INK, button, inset } from "./ui-kit";

const ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm'-"];
const KEY_W = 64;
const KEY_H = 52;
const GAP = 8;

/** A name another screen asks for (note 140): that screen is paused behind this one. */
export interface NameAsk {
  title: string;
  /** The name as it stands, shown selected: typing replaces it. */
  value: string;
  /** The scene to resume. */
  back: string;
  /** The text as typed (it may be empty), or null when the player cancelled. */
  done: (name: string | null) => void;
}

/**
 * Names the horse on the first ride (`docs/design/59_horse.md`). A modal with an
 * on-screen keyboard, so it works by touch and mouse, and a physical keyboard
 * types into it as well. Done with nothing typed, or Esc, takes "Clover". The
 * farm is paused behind it and resumes when it closes. Launched with `{ pet: true }` it names
 * the pet instead (note 122). Launched with `{ ask }` it names whatever another
 * screen asks for, with a Cancel button (note 140).
 */
export class NameScene extends Phaser.Scene {
  private text = "";
  private pet = false;
  private ask?: NameAsk;
  private selected = false;
  private closed = false;
  private shown!: Phaser.GameObjects.Text;

  constructor() {
    super("name-horse");
  }

  init(data?: { pet?: boolean; ask?: NameAsk }): void {
    this.ask = data?.ask;
    this.text = this.ask?.value ?? "";
    this.selected = this.text !== "";
    this.closed = false;
    this.pet = data?.pet === true;
  }

  create(): void {
    fullPanel(this);
    const { title, hint } = this.heading();
    this.add.text(480, 64, title, TEXT.title).setOrigin(0.5);
    this.add.text(480, 104, hint, TEXT.small).setOrigin(0.5);
    inset(this, 260, 150 - 28, 440, 56);
    this.shown = this.add.text(480, 150, "", TEXT.title).setOrigin(0.5);
    ROWS.forEach((row, r) => {
      const w = row.length * (KEY_W + GAP) - GAP;
      [...row].forEach((ch, i) =>
        this.key(
          480 - w / 2 + KEY_W / 2 + i * (KEY_W + GAP),
          230 + r * (KEY_H + GAP),
          KEY_W,
          ch,
          () => this.press(ch),
        ),
      );
    });
    const y = 230 + 3 * (KEY_H + GAP);
    const x = this.ask ? [240, 398, 739] : [260, 430, 640];
    this.key(x[0]!, y, 150, "Space", () => this.press(" "));
    this.key(x[1]!, y, 150, "Delete", () => this.press("Backspace"), true);
    this.key(x[2]!, y, 200, "Done", () => this.done());
    if (this.ask) {
      this.key(556, y, 150, "Cancel", () => this.cancel());
      // Above the screen that asked.
      this.scene.bringToTop();
    }
    this.input.keyboard?.on("keydown", (e: KeyboardEvent) => {
      if (e.key === "Enter") return this.done();
      if (e.key === "Escape") {
        if (this.ask) return this.cancel();
        this.text = "";
        return this.done();
      }
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      this.press(e.key);
    });
    this.refresh();
  }

  private heading(): { title: string; hint: string } {
    if (this.ask)
      return {
        title: this.ask.title,
        hint: `Up to ${NAME_MAX} letters. Typing replaces the name.`,
      };
    const g = this.registry.get(STATE_KEY) as GameState;
    const fallback = this.pet
      ? DEFAULT_PET_NAMES[g.look.pet.kind]
      : DEFAULT_HORSE_NAME;
    return {
      title: this.pet ? "Name your pet" : "Name your horse",
      hint: `Up to ${this.pet ? PET_NAME_MAX : NAME_MAX} letters. Leave it empty for ${fallback}.`,
    };
  }

  private key(
    x: number,
    y: number,
    w: number,
    label: string,
    run: () => void,
    danger = false,
  ): void {
    button(this, x - w / 2, y - KEY_H / 2, w, KEY_H, label, run, { danger });
  }

  private press(key: string): void {
    ({ text: this.text, selected: this.selected } = typeOver(
      { text: this.text, selected: this.selected },
      key,
    ));
    this.refresh();
  }

  private refresh(): void {
    // A selected name has no caret and is drawn soft: the next letter replaces it.
    this.shown.setColor(this.selected ? INK.inkSoft : INK.ink);
    if (this.selected) this.shown.setText(this.text);
    else this.shown.setText(this.text === "" ? "|" : `${this.text}|`);
  }

  private cancel(): void {
    this.answer(null);
  }

  /** Close, give the asking screen its answer and wake it. Only the first call counts. */
  private answer(name: string | null): void {
    const ask = this.ask;
    if (!ask || this.closed) return;
    this.closed = true;
    this.scene.stop();
    this.scene.resume(ask.back);
    ask.done(name);
  }

  private done(): void {
    if (this.ask) return this.answer(this.text);
    const g = this.registry.get(STATE_KEY) as GameState;
    if (this.pet) adoptPet(g, this.text);
    else nameHorse(g, this.text);
    this.scene.stop();
    this.scene.resume("farm");
  }
}
