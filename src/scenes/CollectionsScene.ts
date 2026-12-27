import Phaser from "phaser";
import guideText from "../content/guide-text.json";
import { itemTip } from "../core/itemtip";
import { ringProgress, valleyPercent } from "../core/completion";
import { BRIDGE_SCENE, scenePlayed } from "../core/storyscenes";
import type { CategoryProgress } from "../core/completion";
import type { GameState } from "../core/save";
import { CellGrid, detailPanel } from "./item-grid";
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
/** The guide's line about an item says what it does. */
const ABOUT: Record<string, string> = guideText.items;
/** What is left to do with an item not yet collected, by category. */
const NOT_YET: Record<string, string> = {
  shipped: "Not shipped yet.",
  crafting: "Not made yet.",
  fish: "Not caught yet.",
  cooking: "Not cooked yet.",
  gallery: "Not given to the gallery yet.",
};

/**
 * The collections page (note 39): the completion total at the top, a row per
 * category with its progress. Opening a category of items shows them as cells
 * (found in colour, the rest dark, note 146 G4); the others list what is still
 * missing. Categories whose systems are not built show as locked. The farm is
 * paused behind it.
 */
export class CollectionsScene extends Phaser.Scene {
  private state!: GameState;
  private menu: Menu | undefined;
  private grid: CellGrid | undefined;
  /** The grid's heading, Back button and detail panel. */
  private heading: { destroy(): void }[] = [];
  private detail: { destroy(): void }[] = [];
  private listY = 0;
  private top!: Phaser.GameObjects.Text;
  private note!: Phaser.GameObjects.Text;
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
    this.top = this.add.text(48, top, "", {
      ...TEXT.body,
      color: INK.gold,
    });
    this.note = hintLine(this, "");
    this.listY = top + 32;
    const kb = this.input.keyboard;
    kb?.on("keydown-LEFT", () => this.grid?.move(-1, 0));
    kb?.on("keydown-RIGHT", () => this.grid?.move(1, 0));
    kb?.on("keydown-UP", () =>
      this.grid ? this.grid.move(0, -1) : this.menu?.move(-1),
    );
    kb?.on("keydown-DOWN", () =>
      this.grid ? this.grid.move(0, 1) : this.menu?.move(1),
    );
    kb?.on("keydown-ENTER", () =>
      this.grid ? this.show(undefined) : this.menu?.press(0),
    );
    this.refresh();
  }

  private refresh(): void {
    const rings = ringProgress(this.state);
    const ring = rings[0]!;
    this.top.setText(
      `${ring.name} ${ring.percent}%   Valley total ${valleyPercent(rings)}%`,
    );
    this.note.setText(
      // Once the bridge scene has played, the tracker says so (note 63). Not in the percent.
      scenePlayed(this.state, BRIDGE_SCENE)
        ? "The road to Evenglade is open."
        : footWords(
            "Arrows: move   Enter: open   Esc: close   The valley total drops when a new ring ships.",
          ),
    );
    if (this.open?.entries) return this.showGrid(this.open);
    this.grid?.destroy();
    this.grid = undefined;
    for (const o of [...this.heading.splice(0), ...this.detail.splice(0)])
      o.destroy();
    if (!this.menu) {
      this.menu = new Menu(this, {
        x: 24,
        y: this.listY,
        w: 600,
        title: "Categories",
        visible: 6,
      });
      this.menu.setFocus(true);
    }
    if (this.open) {
      const c = this.open;
      const rows: Row[] = [
        {
          label: `Back to the categories`,
          buttons: [{ text: "Back", run: () => this.show(undefined) }],
        },
        ...c.missing.map((m) => ({
          label: m,
          dim: true,
          buttons: [],
        })),
      ];
      if (c.missing.length === 0)
        rows.push({
          label: c.locked ? "Not available yet." : "Nothing missing.",
          dim: true,
          buttons: [],
        });
      this.menu.setRows(rows);
      return;
    }
    this.menu.setRows(
      ring.categories.map((c) => ({
        label: `${c.name} (${c.weight})`,
        detail: c.locked
          ? "Locked"
          : `${c.done}/${c.total}  ${Math.floor(c.progress * 100)}%`,
        dim: c.locked,
        buttons: [
          {
            text: c.entries ? "Show" : "Missing",
            // After this event: a grid destroys the list that sent it.
            run: () => this.time.delayedCall(0, () => this.show(c)),
          },
          ...(c.id === "gallery"
            ? [{ text: "Shelf", run: () => this.openGallery() }]
            : []),
        ],
      })),
    );
  }

  /** A category of items as cells, with the picked one beside them. */
  private showGrid(c: CategoryProgress): void {
    const entries = c.entries ?? [];
    this.menu?.destroy();
    this.menu = undefined;
    this.note.setText(footWords("Arrows: move   Enter: back   Esc: close"));
    const y = this.listY + 36;
    this.heading = [
      this.add.text(48, this.listY + 6, `${c.name}  ${c.done}/${c.total}`, {
        ...TEXT.body,
        color: INK.ink,
      }),
      button(this, 444, this.listY - 4, 112, 36, "Back", () =>
        // After this event: going back destroys the button.
        this.time.delayedCall(0, () => this.show(undefined)),
      ),
    ];
    this.grid = new CellGrid(this, {
      y,
      cols: COLS,
      bottom: LIST_BOTTOM,
      cells: (): CellLook[] =>
        entries.map((e) => ({
          item: e.item,
          hidden: !e.done,
          short: e.done ? e.name : "?",
        })),
      onShow: () => {
        for (const o of this.detail.splice(0)) o.destroy();
        const e = entries[this.grid?.shown ?? 0];
        if (!e) return;
        this.detail = detailPanel(this, y, LIST_BOTTOM, {
          item: e.item,
          title: e.name,
          hidden: !e.done,
          about: e.done
            ? (ABOUT[e.item] ?? itemTip(e.item).text)
            : (NOT_YET[c.id] ?? "Not found yet."),
        });
      },
    });
    this.grid.draw();
  }

  /** The gallery shelf, read only, so missing pieces can be checked away from the library. */
  private openGallery(): void {
    this.scene.pause();
    this.scene.launch("gallery", { readOnly: true, back: "collections" });
  }

  private show(c: CategoryProgress | undefined): void {
    this.open = c;
    if (this.menu) this.menu.cursor = 0;
    this.refresh();
  }

  private close(): void {
    closeWindow(this);
  }
}
