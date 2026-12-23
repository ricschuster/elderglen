import Phaser from "phaser";
import {
  hasRead,
  LAST_PAGE_LINE,
  markRead,
  pageById,
  PAGE_TOTAL,
  pagesFound,
  shelfRows,
  spans,
  type LorePage,
} from "../core/lore";
import { shelvedPieces } from "../core/songs";
import type { GameState } from "../core/save";
import { frame, Menu, TOUCH_ROW_H, type Row } from "./panel";
import { STATE_KEY } from "./state";
import { button, INK, TEXT } from "./ui-kit";

const LEFT = 48;
const WIDTH = 864;
const TOP = 148;
const BOTTOM = 440;
const LINE_H = 24;
const LINES = Math.floor((BOTTOM - TOP) / LINE_H);

interface Word {
  text: string;
  x: number;
  italic: boolean;
  gap: boolean;
}

/**
 * The library's pages (note 144): the reading panel a found page opens on, and
 * the shelf in the reading nook. With `id` it shows that page; closing it ends
 * the visit unless it was opened from the shelf. `over` names the screen to
 * come back to (the fishing bar). The farm is paused behind it. Songs and tales
 * can join the shelf as further rows (work package C5).
 */
export class LoreScene extends Phaser.Scene {
  private state!: GameState;
  private menu!: Menu;
  private message!: Phaser.GameObjects.Text;
  private card: { destroy(): void }[] = [];
  private lines: Word[][] = [];
  private page: LorePage | undefined;
  private sheet = 0;
  private direct: string | undefined;
  private over = "farm";

  constructor() {
    super("lore");
  }

  init(data?: { id?: string; over?: string }): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.direct = data?.id;
    this.over = data?.over ?? "farm";
    this.card = [];
    this.page = undefined;
  }

  create(): void {
    const title = this.direct ? "A found page" : "Library shelf";
    this.message = frame(this, title, () => this.close()).message;
    this.menu = new Menu(this, {
      x: 24,
      y: 64,
      w: 700,
      title: "",
      rowH: TOUCH_ROW_H,
      visible: 6,
    });
    const kb = this.input.keyboard;
    kb?.on("keydown-UP", () => this.menu.move(-1));
    kb?.on("keydown-DOWN", () => this.menu.move(1));
    kb?.on("keydown-LEFT", () => this.turn(-1));
    kb?.on("keydown-RIGHT", () => this.turn(1));
    kb?.on("keydown-ENTER", () => this.enter());
    kb?.on("keydown-SPACE", () => this.enter());
    this.menu.setFocus(true);
    const page = this.direct ? pageById(this.direct) : undefined;
    if (page) this.read(page);
    else this.list();
  }

  private enter(): void {
    if (!this.page) return void this.menu.press(0);
    if (this.sheet < this.sheets() - 1) return this.turn(1);
    this.done();
  }

  private list(): void {
    this.page = undefined;
    this.clearCard();
    const rows: Row[] = shelfRows(this.state).map((r, i) => {
      if (r.title === undefined)
        return { label: `${i + 1}.  . . .`, dim: true, buttons: [] };
      return {
        label: `${i + 1}.  ${r.title}`,
        detail: r.unread ? "Not read yet" : "",
        buttons: [{ text: "Read", run: () => this.read(pageById(r.id)!) }],
      };
    });
    // The songs and tales heard are reread from the same shelf (note 144).
    for (const s of shelvedPieces(this.state))
      rows.push({
        label: s.title,
        detail: "Heard",
        buttons: [{ text: "Read", run: () => this.read(s) }],
      });
    this.menu.setRows(rows);
    const found = pagesFound(this.state);
    this.message.setText(
      found === PAGE_TOTAL
        ? `Dunmar: "${LAST_PAGE_LINE}"`
        : `${found} of ${PAGE_TOTAL} pages found.`,
    );
  }

  private read(page: LorePage): void {
    this.page = page;
    this.sheet = 0;
    this.lines = this.layout(page.text);
    // A page just found has not been marked: the twentieth brings Dunmar's line.
    const fresh = !hasRead(this.state, page.id);
    markRead(this.state, page.id);
    this.menu.setRows([]);
    this.message.setText(
      fresh && this.direct === page.id && pagesFound(this.state) === PAGE_TOTAL
        ? `Dunmar: "${LAST_PAGE_LINE}"`
        : "",
    );
    this.message.setWordWrapWidth(520);
    this.draw();
  }

  /** Break a page into lines of placed words, so italics and the gap can sit inside a line. */
  private layout(text: string): Word[][] {
    const probe = this.add.text(0, 0, "", TEXT.body).setVisible(false);
    const width = (s: string, italic: boolean): number =>
      probe.setFontStyle(italic ? "italic" : "").setText(s).width;
    const space = width("a a", false) - width("aa", false);
    const lines: Word[][] = [];
    for (const row of text.split("\n")) {
      let line: Word[] = [];
      let x = 0;
      let joined = false;
      for (const span of spans(row)) {
        const parts = span.gap ? [span.text] : span.text.split(/( +)/);
        for (const part of parts) {
          if (!part) continue;
          if (!part.trim()) {
            joined = false;
            continue;
          }
          const w = width(part, span.italic);
          let at = x === 0 ? 0 : x + (joined ? 0 : space);
          if (at + w > WIDTH && x > 0) {
            lines.push(line);
            line = [];
            at = 0;
          }
          line.push({ text: part, x: at, italic: span.italic, gap: span.gap });
          x = at + w;
          joined = true;
        }
      }
      lines.push(line);
    }
    probe.destroy();
    return lines;
  }

  private sheets(): number {
    return Math.max(1, Math.ceil(this.lines.length / LINES));
  }

  private turn(by: number): void {
    if (!this.page) return;
    const to = Phaser.Math.Clamp(this.sheet + by, 0, this.sheets() - 1);
    if (to === this.sheet) return;
    this.sheet = to;
    this.draw();
  }

  private draw(): void {
    this.clearCard();
    const page = this.page!;
    this.card.push(
      this.add.text(LEFT, 82, page.title, { ...TEXT.body, color: INK.gold }),
      this.add.text(LEFT, 112, page.byline.replace(/_/g, ""), {
        ...TEXT.body,
        color: INK.inkSoft,
      }),
    );
    const from = this.sheet * LINES;
    this.lines.slice(from, from + LINES).forEach((line, row) => {
      for (const w of line)
        this.card.push(
          this.add.text(LEFT + w.x, TOP + row * LINE_H, w.text, {
            ...TEXT.body,
            color: w.gap ? INK.danger : INK.ink,
            fontStyle: w.italic ? "italic" : "",
          }),
        );
    });
    const last = this.sheets() - 1;
    if (this.sheet > 0)
      this.card.push(
        button(this, 436, 448, 96, 44, "Back", () => this.turn(-1)),
      );
    if (this.sheet < last)
      this.card.push(
        button(this, 544, 448, 96, 44, "More", () => this.turn(1)),
      );
    this.card.push(button(this, 652, 448, 144, 44, "Shelf", () => this.list()));
  }

  /** Enter on the last sheet: a found page ends the visit, a reread one goes back to the shelf. */
  private done(): void {
    if (this.direct) this.close();
    else this.list();
  }

  private clearCard(): void {
    for (const o of this.card) o.destroy();
    this.card = [];
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume(this.over);
  }
}
