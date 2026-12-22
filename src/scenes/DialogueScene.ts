import Phaser from "phaser";
import { dialogueKeys } from "../core/bindings";
import { pages, typed } from "../core/dialoguepages";
import { loadDeviceSettings } from "./storage";
import { takeEsc } from "./escape";
import { addPortrait } from "./portrait";
import { INK, TEXT, UNIT, fontPx, panel } from "./ui-kit";

export interface DialogueData {
  name: string;
  text: string;
  /** The villager id whose portrait stands on the right. */
  portrait?: string;
}

/** The box across the bottom (note 124 call 10), in menu units. */
const BOX = { x: 40, y: 340, w: 880, h: 184 };
const TEXT_X = 80;
const TEXT_Y = 384;
const TEXT_W = 700;
const LINE_H = 24;
/** Characters a second. */
const CPS = 40;
const INITIAL = 56;
const WELL = 80;
const PLATE_W = 96;
const PLATE_H = 32;

interface Page {
  /** The indented lines beside the initial (first page only). */
  head: string;
  body: string;
}

/** Characters the average glyph of the body style allows in `width` units, with 10 percent spare. */
function fit(avg: number, width: number): number {
  return Math.max(8, Math.floor((width * 0.95) / avg));
}

/** Skip `n` non-space characters of `s`, then any spaces and newlines. */
function after(s: string, n: number): string {
  let i = 0;
  for (let seen = 0; i < s.length && seen < n; i++)
    if (!/\s/.test(s[i]!)) seen++;
  return s.slice(i).replace(/^\s+/, "");
}
const solid = (s: string): number => s.replace(/\s/g, "").length;

/** Lay a line out in pages: the first has an initial with two indented lines beside it. */
function layout(text: string, avg: number): { initial: string; list: Page[] } {
  const wide = fit(avg, TEXT_W);
  const narrow = fit(avg, TEXT_W - INITIAL - 8);
  const initial = text.slice(0, 1);
  const rest = text.slice(1);
  const head = pages(rest, narrow, 2)[0]!;
  const tail = after(rest, solid(head));
  const first = tail ? pages(tail, wide, 2)[0]! : "";
  const list: Page[] = [{ head, body: first }];
  const more = first ? after(tail, solid(first)) : "";
  if (more)
    for (const p of pages(more, wide, 4)) list.push({ head: "", body: p });
  return { initial, list };
}

/**
 * The dialogue box: the oak and gold panel, an illuminated initial, typed text, and a
 * portrait with a name plate. Shared by the dialogue scene and the heart events.
 * `track` marks each object it makes (the heart event's stage camera ignores them).
 */
export class DialogueBox {
  private bg: Phaser.GameObjects.Image;
  private extras: Phaser.GameObjects.GameObject[] = [];
  private head: Phaser.GameObjects.Text;
  private body: Phaser.GameObjects.Text;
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
    this.head = track(scene.add.text(TEXT_X + INITIAL + 8, TEXT_Y, "", style));
    this.body = track(scene.add.text(TEXT_X, TEXT_Y, "", style));
    this.hide();
  }

  get isOpen(): boolean {
    return this.open;
  }

  hide(): void {
    this.open = false;
    this.bg.setVisible(false);
    this.head.setVisible(false);
    this.body.setVisible(false);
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
  ) {
    this.clear();
    this.done = done;
    const laid = layout(text, this.avg);
    this.list = laid.list;
    this.at = 0;
    this.restart();
    this.open = true;
    this.bg.setVisible(true);
    this.head.setVisible(true);
    this.body.setVisible(true);
    this.setPage();
    const add = <T extends Phaser.GameObjects.GameObject>(o: T): T => {
      this.extras.push(o);
      return this.track(o);
    };
    // The initial: a gilded square with the first letter.
    this.initialObjs(add, laid.initial);
    if (portrait) {
      const wx = BOX.x + BOX.w - 40 - WELL - 8;
      const wy = BOX.y + 36;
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

  private initialObjs(
    add: <T extends Phaser.GameObjects.GameObject>(o: T) => T,
    letter: string,
  ): void {
    add(
      this.scene.add
        .image(TEXT_X, TEXT_Y - 2, "ui-initial")
        .setOrigin(0)
        .setScale(UNIT),
    );
    add(
      this.scene.add
        .text(
          TEXT_X + INITIAL / 2,
          TEXT_Y - 2 + INITIAL / 2 - 2,
          letter.toUpperCase(),
          {
            ...fontPx(4),
            color: INK.light,
            stroke: INK.outline,
            strokeThickness: 4,
          },
        )
        .setOrigin(0.5),
    );
  }

  private setPage(): void {
    const p = this.list[this.at]!;
    this.head.setPosition(TEXT_X + INITIAL + 8, TEXT_Y);
    // Later pages have no initial: the body starts at the left on the first line.
    this.body.setPosition(
      TEXT_X,
      this.at === 0 && p.head ? TEXT_Y + 2 * LINE_H : TEXT_Y,
    );
    this.render();
  }

  private render(): void {
    const p = this.list[this.at]!;
    const shown = typed(p.head + p.body, this.elapsed, CPS);
    this.head.setText(shown.slice(0, p.head.length));
    this.body.setText(shown.slice(p.head.length));
  }

  private finished(): boolean {
    const p = this.list[this.at]!;
    return (
      typed(p.head + p.body, this.elapsed, CPS).length >=
      (p.head + p.body).length
    );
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
      this.clearInitial();
      this.setPage();
      return true;
    }
    this.open = false;
    this.done?.();
    return false;
  }

  /** Only the first page has the initial. */
  private clearInitial(): void {
    // The first two extras are the initial's picture and letter.
    for (const o of this.extras.splice(0, 2)) o.destroy();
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
    this.box.say(data.name, data.text, data.portrait, () => this.close());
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
