import Phaser from "phaser";
import { ringProgress, valleyPercent } from "../core/completion";
import { BRIDGE_SCENE, scenePlayed } from "../core/storyscenes";
import type { CategoryProgress } from "../core/completion";
import type { GameState } from "../core/save";
import {
  closeWindow,
  frame,
  Menu,
  type Row,
  hintLine,
  isHosted,
} from "./panel";
import { STATE_KEY } from "./state";
import { TEXT, INK } from "./ui-kit";

/**
 * The collections page (note 39): the completion total at the top, a row per
 * category with its progress, and a tap on a category lists what is still
 * missing. Categories whose systems are not built show as locked. The farm is
 * paused behind it.
 */
export class CollectionsScene extends Phaser.Scene {
  private state!: GameState;
  private menu!: Menu;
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
    this.menu = new Menu(this, {
      x: 24,
      y: top + 32,
      w: 600,
      title: "Categories",
      visible: 6,
    });
    const kb = this.input.keyboard;
    kb?.on("keydown-UP", () => this.menu.move(-1));
    kb?.on("keydown-DOWN", () => this.menu.move(1));
    kb?.on("keydown-ENTER", () => this.menu.press(0));
    this.menu.setFocus(true);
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
        : "Arrows: move   Enter: open   Esc: close   The valley total drops when a new ring ships.",
    );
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
          { text: "Missing", run: () => this.show(c) },
          ...(c.id === "gallery"
            ? [{ text: "Shelf", run: () => this.openGallery() }]
            : []),
        ],
      })),
    );
  }

  /** The gallery shelf, read only, so missing pieces can be checked away from the library. */
  private openGallery(): void {
    this.scene.pause();
    this.scene.launch("gallery", { readOnly: true, back: "collections" });
  }

  private show(c: CategoryProgress | undefined): void {
    this.open = c;
    this.menu.cursor = 0;
    this.refresh();
  }

  private close(): void {
    closeWindow(this);
  }
}
