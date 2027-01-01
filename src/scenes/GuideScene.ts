import Phaser from "phaser";
import { guideCategories } from "../core/guide";
import type { GuideCategory, GuideEntry } from "../core/guide";
import type { GameState } from "../core/save";
import { iconKey } from "./art";
import { stepList } from "./guide-steps";
import { detailPanel, type Detail } from "./item-grid";
import {
  closeWindow,
  frame,
  isHosted,
  LIST_BOTTOM,
  Menu,
  TOUCH_ROW_H,
  type Row,
  hintLine,
  footWords,
} from "./panel";
import { addPortrait } from "./portrait";
import { STATE_KEY } from "./state";
import { loadDeviceSettings } from "./storage";

const LEARN_MORE = "There is more to learn once you make or grow one.";

/**
 * The Guide tab (note 101): a reference of what the player has found. The list
 * shows the categories, then the entries of one, each with its picture, and a
 * panel about the entry under the cursor. Entries are built by `core/guide.ts`;
 * nothing here holds a fact.
 */
export class GuideScene extends Phaser.Scene {
  private state!: GameState;
  private menu!: Menu;
  private detail: { destroy(): void }[] = [];
  private hint!: ReturnType<typeof hintLine>;
  /** The next page of the card's steps, when it has more than one. */
  private more: (() => void) | undefined;
  private cats: GuideCategory[] = [];
  /** The category whose entries are open, or undefined for the category list. */
  private open: GuideCategory | undefined;

  constructor() {
    super("guide");
  }

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.open = undefined;
    this.detail = [];
  }

  create(): void {
    frame(this, "Guide", () => closeWindow(this));
    this.hint = hintLine(this, "");
    this.menu = new Menu(this, {
      x: 24,
      y: isHosted(this) ? 60 : 82,
      w: 528,
      title: "Guide",
      rowH: TOUCH_ROW_H,
      visible: 7,
      onCursor: () => this.showDetail(),
    });
    const kb = this.input.keyboard;
    kb?.on("keydown-UP", () => this.menu.move(-1));
    kb?.on("keydown-DOWN", () => this.menu.move(1));
    kb?.on("keydown-ENTER", () => {
      if (this.entry()) this.more?.();
      else this.menu.press(0);
    });
    kb?.on("keydown-BACKSPACE", () => this.back());
    this.menu.setFocus(true);
    this.refresh();
  }

  private refresh(): void {
    this.cats = guideCategories(this.state, loadDeviceSettings());
    const c = this.open && this.cats.find((x) => x.id === this.open!.id);
    this.open = c;
    this.menu.setTitle(c ? c.name : "You see only what you have found.");
    if (!c) {
      this.hint.setText(footWords("Arrows: move   Enter: open   Esc: close"));
      this.menu.setRows(
        this.cats.map((cat) => ({
          label: cat.name,
          detail: `${cat.entries.length}`,
          icon: iconKey(cat.icon) ?? "",
          // After this event: opening rebuilds the list that sent it.
          buttons: [{ text: "Open", run: () => this.later(cat) }],
        })),
      );
    } else {
      const rows: Row[] = [
        {
          label: "Back to the categories",
          buttons: [{ text: "Back", run: () => this.later(undefined) }],
        },
        ...c.entries.map((e) => this.row(e)),
      ];
      if (c.entries.length === 0)
        rows.push({ label: "Nothing found yet.", dim: true, buttons: [] });
      this.menu.setRows(rows);
    }
    this.showDetail();
  }

  private row(e: GuideEntry): Row {
    const id = e.portrait;
    return {
      label: e.name,
      detail: e.state === "seen" ? "Seen" : undefined,
      buttons: [],
      ...(id
        ? {
            art: (x: number, y: number) =>
              addPortrait(this, id, x, y, 40, true),
          }
        : { icon: (e.icon && iconKey(e.icon)) || "" }),
    };
  }

  private entry(): GuideEntry | undefined {
    if (!this.open) return undefined;
    return this.open.entries[this.menu.cursor - 1];
  }

  private showDetail(): void {
    this.drawDetail();
    // Enter turns the card's page only where there is one to turn.
    if (this.open)
      this.hint.setText(
        footWords(
          `Arrows: move   ${this.more ? "Enter: more   " : ""}Backspace: back to the categories`,
        ),
      );
  }

  private drawDetail(): void {
    for (const o of this.detail.splice(0)) o.destroy();
    this.more = undefined;
    const d = this.describe();
    if (!d) return;
    const top = isHosted(this) ? 94 : 116;
    this.detail = detailPanel(this, top, LIST_BOTTOM, d);
    const e = this.entry();
    if (!e?.steps) return;
    const steps =
      e.state === "seen"
        ? [...e.steps, { text: LEARN_MORE, pics: [] }]
        : e.steps;
    const made = stepList(this, this.state, steps, top + 88, LIST_BOTTOM);
    this.detail.push(...made.objects);
    this.more = made.more;
  }

  private describe(): Detail | undefined {
    const e = this.entry();
    if (!e) {
      const cat = this.open ?? this.cats[this.menu.cursor];
      return (
        cat && { item: cat.icon, title: cat.name, about: "", body: cat.about }
      );
    }
    // Steps are drawn with their pictures in place of the body.
    const body = e.steps ? [] : [...(e.blurb ? [e.blurb, ""] : []), ...e.lines];
    if (e.state === "seen" && !e.steps) body.push("", LEARN_MORE);
    const id = e.portrait;
    return {
      title: e.name,
      about: "",
      body: body.join("\n"),
      ...(id
        ? {
            art: (x: number, y: number) =>
              addPortrait(this, id, x, y, 64, true),
          }
        : { item: e.icon }),
    };
  }

  private later(c: GuideCategory | undefined): void {
    this.time.delayedCall(0, () => this.show(c));
  }

  private show(c: GuideCategory | undefined): void {
    this.open = c;
    this.menu.cursor = 0;
    this.refresh();
  }

  private back(): void {
    if (this.open) this.show(undefined);
  }
}
