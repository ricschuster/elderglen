import Phaser from "phaser";
import { dialogueKeys } from "../core/bindings";
import { layout, typed, type Page } from "../core/dialoguepages";
import { loadDeviceSettings } from "./storage";
import { takeEsc } from "./escape";
import { addPortrait } from "./portrait";
import { INK, TEXT, UNIT, panel } from "./ui-kit";

export interface DialogueData {
  name: string;
  text: string;
  /** System lines under the spoken words: a new heart, a shut shop. */
  notes?: readonly string[];
  /** The villager id whose portrait stands on the right. */
  portrait?: string;
}

/** The box across the bottom (note 124 call 10), in menu units. */
const BOX = { x: 40, y: 340, w: 880, h: 184 };
/** Taller when someone with a portrait speaks: the whole portrait at twice its size (note 15). */
const TALL = { ...BOX, y: 268, h: 256 };
const TEXT_X = 80;
/** From the top of the box to the text. */
const TEXT_DOWN = 44;
const TEXT_W = 700;
const TALL_TEXT_W = 610;
const LINES = 4;
const TALL_LINES = 7;
const LINE_H = 24;
/** Characters a second. */
const CPS = 40;
const WELL = 160;
const PLATE_W = 96;
const PLATE_H = 32;

/** Characters the average glyph of the body style allows in `width` units, with 10 percent spare. */
function fit(avg: number, width: number): number {
  return Math.max(8, Math.floor((width * 0.95) / avg));
}

/**
 * The dialogue box: the oak and gold panel, typed text, and a
 * portrait with a name plate. Shared by the dialogue scene and the heart events.
 * `track` marks each object it makes (the heart event's stage camera ignores them).
 */
export class DialogueBox {
  /** The small box, and the taller one for a speaker with a portrait. */
  private bg: Phaser.GameObjects.Image;
  private tallBg: Phaser.GameObjects.Image;
  private shape = BOX;
  private extras: Phaser.GameObjects.GameObject[] = [];
  private body: Phaser.GameObjects.Text;
  private note: Phaser.GameObjects.Text;
  private avg: number;
  private list: Page[] = [];
  private at = 0;
  private elapsed = 0;
  private start = 0;
  private done: (() => void) | undefined;
  private open = false;

  constructor(
    private scene: Phaser.Scene,
    private track: <T extends Phaser.GameObjects.GameObject>(o: T) => T = (o) =>
      o,
  ) {
    const style = { ...TEXT.body, lineSpacing: LINE_H - 20 };
    const probe = scene.add.text(0, 0, "abcdefghijklmnopqrstuvwxyz", style);
    this.avg = probe.width / 26;
    probe.destroy();
    this.bg = track(panel(scene, BOX.x, BOX.y, BOX.w, BOX.h, "dialogue"));
    this.tallBg = track(
      panel(scene, TALL.x, TALL.y, TALL.w, TALL.h, "dialogue"),
    );
    this.body = track(scene.add.text(TEXT_X, 0, "", style));
    this.note = track(
      scene.add.text(TEXT_X, 0, "", { ...style, color: INK.inkSoft }),
    );
    this.hide();
  }

  get isOpen(): boolean {
    return this.open;
  }

  hide(): void {
    this.open = false;
    this.bg.setVisible(false);
    this.tallBg.setVisible(false);
    this.body.setVisible(false);
    this.note.setVisible(false);
    this.clear();
  }

  /** Show the empty box (for a choice, drawn over it by the caller). */
  cover(): void {
    this.hide();
    this.open = false;
    this.bg.setVisible(true);
  }

  /** Take the box off the screen, so what moves between two lines can be seen. */
  away(): void {
    this.hide();
    this.open = false;
  }

  private clear(): void {
    for (const o of this.extras) o.destroy();
    this.extras = [];
  }

  /** Show a spoken line. `done` runs when the last page is dismissed. */
  say(
    name: string,
    text: string,
    portrait: string | undefined,
    done: () => void,
    notes: readonly string[] = [],
  ) {
    this.clear();
    this.done = done;
    this.shape = portrait ? TALL : BOX;
    this.list = layout(
      text,
      fit(this.avg, portrait ? TALL_TEXT_W : TEXT_W),
      notes,
      portrait ? TALL_LINES : LINES,
    );
    this.at = 0;
    this.restart();
    this.open = true;
    this.bg.setVisible(!portrait);
    this.tallBg.setVisible(!!portrait);
    this.body.setVisible(true);
    this.note.setVisible(true);
    this.setPage();
    const add = <T extends Phaser.GameObjects.GameObject>(o: T): T => {
      this.extras.push(o);
      return this.track(o);
    };
    if (portrait) {
      const wx = BOX.x + BOX.w - 40 - WELL - 8;
      const wy = TALL.y + 36;
      for (const o of addPortrait(this.scene, portrait, wx, wy, WELL, true))
        add(o);
      const label = this.scene.add.text(0, 0, name, {
        ...TEXT.body,
        color: INK.light,
      });
      // A long name (Old Greencoat) widens the plate, which stays inside the panel.
      const pw = Math.max(PLATE_W, Math.ceil((label.width + 20) / UNIT) * UNIT);
      const px = Math.min(wx + (WELL - pw) / 2, BOX.x + BOX.w - 36 - pw);
      const py = wy + WELL + 2;
      add(
        this.scene.add
          .nineslice(
            px,
            py,
            "ui-nameplate",
            undefined,
            pw / UNIT,
            PLATE_H / UNIT,
            4,
            4,
            4,
            4,
          )
          .setOrigin(0)
          .setScale(UNIT),
      );
      // Above the plate, which was added after the text was measured.
      add(label.setPosition(px + pw / 2, py + PLATE_H / 2 - 2).setOrigin(0.5));
      this.scene.children.bringToTop(label);
    } else if (name) {
      add(
        this.scene.add.text(BOX.x + BOX.w - 40 - 120, BOX.y + 36, name, {
          ...TEXT.body,
          color: INK.gold,
        }),
      );
    }
  }

  private setPage(): void {
    const p = this.list[this.at]!;
    const y = this.shape.y + TEXT_DOWN;
    this.body.setPosition(TEXT_X, y);
    this.note.setPosition(TEXT_X, y + p.noteAt * LINE_H);
    this.render();
  }

  private render(): void {
    const p = this.list[this.at]!;
    const spoken = p.body;
    const shown = typed(spoken + p.note, this.elapsed, CPS);
    this.body.setText(shown.slice(0, spoken.length));
    this.note.setText(shown.slice(spoken.length));
  }

  private finished(): boolean {
    const p = this.list[this.at]!;
    const all = p.body + p.note;
    return typed(all, this.elapsed, CPS).length >= all.length;
  }

  private restart(): void {
    this.start = this.scene.time.now;
    this.elapsed = 0;
  }

  /** Advance the typing by the wall clock, so a slow frame rate does not slow the text. */
  tick(): void {
    if (!this.open || this.finished()) return;
    this.elapsed = this.scene.time.now - this.start;
    this.render();
  }

  /**
   * A click, tap or key: finish the page, else go to the next, else close.
   * Returns true while the box stays open.
   */
  press(): boolean {
    if (!this.open) return false;
    if (!this.finished()) {
      this.elapsed = 1e9;
      this.render();
      return true;
    }
    if (this.at < this.list.length - 1) {
      this.at += 1;
      this.restart();
      this.setPage();
      return true;
    }
    this.open = false;
    this.done?.();
    return false;
  }
}

/**
 * The dialogue scene: spoken lines over the paused farm. Click, tap, Enter, Space or the Use key
 * finishes the page and then goes on; the last page closes it; Esc closes at once.
 */
export class DialogueScene extends Phaser.Scene {
  private box!: DialogueBox;
  private opened = 0;

  constructor() {
    super("dialogue");
  }

  create(): void {
    const data = this.scene.settings.data as DialogueData;
    this.opened = this.time.now;
    this.add.rectangle(480, 270, 960, 540, 0x000000, 0).setInteractive();
    this.box = new DialogueBox(this);
    this.box.say(
      data.name,
      data.text,
      data.portrait,
      () => this.close(),
      data.notes,
    );
    const go = (): void => {
      // The tap that opened the box must not also turn its first page.
      if (this.time.now - this.opened < 200) return;
      this.box.press();
    };
    this.input.on("pointerdown", go);
    const kb = this.input.keyboard;
    // Enter, Space and the player's own Use and Action keys (rebinds included).
    const keys = dialogueKeys(loadDeviceSettings().bindings);
    kb?.on("keydown", (e: KeyboardEvent) => {
      if (keys.has(e.code)) go();
    });
    kb?.on("keydown-ESC", () => {
      takeEsc(this);
      this.close();
    });
  }

  update(): void {
    this.box.tick();
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
