import Phaser from "phaser";
import {
  faceOf,
  HAIR_STYLES,
  stepColour,
  type Face,
  type PlayerLook,
  dressedLook,
} from "../core/look";
import { playerLook } from "../core/mirror";
import type { GameState } from "../core/save";
import { paintFigure } from "./art";
import {
  colourPicker,
  type ColourField,
  type ColourPicker,
} from "./colour-picker";
import { takeEsc } from "./escape";
import { dispatch } from "./guestlive";
import { fullPanel, hintLine } from "./panel";
import { STATE_KEY } from "./state";
import { button, COLOR, inset, TEXT } from "./ui-kit";

const PREVIEW_KEY = "mirror-preview";
const DIRS = ["down", "right", "up", "left"] as const;
/** The glass the farmer stands in. */
const GLASS = 0xb4ced0;
/** The farmer's feet and size: large, and smaller above the open colour picker. */
const LARGE = { y: 388, scale: 8 };
const SMALL = { y: 244, scale: 4.5 };
const X0 = 460;
/** Keyboard order: hairstyle, hair, eyes, Cancel, Done. */
const ROWS = 5;

/**
 * The home mirror (note 158): the farmer large, the hairstyle, hair and eye colours. Nothing
 * changes in the world until Done; Cancel, Escape and Back leave the old look. The farm is
 * paused behind it.
 */
export class MirrorScene extends Phaser.Scene {
  private draft!: Face;
  private focus = 0;
  private dir = 0;
  private picker: ColourPicker | undefined;
  private sprite!: Phaser.GameObjects.Image;
  private styleName!: Phaser.GameObjects.Text;
  private swatches!: Record<
    ColourField & keyof Face,
    Phaser.GameObjects.Rectangle
  >;
  private marks: Phaser.GameObjects.Rectangle[] = [];

  constructor() {
    super("mirror");
  }

  private get state(): GameState {
    return this.registry.get(STATE_KEY) as GameState;
  }

  private get mine(): PlayerLook {
    return playerLook(this.state, this.state.players.localId);
  }

  create(): void {
    this.draft = faceOf(this.mine);
    this.focus = 0;
    this.dir = 0;
    this.picker = undefined;
    this.marks = [];
    fullPanel(this);
    this.add.text(60, 48, "Mirror", TEXT.title);
    inset(this, 56, 92, 368, 332);
    this.add.rectangle(64, 100, 352, 316, GLASS).setOrigin(0);
    // Two slanting strokes of light, so it reads as glass.
    for (const [x, y, len] of [
      [96, 148, 90],
      [372, 300, 130],
    ] as const)
      this.add.rectangle(x, y, 8, len, 0xffffff, 0.35).setAngle(35);
    this.paint();
    this.sprite = this.add
      .image(240, LARGE.y, PREVIEW_KEY, "down-0")
      .setOrigin(0.5, 1)
      .setScale(LARGE.scale)
      .setInteractive({ useHandCursor: true })
      .on("pointerdown", () => this.turn());
    this.time.addEvent({
      delay: 1600,
      loop: true,
      callback: () => this.turn(),
    });

    this.label(108, "Hairstyle");
    this.mark(0, X0, 134, 444, 56);
    button(this, X0 + 4, 138, 72, 48, "<", () => this.step(-1));
    button(this, X0 + 368, 138, 72, 48, ">", () => this.step(1));
    this.styleName = this.add.text(X0 + 222, 162, "", TEXT.body).setOrigin(0.5);
    this.swatches = {
      hair: this.colourRow(1, 222, "Hair", "hair"),
      eyes: this.colourRow(2, 300, "Eyes", "eyes"),
    };
    this.mark(3, 604, 444, 144, 56);
    button(this, 608, 448, 136, 48, "Cancel", () => this.close());
    this.mark(4, 764, 444, 144, 56);
    button(this, 768, 448, 136, 48, "Done", () => this.done());
    hintLine(this, "Arrows: choose and change   Esc: cancel");
    this.input.keyboard?.on("keydown", (e: KeyboardEvent) => this.onKey(e));
    this.refresh();
  }

  private label(y: number, text: string): void {
    this.add.text(X0 + 4, y, text, TEXT.body);
  }

  private mark(i: number, x: number, y: number, w: number, h: number): void {
    this.marks[i] = this.add
      .rectangle(x, y, w, h)
      .setOrigin(0)
      .setStrokeStyle(3, COLOR.gold, 0);
  }

  private colourRow(
    row: number,
    y: number,
    text: string,
    field: "hair" | "eyes",
  ): Phaser.GameObjects.Rectangle {
    this.label(y - 26, text);
    this.mark(row, X0, y, 444, 56);
    const open = () => {
      this.focus = row;
      this.openPicker(field);
    };
    const swatch = this.add
      .rectangle(X0 + 4, y + 4, 120, 48, 0)
      .setOrigin(0)
      .setStrokeStyle(2, COLOR.ink, 1)
      .setInteractive({ useHandCursor: true })
      .on("pointerdown", open);
    button(this, X0 + 136, y + 4, 304, 48, "Change colour", open);
    return swatch;
  }

  private paint(): void {
    const look = { ...this.mine, ...this.draft };
    paintFigure(this, PREVIEW_KEY, dressedLook(look, this.state.wardrobe));
  }

  private refresh(): void {
    this.paint();
    this.sprite.setFrame(`${DIRS[this.dir]}-0`);
    const at = HAIR_STYLES.findIndex((s) => s.id === this.draft.hairStyle);
    this.styleName.setText(`${at + 1}. ${HAIR_STYLES[at]?.name ?? ""}`);
    for (const f of ["hair", "eyes"] as const)
      this.swatches[f].setFillStyle(
        Phaser.Display.Color.HexStringToColor(this.draft[f]).color,
      );
    this.marks.forEach((m, i) =>
      m.setStrokeStyle(3, COLOR.gold, i === this.focus ? 1 : 0),
    );
    this.picker?.refresh();
  }

  private set(change: Partial<Face>): void {
    this.draft = { ...this.draft, ...change };
    this.refresh();
  }

  private turn(): void {
    this.dir = (this.dir + 1) % DIRS.length;
    this.sprite.setFrame(`${DIRS[this.dir]}-0`);
  }

  private step(d: number): void {
    const n = HAIR_STYLES.length;
    const at = HAIR_STYLES.findIndex((s) => s.id === this.draft.hairStyle);
    this.focus = 0;
    this.set({ hairStyle: HAIR_STYLES[(at + d + n) % n]!.id });
  }

  private openPicker(field: "hair" | "eyes"): void {
    if (this.picker) return;
    this.sprite.setY(SMALL.y).setScale(SMALL.scale);
    this.picker = colourPicker(
      this,
      field,
      () => this.draft[field],
      (hex) => this.set({ [field]: hex }),
      () => this.closePicker(),
    );
    this.refresh();
  }

  private closePicker(): void {
    this.picker?.close();
    this.picker = undefined;
    this.sprite.setY(LARGE.y).setScale(LARGE.scale);
    this.refresh();
  }

  private onKey(e: KeyboardEvent): void {
    if (this.picker) {
      if (e.key === "Escape" || e.key === "Enter") this.closePicker();
      return;
    }
    if (e.key === "Escape") {
      takeEsc(this);
      return this.close();
    }
    const d = e.key === "ArrowLeft" ? -1 : e.key === "ArrowRight" ? 1 : 0;
    if (e.key === "ArrowDown") this.focus = (this.focus + 1) % ROWS;
    else if (e.key === "ArrowUp") this.focus = (this.focus + ROWS - 1) % ROWS;
    else if (d && this.focus === 0) return this.step(d);
    else if (d && this.focus < 3) {
      const f = this.focus === 1 ? "hair" : "eyes";
      return this.set({
        [f]: stepColour(this.draft[f], d, e.shiftKey, e.altKey),
      });
    } else if (d) this.focus = d < 0 ? 3 : 4;
    else if (e.key !== "Enter") return;
    else if (this.focus === 0) this.focus = 1;
    else if (this.focus === 1) return this.openPicker("hair");
    else if (this.focus === 2) return this.openPicker("eyes");
    else if (this.focus === 3) return this.close();
    else return this.done();
    this.refresh();
  }

  private done(): void {
    const now = faceOf(this.mine);
    if (JSON.stringify(now) !== JSON.stringify(this.draft))
      dispatch(this.state, { kind: "mirror-face", ...this.draft });
    this.close();
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
