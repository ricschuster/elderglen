import Phaser from "phaser";
import guideText from "../content/guide-text.json";
import { itemTip } from "../core/itemtip";
import { ringProgress, valleyPercent } from "../core/completion";
import { BRIDGE_SCENE, scenePlayed } from "../core/storyscenes";
import type { CategoryProgress } from "../core/completion";
import type { GameState } from "../core/save";
import { CARD_KINDS, type CollectionCard } from "./collection-cards";
import { iconKey } from "./art";
import { hallMarkKey } from "./hall-mark";
import { linkRow, type LinkRow } from "./link-row";
import { CellGrid, detailPanel, DETAIL_W, DETAIL_X, GRID_X } from "./item-grid";
import { hearts, progressBar, tipOn } from "./marks";
import {
  closeWindow,
  frame,
  Menu,
  type Row,
  hintLine,
  isHosted,
  LIST_BOTTOM,
  footWords,
} from "./panel";
import { STATE_KEY } from "./state";
import { button, TEXT, INK } from "./ui-kit";
import type { CellLook } from "./ui-items";

const COLS = 8;
/** A grid cell's side. */
const CELL = 64;
/** The guide's line about an item says what it does. */
const ABOUT: Record<string, string> = guideText.items;
/** What is left to do with an item not yet collected, by category. */
/** A picture for each category's row. */
const CATEGORY_PIC: Record<string, (s: Phaser.Scene) => string> = {
  shipped: () => iconKey("parsnip") ?? "",
  bundles: (s) => hallMarkKey(s),
  gallery: () => iconKey("gem-mid-a") ?? "",
  slayer: () => "damage",
  friends: () => "ui-heart-full",
  skills: () => "skill-farming",
  elderfruit: () => iconKey("elderfruit") ?? "",
  cooking: () => iconKey("fried-egg") ?? "",
  crafting: () => iconKey("chest") ?? "",
  fish: () => "fish",
};
const NOT_YET: Record<string, string> = {
  shipped: "Not shipped yet.",
  crafting: "Not made yet.",
  fish: "Not caught yet.",
  cooking: "Not cooked yet.",
  gallery: "Not given to the gallery yet.",
};

/**
 * The collections page (note 39): the completion total as a bar at the top, a row per
 * category with its bar. Opening a category shows cells (note 167): items found in colour
 * and the rest dark (note 146 G4), bundles by their mark, creatures, faces and skills.
 * The farm is paused behind it.
 */
export class CollectionsScene extends Phaser.Scene {
  private state!: GameState;
  private menu: Menu | undefined;
  private grid: CellGrid | undefined;
  /** The grid's heading, Back button and detail panel. */
  private heading: { destroy(): void }[] = [];
  private detail: { destroy(): void }[] = [];
  private listY = 0;
  /** The screens with no tab of their own, beside the total. */
  private links!: LinkRow;
  private top!: ReturnType<typeof progressBar>;
  private note!: ReturnType<typeof hintLine>;
  /** The category whose missing list is open, or undefined for the overview. */
  private open: CategoryProgress | undefined;

  constructor() {
    super("collections");
  }

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.open = undefined;
    this.menu = undefined;
    this.grid = undefined;
    this.heading = [];
    this.detail = [];
  }

  create(): void {
    frame(this, "Collections", () => this.close());
    // On its own the screen has a title first; as a menu tab it has none.
    const top = isHosted(this) ? 58 : 80;
    const name = this.add.text(48, top, ringProgress(this.state)[0]!.name, {
      ...TEXT.body,
      color: INK.gold,
    });
    this.top = progressBar(this, 64 + name.width, top, 200, 0, 100, {
      label: "100%",
    });
    tipOn(this.top.objects[0]!, () => {
      const rings = ringProgress(this.state);
      return `${rings[0]!.percent} of 100. Valley total ${valleyPercent(rings)}%`;
    });
    this.links = linkRow(
      this,
      // Left of the list's scroll arrows below.
      430,
      top - 8,
      394,
      [
        { text: "Rings", run: () => this.go("equipment") },
        { text: "Achievements", run: () => this.go("achievements") },
        { text: "Requests", run: () => this.go("requests", { list: true }) },
      ],
      36,
    );
    this.note = hintLine(this, "");
    this.listY = top + 32;
    const kb = this.input.keyboard;
    // Up off the first category reaches the links; down leaves them.
    kb?.on("keydown-LEFT", () =>
      this.links.active ? this.links.move(-1) : this.grid?.move(-1, 0),
    );
    kb?.on("keydown-RIGHT", () =>
      this.links.active ? this.links.move(1) : this.grid?.move(1, 0),
    );
    kb?.on("keydown-UP", () => {
      if (this.grid) this.grid.move(0, -1);
      else if (this.menu?.cursor === 0) this.links.enter();
      else this.menu?.move(-1);
    });
    kb?.on("keydown-DOWN", () => {
      if (this.links.active) this.links.leave();
      else if (this.grid) this.grid.move(0, 1);
      else this.menu?.move(1);
    });
    kb?.on("keydown-ENTER", () => {
      if (this.links.active) this.links.press();
      else if (this.grid) this.show(undefined);
      else this.menu?.press(0);
    });
    this.refresh();
  }

  private refresh(): void {
    const rings = ringProgress(this.state);
    const ring = rings[0]!;
    this.top.set(ring.percent, 100);
    // The label was made for "100%": say the number itself.
    (this.top.objects[2] as Phaser.GameObjects.Text).setText(
      `${ring.percent}%`,
    );
    this.note.setText(
      // Once the bridge scene has played, the tracker says so (note 63). Not in the percent.
      scenePlayed(this.state, BRIDGE_SCENE)
        ? "The road to Evenglade is open."
        : footWords("Arrows: move   Enter: open   Esc: close"),
    );
    if (this.open) return this.showGrid(this.open);
    this.grid?.destroy();
    this.grid = undefined;
    for (const o of [...this.heading.splice(0), ...this.detail.splice(0)])
      o.destroy();
    if (!this.menu) {
      this.menu = new Menu(this, {
        x: 24,
        y: this.listY,
        w: 912,
        title: "Categories",
        visible: 6,
      });
      this.menu.setFocus(true);
    }
    this.menu.setRows(
      ring.categories.map((c): Row => {
        // Friends do not count yet, but their faces can be looked at.
        const shut = c.locked && !CARD_KINDS[c.id];
        return {
          label: c.name,
          ...(CATEGORY_PIC[c.id] ? { icon: CATEGORY_PIC[c.id]!(this) } : {}),
          dim: shut,
          faded: c.locked,
          draw: (x, y, _w, h) => this.rowBar(c, x + 300, y + h / 2),
          buttons: [
            {
              text: "Show",
              // After this event: a grid destroys the list that sent it.
              run: () => this.time.delayedCall(0, () => this.show(c)),
            },
            ...(c.id === "gallery"
              ? [{ text: "Shelf", run: () => this.openGallery() }]
              : []),
          ],
        };
      }),
    );
  }

  /** A category's bar in its row, with done of total. */
  private rowBar(
    c: CategoryProgress,
    x: number,
    mid: number,
  ): { destroy(): void }[] {
    const bar = progressBar(this, x, mid - 10, 320, c.done, c.total || 1, {
      label: c.locked ? "Locked" : `${c.done} / ${c.total}`,
    });
    tipOn(
      bar.objects[0]!,
      c.locked
        ? "Does not count toward the total yet."
        : `${Math.floor(c.progress * 100)}%, worth ${c.weight} of 100`,
    );
    return bar.objects;
  }

  /** A category as cells, with the picked one beside them. */
  private showGrid(c: CategoryProgress): void {
    const entries = c.entries;
    const cards = entries ? [] : (CARD_KINDS[c.id]?.(this, this.state) ?? []);
    this.menu?.destroy();
    this.menu = undefined;
    this.note.setText(footWords("Arrows: move   Enter: back   Esc: close"));
    const y = this.listY + 36;
    const count = c.locked ? "" : `  ${c.done}/${c.total}`;
    this.heading = [
      this.add.text(48, this.listY + 6, `${c.name}${count}`, {
        ...TEXT.body,
        color: INK.ink,
      }),
      button(this, 444, this.listY - 4, 112, 36, "Back", () =>
        // After this event: going back destroys the button.
        this.time.delayedCall(0, () => this.show(undefined)),
      ),
    ];
    // The skills and the elderfruit are few: a small bar under each cell too.
    if (c.id === "skills" || c.id === "elderfruit")
      cards.forEach((card, i) => {
        if (card.bar)
          this.heading.push(
            ...progressBar(
              this,
              GRID_X + i * CELL + 4,
              y + CELL + 4,
              CELL - 8,
              card.bar.value,
              card.bar.max,
              { h: 16 },
            ).objects,
          );
      });
    this.grid = new CellGrid(this, {
      y,
      cols: COLS,
      bottom: LIST_BOTTOM,
      cells: (): CellLook[] =>
        entries
          ? entries.map((e) => ({
              item: e.item,
              hidden: !e.done,
              short: e.done ? e.name : "?",
            }))
          : cards.map((card) => ({
              dimmed: card.faded === true,
              art: (x, at) => card.art(x, at, 48),
            })),
      onShow: () => {
        for (const o of this.detail.splice(0)) o.destroy();
        const at = this.grid?.shown ?? 0;
        const e = entries?.[at];
        if (e)
          this.detail = detailPanel(this, y, LIST_BOTTOM, {
            item: e.item,
            title: e.name,
            hidden: !e.done,
            about: e.done
              ? (ABOUT[e.item] ?? itemTip(e.item).text)
              : (NOT_YET[c.id] ?? "Not found yet."),
          });
        const card = cards[at];
        if (card) this.detail = this.cardDetail(y, card);
      },
    });
    this.grid.draw();
  }

  /** The panel about a card: its picture big, one line, and a bar or hearts. */
  private cardDetail(y: number, card: CollectionCard): { destroy(): void }[] {
    const parts = detailPanel(this, y, LIST_BOTTOM, {
      title: card.name,
      about: card.about,
      art: (x, at) => [card.art(x + 32, at + 32, 56)],
    });
    const x = DETAIL_X + 16;
    if (card.bar)
      parts.push(
        ...progressBar(
          this,
          x,
          y + 128,
          DETAIL_W - 32,
          card.bar.value,
          card.bar.max,
        ).objects,
      );
    if (card.hearts)
      parts.push(
        ...hearts(this, x, y + 124, card.hearts.filled, card.hearts.total, {
          unit: 3,
          slots: 10,
        }).objects,
      );
    return parts;
  }

  /** The gallery shelf, read only, so missing pieces can be checked away from the library. */
  private openGallery(): void {
    this.scene.pause();
    this.scene.launch("gallery", { readOnly: true, back: "collections" });
    // The menu puts its tab above every scene, so the shelf opened unseen behind it (owner, 2027-01-01).
    this.scene.bringToTop("gallery");
  }

  /** Leave the menu for another screen; the farm stays paused behind it. */
  private go(key: string, data?: object): void {
    if (isHosted(this)) this.scene.stop("menu");
    this.scene.stop();
    this.scene.launch(key, data);
  }

  private show(c: CategoryProgress | undefined): void {
    this.links.leave();
    this.open = c;
    if (this.menu) this.menu.cursor = 0;
    this.refresh();
  }

  private close(): void {
    closeWindow(this);
  }
}
