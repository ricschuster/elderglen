import { deviceWords } from "../core/keywords";
import { loadDeviceSettings } from "./storage";
import { hallMark } from "./hall-mark";
import { audio } from "../audio/engine";
import Phaser from "phaser";
import { fitIcon } from "./icon-fit";
import { KeyHelp } from "./keyhelp";
import type { MarkName } from "../core/marks";
import { markImage } from "./keyhelp";
import { heldForWords } from "./marks";
import { MENU_H, MENU_W, menuZoom } from "../core/view";
import { titleZoom } from "../core/titleview";
import { dragFirst, isDrag } from "../core/dragscroll";
import {
  button,
  COLOR,
  HOST_SHIFT,
  inset,
  INK,
  panel,
  STRIP_H,
  TEXT,
  type UiButton,
} from "./ui-kit";

/**
 * A backdrop rectangle centred on the menu box and bigger than any window, so
 * a dim or a block of taps covers the whole window and not only the box.
 */
export const WINDOW_FILL = 20000;

/** Registry key: how many menu windows are open over the farm. The farm dims itself while it is above 0. */
export const COVERS_KEY = "menuCovers";

/**
 * Count `window` as an open menu until it is destroyed (its scene stops or redraws): behind it the farm
 * dims and puts away its hint box and place tags (note 146 G3).
 */
export function coverWorld(window: Phaser.GameObjects.GameObject): void {
  const registry = window.scene.registry;
  const add = (n: number) =>
    registry.set(
      COVERS_KEY,
      ((registry.get(COVERS_KEY) as number | undefined) ?? 0) + n,
    );
  add(1);
  window.once(Phaser.GameObjects.Events.DESTROY, () => add(-1));
}

/**
 * A whole-window panel for a small screen that has no frame (shipping, report, the bed and the
 * like). It blocks taps behind it, like the panel `frame()` draws. Content stays inside the
 * 40 unit border.
 */
export function fullPanel(scene: Phaser.Scene): Phaser.GameObjects.Image {
  const back = panel(scene, 0, 0, 960, 540).setInteractive();
  coverWorld(back);
  return back;
}

/** Registry key for the UI size percent (live copy of the setting). */
export const UI_SIZE_KEY = "uiSize";
/** Registry key for the world zoom percent (live copy of the setting). */
export const WORLD_ZOOM_KEY = "worldZoom";

/**
 * Put the 960 by 540 menu box in the middle of the window, scaled by the UI
 * size and shrunk if the window is smaller than the box. A menu page stands a
 * little lower in it, under the tabs.
 */
export function centreView(scene: Phaser.Scene): void {
  const { width, height } = scene.scale.gameSize;
  const ui = (scene.registry.get(UI_SIZE_KEY) as number | undefined) ?? 100;
  const zoom = menuZoom(ui, width, height);
  scene.cameras.main
    .setSize(width, height)
    .setZoom(
      scene.scene.key === "title" ? titleZoom(zoom, width, height) : zoom,
    )
    .centerOn(MENU_W / 2, MENU_H / 2 - (isHosted(scene) ? HOST_SHIFT : 0));
}

/**
 * Every scene except the farm draws in a centred menu box. Hooked once at
 * start: it centres each scene after its `create` and again on a resize or a
 * wake. The farm lays out its own cameras.
 */
export function centreMenus(game: Phaser.Game, skip: string[]): void {
  game.events.once(Phaser.Core.Events.READY, () => {
    for (const scene of game.scene.getScenes(false)) {
      if (skip.includes(scene.scene.key)) continue;
      const apply = () => centreView(scene);
      const attach = () => {
        apply();
        scene.scale.off(Phaser.Scale.Events.RESIZE, apply);
        scene.scale.on(Phaser.Scale.Events.RESIZE, apply);
      };
      scene.events.on(Phaser.Scenes.Events.CREATE, attach);
      scene.events.on(Phaser.Scenes.Events.WAKE, apply);
      scene.events.on(Phaser.Scenes.Events.SHUTDOWN, () =>
        scene.scale.off(Phaser.Scale.Events.RESIZE, apply),
      );
      // The first scene can already be running when this hook is set.
      if (scene.sys.isActive()) attach();
    }
  });
}

export interface RowButton {
  text: string;
  run: () => void;
  enabled?: boolean;
  /** An on/off or choice switch: it ticks (`ui.toggle`) instead of clicking. */
  toggle?: boolean;
}

export interface Row {
  label: string;
  detail?: string;
  /**
   * A texture drawn at the left of the row, before the label. An empty string
   * leaves its place empty, so the labels of a list stay in line.
   */
  icon?: string;
  /** A small mark over the icon's corner: what the row does to the thing pictured. */
  badge?: MarkName | undefined;
  /** A picture drawn in place of `icon`, in a 40 unit square at (x, y). */
  art?: (x: number, y: number) => { destroy(): void }[];
  /** The village hall still needs it (note 148): the mark sits on the icon. */
  wanted?: boolean;
  /** A dim row is shown but cannot be acted on. */
  dim?: boolean;
  /** Greyed, though it still takes a press (to say why not). */
  faded?: boolean;
  /** What it costs (note 153): each part a number and its picture, after `detail`, the coin last. */
  price?: readonly { text: string; icon: string }[];
  /**
   * Pictures of its own (note 167): the row's left top, its size and whether the key cursor is on
   * it. They are drawn over the row, and a press on them is a press on the row.
   */
  draw?: (
    x: number,
    y: number,
    w: number,
    h: number,
    on: boolean,
  ) => { destroy(): void }[];
  buttons: RowButton[];
}

/**
 * Row height that keeps rows and their buttons at or above the 40 px touch
 * floor once the canvas is scaled down on a tablet (row box is this minus 4,
 * button box this minus 6).
 */
export const TOUCH_ROW_H = 52;

/**
 * The foot of every framed screen, in menu units: a list ends at `LIST_BOTTOM`, above the message line, the
 * key hint and the Close button. A menu page's rim starts at 500 too.
 */
export const LIST_BOTTOM = 446;
export const MESSAGE_Y = 454;
export const HINT_Y = 477;

/** `HINT_Y`, a little higher on a menu page, whose panel ends nearer to it. */
export function hintY(scene: Phaser.Scene): number {
  return HINT_Y - (isHosted(scene) ? 5 : 0);
}

/** A foot line's words for this device: by touch it names no keys. */
export const footWords = (text: string): string =>
  deviceWords(text, loadDeviceSettings().profile === "touch");

/**
 * The line of keys at the foot of a screen, as key caps (note 167). `at` moves it off the usual
 * place; `centre` makes `x` its middle.
 */
export function hintLine(
  scene: Phaser.Scene,
  text: string,
  at: { x?: number; y?: number; centre?: boolean; maxWidth?: number } = {},
): KeyHelp {
  return new KeyHelp(
    scene,
    at.x ?? (at.centre ? MENU_W / 2 : 48),
    at.y ?? hintY(scene),
    at,
  ).setText(text);
}

export interface MenuOptions {
  x: number;
  y: number;
  w: number;
  title: string;
  rowH?: number;
  /** The most rows shown at once (never past `LIST_BOTTOM`); the list scrolls to keep the cursor in view. */
  visible?: number;
  /** Called with the new cursor row whenever the cursor moves. */
  onCursor?: (row: number) => void;
  /** Called when a mouse comes over a row. The cursor stays where it is. */
  onHover?: (row: number) => void;
  /** When true, tapping a row only selects it; only a button press acts. */
  buttonsOnly?: boolean;
  /** Stands in for the first button when a row is tapped. */
  onRowClick?: (row: number, pointer: Phaser.Input.Pointer) => void;
  /** Keep `y` even above the frame title's line: the title stands at the left of this list. */
  highTitle?: boolean;
}

/** Width of a list's page arrows. */
const PAGE_W = 40;

/**
 * A titled list of rows, each with buttons. Works by touch (tap a row for its
 * first button, or tap any button) and by keyboard (move the cursor, press a
 * button by number). It is rebuilt from scratch by `setRows`, which is plenty
 * for lists this small.
 */
export class Menu {
  focused = false;
  cursor = 0;
  private rows: Row[] = [];
  private first = 0;
  private readonly objects: { destroy(): void }[] = [];
  private readonly title: Phaser.GameObjects.Text;
  private readonly rowH: number;
  private readonly visible: number;
  private drag = { y: 0, first: 0, on: false, moved: false };
  /** A touch tap waits for the finger to lift, so a drag can scroll instead. */
  private armed: (() => void) | undefined;

  private readonly opts: MenuOptions;

  constructor(
    private readonly scene: Phaser.Scene,
    given: MenuOptions,
  ) {
    // Lists stand inside the panel's 40 unit border (note 124 U4b): shift in from the edge, then narrow to fit.
    const x = Math.max(given.x, 44);
    // A column label stands clear below the frame title (which ends near y 76), unless hosted.
    const y =
      isHosted(scene) || given.highTitle ? given.y : Math.max(given.y, 82);
    this.opts = {
      ...given,
      x,
      y,
      w: Math.min(given.w - (x - given.x), 916 - x),
    };
    const opts = this.opts;
    this.rowH = opts.rowH ?? 44;
    const room = Math.floor((LIST_BOTTOM + 4 - (opts.y + 34)) / this.rowH);
    this.visible = Math.max(1, Math.min(opts.visible ?? 7, room));
    this.title = scene.add.text(opts.x, opts.y, opts.title, {
      ...TEXT.body,
      color: INK.gold,
    });
    const input = scene.input;
    input.on("pointerdown", this.onDown, this);
    input.on("pointermove", this.onMove, this);
    input.on("pointerup", this.onUp, this);
    input.on("wheel", this.onWheel, this);
    scene.events.once("shutdown", () => this.unhook());
  }

  private unhook(): void {
    const input = this.scene.input;
    input.off("pointerdown", this.onDown, this);
    input.off("pointermove", this.onMove, this);
    input.off("pointerup", this.onUp, this);
    input.off("wheel", this.onWheel, this);
  }

  private inList(p: Phaser.Input.Pointer): boolean {
    const w = this.scene.cameras.main.getWorldPoint(p.x, p.y);
    const { x, y, w: width } = this.opts;
    const top = y + 34;
    return (
      w.x >= x &&
      w.x <= x + width &&
      w.y >= top &&
      w.y <= top + this.visible * this.rowH
    );
  }

  private onDown(p: Phaser.Input.Pointer): void {
    this.drag = {
      y: p.y,
      first: this.first,
      on: this.inList(p) && this.rows.length > this.visible,
      moved: false,
    };
  }

  private onMove(p: Phaser.Input.Pointer): void {
    if (!p.isDown || !this.drag.on) return;
    const zoom = this.scene.cameras.main.zoom || 1;
    const dy = (p.y - this.drag.y) / zoom;
    if (!this.drag.moved && !isDrag(0, dy)) return;
    this.drag.moved = true;
    this.armed = undefined;
    const next = dragFirst(
      this.drag.first,
      dy,
      this.rowH,
      this.rows.length,
      this.visible,
    );
    if (next !== this.first) {
      this.first = next;
      this.draw();
    }
  }

  private onUp(p: Phaser.Input.Pointer): void {
    const act = this.armed;
    this.armed = undefined;
    // A finger held on a picture was reading its words, not choosing the row.
    if (act && !this.drag.moved && !heldForWords(p)) act();
    this.drag.moved = false;
  }

  private onWheel(
    p: Phaser.Input.Pointer,
    _o: unknown,
    _x: number,
    dy: number,
  ): void {
    if (this.rows.length <= this.visible || !this.inList(p)) return;
    this.first = Math.max(
      0,
      Math.min(this.rows.length - this.visible, this.first + (dy > 0 ? 1 : -1)),
    );
    this.draw();
  }

  /** Run a tap now for a mouse, or when the finger lifts for a touch. */
  private tap(p: Phaser.Input.Pointer, act: () => void): void {
    if (p.wasTouch) this.armed = act;
    else act();
  }

  get row(): Row | undefined {
    return this.rows[this.cursor];
  }

  /** Remove the menu and its rows from the screen. */
  destroy(): void {
    this.unhook();
    for (const o of this.objects) o.destroy();
    this.objects.length = 0;
    this.title.destroy();
  }

  setRows(rows: Row[]): void {
    // A list turned by hand, with the arrows or a finger, stays where it is: a sale put the other list back to its
    // start, and the next tap bought the wrong seeds (note 148, player n7).
    const seen =
      this.cursor >= this.first && this.cursor < this.first + this.visible;
    this.rows = rows;
    this.cursor = Math.min(this.cursor, Math.max(rows.length - 1, 0));
    if (seen) this.follow();
    this.first = Phaser.Math.Clamp(
      this.first,
      0,
      Math.max(0, rows.length - this.visible),
    );
    this.draw();
  }

  setTitle(text: string): void {
    this.title.setText(text);
  }

  setFocus(on: boolean): void {
    this.focused = on;
    this.draw();
  }

  move(step: number): void {
    if (this.rows.length === 0) return;
    const was = this.cursor;
    this.cursor = Phaser.Math.Clamp(
      this.cursor + step,
      0,
      this.rows.length - 1,
    );
    if (this.cursor !== was) audio.sfx("ui.move");
    this.opts.onCursor?.(this.cursor);
    this.follow();
    this.draw();
  }

  /** Scroll just far enough to keep the cursor row on screen. */
  private follow(): void {
    if (this.cursor < this.first) this.first = this.cursor;
    if (this.cursor >= this.first + this.visible)
      this.first = this.cursor - this.visible + 1;
    this.first = Math.max(
      0,
      Math.min(this.first, Math.max(0, this.rows.length - this.visible)),
    );
  }

  /** Press button `n` (from 0) of the row under the cursor. */
  press(n: number): void {
    const button = this.row?.buttons[n];
    if (button && button.enabled !== false && !this.row?.dim) {
      audio.sfx(button.toggle ? "ui.toggle" : "ui.click");
      button.run();
    }
  }

  private draw(): void {
    for (const o of this.objects) o.destroy();
    this.objects.length = 0;
    const { x, y, w } = this.opts;
    const top = y + 34;
    const shown = this.rows.slice(this.first, this.first + this.visible);
    shown.forEach((row, i) => {
      // Buttons are as wide as their longest text, so short ones leave room.
      const bwRaw = Math.max(
        52,
        ...row.buttons.map((b) => b.text.length * 8 + 18),
      );
      const bw = Math.ceil(bwRaw / 4) * 4;
      const index = this.first + i;
      const ry = top + i * this.rowH;
      const on = this.focused && index === this.cursor;
      const bg = inset(this.scene, x, ry, w, this.rowH - 4).setInteractive();
      // Tapping a row does its main action, so the whole row is the target.
      bg.on("pointerdown", (p: Phaser.Input.Pointer) =>
        this.tap(p, () => {
          this.cursor = index;
          this.opts.onCursor?.(index);
          this.draw();
          if (this.opts.onRowClick) this.opts.onRowClick(index, p);
          else if (!this.opts.buttonsOnly) this.press(0);
        }),
      );
      bg.on("pointerover", (p: Phaser.Input.Pointer) => {
        if (!p.wasTouch) this.opts.onHover?.(index);
      });
      this.objects.push(bg);
      // The cursor row wears a gold ring.
      if (on)
        this.objects.push(
          this.scene.add
            .rectangle(x, ry, w, this.rowH - 4, 0, 0)
            .setOrigin(0)
            .setStrokeStyle(4, COLOR.gold),
        );
      const alpha = row.dim || row.faded ? 0.45 : 1;
      // An icon takes a square at the left, at twice its 16 px.
      const iconW = row.icon === undefined && !row.art ? 0 : 40;
      if (row.art)
        this.objects.push(...row.art(x + 8, ry + this.rowH / 2 - 22));
      if (row.icon)
        this.objects.push(
          fitIcon(
            this.scene.add.image(x + 28, ry + this.rowH / 2 - 2, row.icon),
            row.icon,
            32,
          ).setAlpha(alpha),
        );
      if (row.badge)
        this.objects.push(
          markImage(
            this.scene,
            x + 40,
            ry + this.rowH / 2 + 8,
            row.badge,
            24,
          ).setAlpha(alpha),
        );
      if (row.wanted)
        this.objects.push(
          hallMark(this.scene, x + 8, ry + 6, 64).setVisible(true),
        );
      const label = this.scene.add
        .text(x + 12 + iconW, ry + this.rowH / 2 - 2, row.label, TEXT.body)
        .setOrigin(0, 0.5)
        .setAlpha(alpha);
      this.objects.push(label);
      if (row.detail || row.price) {
        const mid = ry + this.rowH / 2 - 2;
        let end = x + w - row.buttons.length * (bw + 4) - 12;
        for (const part of [...(row.price ?? [])].reverse()) {
          // The coin at twice its 11 pixels, an item at twice its 16.
          // No picture: the words say what it is (show tokens).
          const size =
            part.icon === "" ? 0 : part.icon === "mark-coin" ? 22 : 32;
          if (size > 0) {
            const image = this.scene.add.image(end - size / 2, mid, part.icon);
            this.objects.push(fitIcon(image, part.icon, size).setAlpha(alpha));
          }
          const words = this.scene.add
            .text(end - size - 6, mid, part.text, TEXT.body)
            .setOrigin(1, 0.5)
            .setAlpha(alpha);
          this.objects.push(words);
          end -= size + 6 + words.width + 16;
        }
        const detailX = end;
        const detail = this.scene.add
          .text(detailX, mid, row.detail ?? "", {
            ...TEXT.small,
            align: "right",
            // Wrap into the room between the label and the buttons, not over the label.
            wordWrap: {
              width: Math.max(
                120,
                detailX - (x + 12 + iconW + label.width) - 24,
              ),
            },
          })
          .setOrigin(1, 0.5)
          .setAlpha(alpha);
        this.objects.push(detail);
        // Beside an icon, a long name is narrowed rather than run under the words.
        const room = detailX - detail.width - (x + 12 + iconW) - 8;
        if (row.icon !== undefined && label.width > room)
          label.setScale(room / label.width, 1);
      }
      if (row.draw) this.objects.push(...row.draw(x, ry, w, this.rowH - 4, on));
      const bh = Math.floor((this.rowH - 6) / 4) * 4;
      row.buttons.forEach((b, n) => {
        const bx = x + w - (row.buttons.length - n) * (bw + 4) - 4;
        const usable = b.enabled !== false && !row.dim;
        const made: UiButton = button(
          this.scene,
          bx,
          ry + Math.round((this.rowH - 4 - bh) / 2),
          bw,
          bh,
          b.text,
          () => {
            if (this.drag.moved) return;
            this.cursor = index;
            this.opts.onCursor?.(index);
            b.run();
          },
          { disabled: !usable },
        );
        this.objects.push(made);
      });
    });
    if (this.rows.length > this.visible) {
      // On the title's line, so it never meets what stands under the list.
      // With arrows to turn the page: "1-5 of 19" alone did not say that the list moves (note 148, player m6).
      const arrows = w >= 240;
      const more = this.scene.add
        .text(
          x + w - (arrows ? 2 * PAGE_W + 12 : 0),
          y,
          `${this.first + 1}-${this.first + shown.length} of ${this.rows.length}`,
          TEXT.small,
        )
        .setOrigin(1, 0);
      this.objects.push(more);
      if (arrows) {
        this.pageButton(x + w - 2 * PAGE_W - 4, y - 8, -1);
        this.pageButton(x + w - PAGE_W, y - 8, 1);
      }
    }
  }

  /** An arrow that turns the list by a page; dull at the end of the list. */
  private pageButton(x: number, y: number, way: 1 | -1): void {
    const last = this.rows.length - this.visible;
    const usable = way < 0 ? this.first > 0 : this.first < last;
    const made = button(
      this.scene,
      x,
      y,
      PAGE_W,
      PAGE_W,
      "",
      () => {
        this.first = Phaser.Math.Clamp(
          this.first + way * this.visible,
          0,
          last,
        );
        this.draw();
      },
      { disabled: !usable },
    );
    const cx = x + PAGE_W / 2;
    const cy = y + PAGE_W / 2 - 1;
    const arrow = this.scene.add
      .graphics()
      .fillStyle(COLOR.ink, usable ? 1 : 0.35)
      .fillTriangle(
        cx - 8,
        cy - 4 * way,
        cx + 8,
        cy - 4 * way,
        cx,
        cy + 5 * way,
      );
    this.objects.push(made, arrow);
  }
}

/** True when the scene was launched as a tab of the in-game menu (note 49). */
export function isHosted(scene: Phaser.Scene): boolean {
  const data = scene.scene.settings.data as { menuHost?: boolean } | undefined;
  return data?.menuHost === true;
}

/**
 * Close a screen that was opened over the farm. A tab of the in-game menu also
 * closes the menu that hosts it. Resumes the paused farm.
 */
export function closeWindow(scene: Phaser.Scene): void {
  if (isHosted(scene)) scene.scene.stop("menu");
  scene.scene.stop();
  scene.scene.resume("farm");
}

/**
 * The panel and close button every screen shares. As a menu tab it
 * leaves the top strip to the tab bar, has no title or Close button of its
 * own, and lets the menu handle Esc.
 */
export function frame(
  scene: Phaser.Scene,
  title: string,
  onClose: () => void,
): {
  money: Phaser.GameObjects.Text;
  message: Phaser.GameObjects.Text;
  /** The Close button; a menu tab has none of its own. */
  close?: UiButton;
  /** The panel itself, which takes every press that no button takes. */
  back: Phaser.GameObjects.GameObject;
} {
  // The panel covers the whole box; it is also the interactive backdrop that
  // blocks clicks to the scene behind.
  const hosted = isHosted(scene);
  // Hosted, the menu's tab strip stands above the panel.
  const top = hosted ? STRIP_H - HOST_SHIFT : 0;
  const h = hosted ? MENU_H - STRIP_H : MENU_H;
  const back = panel(
    scene,
    0,
    top,
    MENU_W,
    h,
    "panel",
    !hosted,
  ).setInteractive();
  coverWorld(back);
  if (!hosted) scene.add.text(48, 44, title, TEXT.title);
  const money = scene.add
    .text(720, hosted ? 54 : 48, "", TEXT.body)
    .setOrigin(0, 0);
  // A menu page's key caps stand higher (`hintY`), so the line above them does too.
  const message = scene.add.text(
    48,
    MESSAGE_Y + hintY(scene) - HINT_Y,
    "",
    TEXT.body,
  );
  if (hosted) return { money, message, back };
  const close = button(scene, 808, 448, 96, 44, "Close", onClose);
  scene.input.keyboard?.on("keydown-ESC", onClose);
  return { money, message, close, back };
}
