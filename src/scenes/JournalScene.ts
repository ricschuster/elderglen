import Phaser from "phaser";
import {
  JOURNAL_SECTIONS,
  defaultExpanded,
  defaultProjects,
  cancelQuest,
  goalView,
  mailLines,
  projectView,
  questEntries,
  questLines,
  toggleExpanded,
  type JournalLine,
  type JournalSection,
} from "../core/journal";
import { currentGoal, openGoals, pinGoal } from "../core/goals";
import { isDrag } from "../core/dragscroll";
import type { GameState } from "../core/save";
import { closeWindow, footWords, frame } from "./panel";
import { STATE_KEY } from "./state";
import { loadDeviceSettings } from "./storage";
import { button, COLOR, inset, TEXT } from "./ui-kit";

const VISIBLE = 13;
const BODY_TOP = 96;
const BODY_BOTTOM = 432;
const LINE_GAP = 6;
/** The width of a space in the body text. */
const SPACE_W = 4;
/** Pixels of drag that move the list by one line. */
const ROW_GUESS = 28;

/**
 * The journal (note 49): its own window, not a menu tab, on J or the HUD
 * button. Four sections, switched with Left and Right or a tap: Goals (note 148),
 * Quests, Projects and Mail. A row collapses to its title and opens on a tap or
 * click on it, or Enter on the marked one (Up and Down move the mark). In Goals, K or
 * a tap on Keep on screen pins a goal to the goal line. In Quests, X or a tap on Cancel
 * gives a request up. The farm and the clock stay paused.
 */
export class JournalScene extends Phaser.Scene {
  private section: JournalSection = "goals";
  private top = 0;
  private lines: JournalLine[] = [];
  private expanded = new Set<string>();
  /** The marked row's id: a goal, a request, or a bundle and its goods. */
  private selected: string | undefined;
  private tabs: {
    ring: Phaser.GameObjects.Rectangle;
    key: JournalSection;
  }[] = [];
  private rows: { obj: Phaser.GameObjects.Text; line: JournalLine }[] = [];
  /** A request waiting on the yes or no after Cancel. */
  private confirming: string | undefined;
  private drag = { y: 0, top: 0, moved: false };
  private more!: Phaser.GameObjects.Text;

  constructor() {
    super("journal");
  }

  init(data?: { section?: JournalSection }): void {
    this.section = JOURNAL_SECTIONS.some((s) => s.key === data?.section)
      ? data!.section!
      : "goals";
    this.top = 0;
    this.tabs = [];
    this.expanded = new Set();
    this.selected = undefined;
    this.rows = [];
    this.confirming = undefined;
    this.drag = { y: 0, top: 0, moved: false };
  }

  create(): void {
    frame(this, "Journal", () => this.close());
    JOURNAL_SECTIONS.forEach((s, i) => {
      const x = 236 + i * 132;
      button(this, x, 44, 120, 36, s.label, () => this.show(s.key));
      // The open section wears a gold ring.
      const ring = this.add
        .rectangle(x, 44, 120, 36, 0, 0)
        .setOrigin(0)
        .setStrokeStyle(4, COLOR.gold);
      this.tabs.push({ ring, key: s.key });
    });
    inset(this, 44, 88, 872, 352);
    this.more = this.add.text(48, 450, "", {
      ...TEXT.small,
      wordWrap: { width: 740 },
    });
    const kb = this.input.keyboard;
    kb?.on("keydown-J", () => this.close());
    kb?.on("keydown-LEFT", () => this.step(-1));
    kb?.on("keydown-RIGHT", () => this.step(1));
    kb?.on("keydown-UP", () => this.move(-1));
    kb?.on("keydown-DOWN", () => this.move(1));
    kb?.on("keydown-ENTER", () => this.toggleSelected());
    kb?.on("keydown-K", () => this.pin());
    kb?.on("keydown-X", () => this.askCancel());
    kb?.on("keydown-Y", () => this.answer(true));
    kb?.on("keydown-N", () => this.answer(false));
    this.input.on("pointerdown", (p: Phaser.Input.Pointer) => {
      this.drag = { y: p.y, top: this.top, moved: false };
    });
    this.input.on("pointermove", (p: Phaser.Input.Pointer) => {
      if (!p.isDown) return;
      const dy = (this.drag.y - p.y) / (this.cameras.main.zoom || 1);
      if (isDrag(0, dy)) this.drag.moved = true;
      if (!this.drag.moved) return;
      const next = this.clampTop(Math.round(this.drag.top + dy / ROW_GUESS));
      if (next !== this.top) {
        this.top = next;
        this.draw();
      }
    });
    this.input.on("pointerup", (p: Phaser.Input.Pointer) => {
      if (!this.drag.moved) this.tap(p);
    });
    this.input.on("wheel", (_p: unknown, _o: unknown, _x: number, dy: number) =>
      this.scroll(dy > 0 ? 1 : -1),
    );
    this.show(this.section);
  }

  private get state(): GameState {
    return this.registry.get(STATE_KEY) as GameState;
  }

  private show(section: JournalSection): void {
    this.section = section;
    this.top = 0;
    this.confirming = undefined;
    this.selected = undefined;
    this.expanded = new Set();
    if (section === "goals") {
      this.selected = currentGoal(this.state)?.id;
      if (this.selected) this.expanded = new Set([this.selected]);
    } else if (section === "quests") {
      this.expanded = defaultExpanded(questEntries(this.state));
      this.selected = [...this.expanded][0];
    } else if (section === "projects") {
      this.expanded = defaultProjects(this.state);
      this.selected = [...this.expanded][0];
    }
    this.build();
    this.followSelected();
    this.tabs.forEach((t) => t.ring.setVisible(t.key === section));
    this.draw();
  }

  private step(by: number): void {
    const i = JOURNAL_SECTIONS.findIndex((s) => s.key === this.section);
    const n = JOURNAL_SECTIONS.length;
    this.show(JOURNAL_SECTIONS[(i + by + n) % n]!.key);
  }

  /** Rebuild the lines from the state, what is open and what is marked. */
  private build(): void {
    const g = this.state;
    if (this.section === "goals") {
      const goals = openGoals(g, loadDeviceSettings());
      const shown = currentGoal(g)?.id;
      const lead = (id: string): number =>
        id === shown ? 2 : id === `hall:${g.goals.gave}` ? 1 : 0;
      this.lines = goalView(
        g,
        // The one on screen leads, also when it was pinned from further down. Next the bundle just given to: it fell
        // far down the list, as if it was gone (note 148, player m5).
        [...goals].sort((a, b) => lead(b.id) - lead(a.id)),
        this.expanded,
        shown,
        this.selected,
      );
    } else if (this.section === "quests")
      this.lines = questLines(g, this.expanded, this.selected, this.confirming);
    else if (this.section === "projects")
      this.lines = projectView(g, this.expanded, this.selected);
    else this.lines = mailLines(g).map((text) => ({ text }));
  }

  /** Rebuild and draw, with the marked row in sight. */
  private refresh(): void {
    this.build();
    this.followSelected();
    this.draw();
    // What opened under the marked row comes into sight too, as far as the row stays.
    const at = this.lines.findIndex((l) => l.row === this.selected);
    if (at < 0) return;
    const next = this.lines.findIndex((l, i) => i > at && l.row !== undefined);
    const end = next < 0 ? this.lines.length : next;
    while (this.top < at && this.top + this.rows.length < end) {
      this.top++;
      this.draw();
    }
  }

  private followSelected(): void {
    const i = this.lines.findIndex((l) => l.row === this.selected);
    if (i < 0) return;
    if (i < this.top) this.top = i;
    else if (i >= this.top + VISIBLE) this.top = i - VISIBLE + 1;
  }

  private move(by: number): void {
    const ids = this.lines.flatMap((l) => (l.row ? [l.row] : []));
    if (ids.length === 0) {
      this.scroll(by);
      return;
    }
    const at = ids.indexOf(this.selected ?? "");
    // Past the last row the list scrolls on to its foot.
    if (at + by >= ids.length) return this.scroll(by);
    this.selected = ids[Math.max(0, at + by)];
    this.refresh();
  }

  private toggleSelected(): void {
    if (!this.selected) return;
    this.expanded = toggleExpanded(this.expanded, this.selected);
    this.refresh();
  }

  /** Keep a goal on the goal line, or let it go. */
  private pin(id = this.selected): void {
    if (this.section !== "goals" || !id) return;
    pinGoal(this.state, id);
    this.selected = id;
    this.refresh();
  }

  /** Ask before giving up a request. */
  private askCancel(id = this.selected): void {
    if (this.section !== "quests" || !id) return;
    this.confirming = id;
    this.build();
    this.draw();
  }

  private answer(yes: boolean): void {
    const id = this.confirming;
    if (!id) return;
    this.confirming = undefined;
    // Giving one up costs nothing.
    if (yes && cancelQuest(this.state, id))
      this.selected = questEntries(this.state).at(-1)?.id;
    this.refresh();
  }

  /** A tap hits the line that is drawn under it (lines differ in height when they wrap). */
  private tap(p: Phaser.Input.Pointer): void {
    const y = this.cameras.main.getWorldPoint(p.x, p.y).y;
    const line = this.rows.find(
      (r) => y >= r.obj.y && y < r.obj.y + r.obj.height + LINE_GAP,
    )?.line;
    if (!line) return;
    if (line.yes) this.answer(true);
    else if (line.no) this.answer(false);
    else if (line.cancel) this.askCancel(line.cancel);
    else if (line.pin) this.pin(line.pin);
    else if (line.row) {
      this.confirming = undefined;
      this.selected = line.row;
      this.toggleSelected();
    }
  }

  /** Keep the top line in range; stop once the last line is on screen. */
  private clampTop(v: number): number {
    const max = Math.max(0, this.lines.length - VISIBLE);
    const atEnd = this.top + this.rows.length >= this.lines.length;
    return Math.max(0, Math.min(atEnd && v > this.top ? this.top : max, v));
  }

  private scroll(by: number): void {
    this.top = this.clampTop(this.top + by);
    this.draw();
  }

  private draw(): void {
    const rows = this.lines.some((l) => l.row);
    const hint = !rows
      ? ""
      : this.section === "goals"
        ? "   Tap or Enter: open   K: keep on screen"
        : this.section === "quests"
          ? "   Tap or Enter: open   X: cancel (Y or N to confirm)"
          : "   Tap or Enter: open a bundle, then a good to see how to get it";
    for (const r of this.rows) r.obj.destroy();
    this.rows = [];
    let y = BODY_TOP;
    for (let i = this.top; i < this.lines.length; i++) {
      const line = this.lines[i]!;
      // The leading spaces become a left edge, so a long line wraps under itself.
      const words = line.text.trimStart();
      const indent = (line.text.length - words.length) * SPACE_W;
      const obj = this.add.text(56 + indent, y, words, {
        ...TEXT.body,
        wordWrap: { width: 848 - indent },
      });
      if (y + obj.height > BODY_BOTTOM && this.rows.length > 0) {
        obj.destroy();
        break;
      }
      this.rows.push({ obj, line });
      y += obj.height + LINE_GAP;
    }
    this.more.setText(
      footWords(
        this.lines.length > this.rows.length
          ? `Drag, Up and Down, or the wheel: scroll (${this.top + 1} of ${this.lines.length})   Left and Right: section   J or Esc: close${hint}`
          : `Left and Right: section   J or Esc: close${hint}`,
      ),
    );
  }

  private close(): void {
    closeWindow(this);
  }
}
