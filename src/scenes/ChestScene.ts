import { audio } from "../audio/engine";
import Phaser from "phaser";
import { CHEST_COLOURS } from "../core/chestdefs";
import { chestById, type PlacedChest } from "../core/chests";
import { campChestContents } from "../core/camp";
import { Inventory } from "../core/inventory";
import { itemById } from "../core/items";
import { reasonText } from "../core/tools";
import type { FarmScene } from "./FarmScene";
import { updateChestLids } from "./chest-lids";
import {
  TOUCH_CELL,
  clampRowOffset,
  SWIPE_START_PX,
  swipeRowOffset,
  inWindow,
  pressActions,
  visibleRows,
} from "../core/chestmenu";
import { chestTip, itemTip } from "../core/itemtip";
import { orderById } from "../core/orders";
import { QUALITY_TINT, splitQuality } from "../core/quality";
import type { GameState } from "../core/save";
import { CanBar } from "./can-bar";
import { canFraction, canWaterLine } from "../core/canwater";
import { fitIcon } from "./icon-fit";
import { gradedIconKey } from "./art";
import { footWords, frame, hintLine } from "./panel";
import { closeWhenDone, dispatch, followGuest } from "./guestlive";
import type { Intent } from "../core/protocol";
import { STATE_KEY } from "./state";
import { Tooltip } from "./tooltip";
import { helpCard } from "./help-card";
import { hallMark } from "./hall-mark";
import { hallLine, hallWants } from "../core/hallwants";
import {
  button,
  COLOR,
  slot,
  tipBox,
  TEXT,
  INK,
  type UiButton,
  type UiSlot,
} from "./ui-kit";

type Side = "chest" | "pack";

const COLS = 12;
const LEFT = 48;
const TOP = 80;
const BOTTOM = 470;
/** The slot picture's size: 16 art pixels at 3 units, the smaller layout's scale (note 124). */
const SLOT_UNIT = 3;
const SLOT = 16 * SLOT_UNIT;
const GAP = 4;
const PITCH = SLOT + GAP;
const LONG_PRESS_MS = 450;
const LABEL = 22;

interface Cell {
  box: UiSlot;
  icon: Phaser.GameObjects.Image;
  count: Phaser.GameObjects.Text;
  can: CanBar;
  mark: Phaser.GameObjects.Image;
}

/**
 * A chest's contents (note 34, as Stardew shows it): the chest's slots above,
 * the backpack's below. Tap a stack then a slot, or drag it, to move it across
 * (a different item swaps); Split moves half. Add to existing stacks tops up what the
 * chest already holds, Organize tidies the chest. Space sends the stack under the
 * cursor to the other side. The farm is paused behind this screen.
 */
export class ChestScene extends Phaser.Scene {
  private state!: GameState;
  private chest!: PlacedChest;
  private note!: Phaser.GameObjects.Text;
  private tooltip!: Tooltip;
  private card: Phaser.GameObjects.GameObject[] = [];
  private cells: Record<Side, Cell[]> = { chest: [], pack: [] };
  private selected: { side: Side; slot: number } | undefined;
  private cursor: { side: Side; slot: number } = { side: "chest", slot: 0 };
  private splitting = false;
  private splitLabel: UiButton | undefined;
  private press: { side: Side; slot: number; x: number; y: number } | undefined;
  private dragging: { side: Side; slot: number } | undefined;
  private dragIcon!: Phaser.GameObjects.Image;
  /** Chest rows on screen, the first one shown, and where each grid starts. */
  private shown = 1;
  private offset = 0;
  private chestTop = 0;
  private menu: { destroy(): void }[] = [];
  /** A touch on the chest grid that may become a vertical swipe. */
  private swipe: { y: number; offset: number; active: boolean } | undefined;
  private pressTimer: Phaser.Time.TimerEvent | undefined;
  private chestName = "Chest";
  /** Set for the mine camp chest: a take-only screen over a stand-in chest (note 22). */
  private camp: number | undefined;
  private found: string | undefined;

  constructor() {
    super("chest");
  }

  init(data: { mapId?: string; x?: number; y?: number; camp?: number }): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.camp = data.camp;
    this.found = undefined;
    if (data.camp !== undefined) {
      const items = new Inventory(1, 1);
      const gift = campChestContents(this.state, data.camp);
      if (gift) items.add(gift, 1);
      this.chest = { map: "", x: 0, y: 0, id: "big-chest", items };
    } else {
      const c = this.state.chests.get(
        data.mapId ?? "",
        data.x ?? 0,
        data.y ?? 0,
      );
      if (!c) throw new Error("no chest there");
      this.chest = c;
    }
    this.cells = { chest: [], pack: [] };
    this.selected = undefined;
    this.cursor = { side: "chest", slot: 0 };
    this.splitting = false;
    this.press = undefined;
    this.dragging = undefined;
    this.offset = 0;
    this.menu = [];
    this.pressTimer = undefined;
  }

  private inv(side: Side): Inventory {
    return side === "chest" ? this.chest.items : this.state.inventory;
  }

  create(): void {
    followGuest(
      this,
      () => this.refresh(),
      (t) => this.say(t),
    );
    closeWhenDone(this);
    const bound = this.chest.order ? orderById(this.chest.order) : undefined;
    const name =
      this.camp !== undefined
        ? "Camp Chest"
        : bound
          ? `${bound.title} chest${this.chest.closed ? " (ended)" : ""}`
          : (chestById(this.chest.id)?.name ?? "Chest");
    const { message } = frame(this, name, () => this.close());
    this.note = message;
    // The hint line owns the bottom; the notes stand on the title line, clear of the border.
    message.setPosition(300, 48);
    this.tooltip = new Tooltip(this);

    this.chestName = name;
    const pitch = PITCH;
    const cell = SLOT;
    const chestRows = Math.ceil(this.chest.items.size / COLS);
    const packRows = Math.ceil(this.state.inventory.size / COLS);
    // Cells never shrink below a finger; a big chest scrolls instead.
    this.shown = visibleRows(
      chestRows,
      packRows,
      BOTTOM - TOP - 2 * LABEL - 16,
      pitch,
    );
    let y = TOP;
    for (const side of ["chest", "pack"] as const) {
      const title = this.add.text(
        LEFT,
        y,
        side === "chest" ? name : "Backpack",
        { ...TEXT.body, color: INK.inkSoft },
      );
      if (side === "chest") this.chestTitleTip(title);
      y += LABEL;
      if (side === "chest") this.chestTop = y;
      this.grid(side, y, pitch, cell);
      const rowsHere = side === "chest" ? this.shown : packRows;
      y += rowsHere * pitch + 8;
    }

    if (this.camp === undefined) this.colourBar(TOP);
    this.input.mouse?.disableContextMenu();

    const bx = LEFT + COLS * pitch + 16;
    if (chestRows > this.shown) {
      this.button(bx, TOP + LABEL + 156, "Scroll up", () => this.scroll(-1));
      this.button(bx, TOP + LABEL + 208, "Scroll down", () => this.scroll(1));
      this.input.on(
        "wheel",
        (_p: unknown, _o: unknown, _dx: number, dy: number) =>
          this.scroll(dy > 0 ? 1 : -1),
      );
    }
    if (this.camp === undefined) {
      this.button(bx, TOP + LABEL, "Add to stacks", () => this.fill());
      this.button(bx, TOP + LABEL + 52, "Organize", () => this.sort());
    }
    if (this.camp === undefined)
      this.splitLabel = this.button(bx, TOP + LABEL + 104, "Split", () => {
        this.splitting = !this.splitting;
        this.say("");
        this.refresh();
      });
    else {
      this.say(
        this.chest.items.slot(0)
          ? footWords("Tap the gift to take it.")
          : "The chest is empty.",
      );
    }

    this.dragIcon = this.add
      .image(0, 0, "__DEFAULT")
      .setDisplaySize(cell - 6, cell - 6)
      .setAlpha(0.8)
      .setDepth(100)
      .setVisible(false);
    this.input.on("pointermove", (p: Phaser.Input.Pointer) => this.move(p));
    this.layoutChest();
    this.input.on("pointerup", (p: Phaser.Input.Pointer) => this.up(p));

    // The keys as caps; how to drag, split and hold is on the help card.
    hintLine(this, "Space: send all  Tab: other grid  H: help  Esc: close", {
      x: LEFT,
      y: 476,
    });
    this.card = [];
    button(this, 660, 462, 104, 40, "Help", () => this.toggleHelp());
    this.input.keyboard?.on("keydown-H", () => this.toggleHelp());
    const kb = this.input.keyboard;
    kb?.on("keydown-LEFT", () => this.step(-1, 0));
    kb?.on("keydown-RIGHT", () => this.step(1, 0));
    kb?.on("keydown-UP", () => this.step(0, -1));
    kb?.on("keydown-DOWN", () => this.step(0, 1));
    kb?.on("keydown-TAB", (e: KeyboardEvent) => {
      e.preventDefault();
      this.cursor = {
        side: this.cursor.side === "chest" ? "pack" : "chest",
        slot: 0,
      };
      this.refresh();
    });
    kb?.on("keydown-ENTER", () => this.tap(this.cursor.side, this.cursor.slot));
    kb?.on("keydown-SPACE", () =>
      this.send(this.cursor.side, this.cursor.slot),
    );
    this.refresh();
  }

  /** The colour bar: the original, then 20 colours, on the chest's title line. Free to change. */
  private colourBar(y: number): void {
    const size = 16;
    const x0 = LEFT + 300;
    const swatches: Phaser.GameObjects.Rectangle[] = [];
    const mark = () =>
      swatches.forEach((r, n) =>
        r.setStrokeStyle(
          (this.chest.colour ?? 0) === n ? 3 : 1,
          (this.chest.colour ?? 0) === n ? COLOR.gold : COLOR.ink,
          (this.chest.colour ?? 0) === n ? 1 : 0.5,
        ),
      );
    for (let n = 0; n <= CHEST_COLOURS.length; n++) {
      const r = this.add
        .rectangle(
          x0 + n * (size + 4),
          y + 1,
          size,
          size,
          n === 0 ? 0x8a5a2a : CHEST_COLOURS[n - 1]!,
        )
        .setOrigin(0)
        .setInteractive({ useHandCursor: true })
        .on("pointerdown", () => {
          this.act({ kind: "chest-colour", colour: n });
          mark();
        });
      swatches.push(r);
    }
    mark();
  }

  private grid(side: Side, top: number, pitch: number, cell: number): void {
    const inv = this.inv(side);
    for (let i = 0; i < inv.size; i++) {
      const x = LEFT + (i % COLS) * pitch;
      const y = top + Math.floor(i / COLS) * pitch;
      const box = slot(this, x, y, "empty", SLOT_UNIT);
      box.hit.on("pointerdown", (p: Phaser.Input.Pointer) =>
        this.down(side, i, p),
      );
      this.tooltip.attach(
        box.hit,
        () => {
          const id = inv.slot(i)?.id;
          if (!id) return undefined;
          const base = splitQuality(id).base;
          const tiers = this.state.toolTiers as Record<string, number>;
          return itemTip(
            id,
            base.startsWith("tool:") ? (tiers[base.slice(5)] ?? 0) : 0,
            base === "tool:can"
              ? canWaterLine(this.state)
              : hallLine(this.state, id),
            this.state.day.clock.day,
          );
        },
        () => ({ w: 960, h: 540 }),
        false,
      );
      const icon = this.add
        .image(x + cell / 2, y + cell / 2 - 2, "__DEFAULT")
        .setDisplaySize(cell - 8, cell - 8)
        .setVisible(false);
      const count = this.add
        .text(x + cell - 3, y + cell - 2, "", {
          ...TEXT.body,
          color: INK.ink,
        })
        .setOrigin(1, 1);
      const mark = hallMark(this, x, y, cell);
      this.cells[side].push({ box, icon, count, can: new CanBar(this), mark });
    }
  }

  private button(
    x: number,
    y: number,
    label: string,
    run: () => void,
  ): UiButton {
    return button(this, x, y, 148, 44, label, run);
  }

  /** Open or close the card with the ways to move things. */
  private toggleHelp(): void {
    if (this.card.length > 0) {
      for (const o of this.card.splice(0)) o.destroy();
      return;
    }
    this.card = helpCard(
      this,
      [
        "Tap a stack, then a slot. Or drag it there.",
        "Hold a stack, or right-click it: send one.",
        "With Shift: send half.",
        "Space: send all. Tab: the other grid.",
      ].map(footWords),
      960,
      540,
      () => this.toggleHelp(),
    );
  }

  private say(text: string): void {
    this.note.setText(text);
  }

  private step(dx: number, dy: number): void {
    const { side, slot } = this.cursor;
    const size = this.inv(side).size;
    if (dy !== 0) {
      const next = slot + dy * COLS;
      if (next >= 0 && next < size) this.cursor = { side, slot: next };
      else {
        // Off the end of one grid onto the other, in the same column.
        const col = slot % COLS;
        if (side === "chest" && dy > 0)
          this.cursor = { side: "pack", slot: col };
        else if (side === "pack" && dy < 0) {
          const last = this.chest.items.size - 1;
          this.cursor = {
            side: "chest",
            slot: Math.min(last, Math.floor(last / COLS) * COLS + col),
          };
        }
      }
    } else {
      const next = slot + dx;
      if (next >= 0 && next < size) this.cursor = { side, slot: next };
    }
    if (this.cursor.side === "chest") this.showSlot(this.cursor.slot);
    this.refresh();
  }

  /** Scroll the chest grid so a slot's row is on screen. */
  private showSlot(slot: number): void {
    const row = Math.floor(slot / COLS);
    if (row < this.offset) this.offset = row;
    else if (row >= this.offset + this.shown)
      this.offset = row - this.shown + 1;
    this.layoutChest();
  }

  private scroll(dir: number): void {
    this.offset = clampRowOffset(
      this.offset + dir,
      Math.ceil(this.chest.items.size / COLS),
      this.shown,
    );
    this.layoutChest();
    this.refresh();
  }

  /** Place the chest's cells for the current scroll; rows outside the window hide. */
  private layoutChest(): void {
    this.cells.chest.forEach((c, i) => {
      const on = inWindow(i, COLS, this.offset, this.shown);
      const x = LEFT + (i % COLS) * PITCH;
      const y = this.chestTop + (Math.floor(i / COLS) - this.offset) * PITCH;
      c.box.move(x, y, SLOT_UNIT);
      c.box.setVisible(on);
      c.icon.setPosition(x + SLOT / 2, y + SLOT / 2 - 2);
      c.count.setPosition(x + SLOT - 3, y + SLOT - 2);
      if (!on) {
        c.icon.setVisible(false);
        c.count.setVisible(false);
        c.mark.setVisible(false);
      }
    });
  }

  /** Hover or long-press on the chest's title: what it holds and is worth. */
  private chestTitleTip(title: Phaser.GameObjects.Text): void {
    title.setInteractive();
    const tip = new Tooltip(this);
    const open = () => {
      const b = title.getBounds();
      tip.show(
        chestTip(this.chestName, this.chest.items.save()),
        { x: b.x, y: b.y, w: b.width, h: b.height },
        { w: 960, h: 540 },
      );
    };
    let timer: Phaser.Time.TimerEvent | undefined;
    const close = () => {
      timer?.remove();
      timer = undefined;
      tip.hide();
    };
    title.on("pointerover", (p: Phaser.Input.Pointer) => {
      if (!p.wasTouch) open();
    });
    title.on("pointerout", close);
    title.on("pointerdown", (p: Phaser.Input.Pointer) => {
      if (p.wasTouch) timer = this.time.delayedCall(LONG_PRESS_MS, open);
    });
    title.on("pointerup", close);
    title.on("pointerupoutside", close);
  }

  /** The touch long-press menu: send one, half or all, as right-click does. */
  private openMenu(side: Side, slot: number, px: number, py: number): void {
    this.closeMenu();
    const stack = this.inv(side).slot(slot);
    if (!stack) return;
    const acts = pressActions(stack.count);
    const w = 180;
    const h = acts.length * (TOUCH_CELL + 4) + 8;
    const x = Math.max(4, Math.min(960 - w - 4, px - w / 2));
    const y = Math.max(4, Math.min(540 - h - 4, py - h - 10));
    const add = <T extends { destroy(): void }>(o: T): T => {
      this.menu.push(o);
      return o;
    };
    add(
      this.add
        .zone(0, 0, 960, 540)
        .setOrigin(0)
        .setInteractive()
        .on("pointerdown", () => this.closeMenu()),
    );
    add(tipBox(this, x, y, w, h));
    acts.forEach((a, n) => {
      const by = y + 6 + n * (TOUCH_CELL + 4);
      add(
        button(this, x + 6, by, w - 12, TOUCH_CELL, a.label, () => {
          this.closeMenu();
          this.sendSome(side, slot, a.most);
        }),
      );
    });
  }

  private closeMenu(): void {
    for (const o of this.menu) o.destroy();
    this.menu = [];
  }

  /** A mouse press on a stack may become a drag; a touch or an empty slot taps at once. */
  private down(side: Side, slot: number, p: Phaser.Input.Pointer): void {
    if (p.rightButtonDown()) {
      // Right-click sends one, Shift with it half (Stardew, SC-192).
      const a = this.inv(side).slot(slot);
      if (a)
        this.sendSome(
          side,
          slot,
          p.event.shiftKey ? Math.ceil(a.count / 2) : 1,
        );
      return;
    }
    const scrollable = Math.ceil(this.chest.items.size / COLS) > this.shown;
    const swipeable = p.wasTouch && side === "chest" && scrollable;
    if (swipeable)
      this.swipe = { y: p.worldY, offset: this.offset, active: false };
    if (!this.inv(side).slot(slot) && !swipeable) {
      this.tap(side, slot);
      return;
    }
    this.press = { side, slot, x: p.worldX, y: p.worldY };
    if (p.wasTouch && this.inv(side).slot(slot)) {
      // A long press opens the send menu; a short one still taps.
      this.pressTimer?.remove();
      this.pressTimer = this.time.delayedCall(LONG_PRESS_MS, () => {
        const pr = this.press;
        if (!pr || this.dragging) return;
        this.press = undefined;
        this.openMenu(pr.side, pr.slot, p.worldX, p.worldY);
      });
    }
  }

  private move(p: Phaser.Input.Pointer): void {
    const sw = this.swipe;
    if (sw && !sw.active && this.press && !this.dragging) {
      if (Math.abs(p.worldY - sw.y) >= SWIPE_START_PX) {
        // A vertical drag scrolls: it ends the press, so no long press or tap.
        sw.active = true;
        this.pressTimer?.remove();
        this.press = undefined;
      }
    }
    if (sw?.active) {
      const off = swipeRowOffset(
        sw.offset,
        p.worldY - sw.y,
        PITCH,
        Math.ceil(this.chest.items.size / COLS),
        this.shown,
      );
      if (off !== this.offset) {
        this.offset = off;
        this.layoutChest();
        this.refresh();
      }
      return;
    }
    if (!this.press) return;
    if (!this.dragging) {
      if (Math.hypot(p.worldX - this.press.x, p.worldY - this.press.y) < 6)
        return;
      this.dragging = { side: this.press.side, slot: this.press.slot };
      const id = this.inv(this.dragging.side).slot(this.dragging.slot)!.id;
      const key = gradedIconKey(id, this.state.toolTiers);
      if (key) fitIcon(this.dragIcon, key, SLOT - 6);
      this.dragIcon.setVisible(key !== undefined);
    }
    this.dragIcon.setPosition(p.worldX, p.worldY);
  }

  private up(p: Phaser.Input.Pointer): void {
    this.pressTimer?.remove();
    this.swipe = undefined;
    const press = this.press;
    this.press = undefined;
    if (!press) return;
    const from = this.dragging;
    this.dragging = undefined;
    this.dragIcon.setVisible(false);
    if (!from) {
      this.tap(press.side, press.slot);
      return;
    }
    this.selected = undefined;
    this.splitting = false;
    for (const side of ["chest", "pack"] as const) {
      const to = this.cells[side].findIndex(
        (c) =>
          c.box.hit.visible &&
          c.box.hit.getBounds().contains(p.worldX, p.worldY),
      );
      if (to >= 0) {
        this.put(from, { side, slot: to }, false);
        return;
      }
    }
    this.refresh();
  }

  private put(
    from: { side: Side; slot: number },
    to: { side: Side; slot: number },
    half: boolean,
  ): boolean {
    if (this.camp !== undefined) {
      this.campTake(from.side);
      return false;
    }
    const r = this.act({
      kind: "chest-move",
      from: from.side,
      slot: from.slot,
      to: to.side,
      toSlot: to.slot,
      half,
    });
    if (r === "sent") return false;
    this.say(r === undefined ? "" : "That will not go there.");
    this.refresh();
    return r === undefined;
  }

  private tap(side: Side, slot: number): void {
    this.cursor = { side, slot };
    if (this.camp !== undefined) {
      if (side === "chest" && this.inv(side).slot(slot)) this.campTake("chest");
      return;
    }
    const sel = this.selected;
    if (!sel) {
      if (this.inv(side).slot(slot)) this.selected = { side, slot };
    } else if (sel.side === side && sel.slot === slot) {
      this.selected = undefined;
      this.splitting = false;
    } else {
      const ok = this.put(sel, { side, slot }, this.splitting);
      const left = this.inv(sel.side).slot(sel.slot);
      // After a split the stack stays selected to split again; a move lets go.
      if (!(ok && this.splitting && left)) {
        this.selected = undefined;
        this.splitting = false;
      }
    }
    this.refresh();
  }

  /** Send the stack in a slot to the other grid. */
  private send(side: Side, slot: number): void {
    this.sendSome(side, slot, Infinity);
  }

  /** The chest this screen is open on, as an intent names it. */
  private target(): Record<string, unknown> {
    return this.camp !== undefined
      ? { floor: this.camp }
      : { chest: { map: this.chest.map, x: this.chest.x, y: this.chest.y } };
  }

  /** Run a screen action through the dispatcher (note 108): local, via the host's Room, or sent by a guest. */
  private act(intent: Intent): string | undefined | "sent" {
    return dispatch(this.state, { ...this.target(), ...intent });
  }

  /** A take-only move: the gift comes out through the camp rules, nothing goes in. */
  private campTake(from: Side): void {
    this.selected = undefined;
    if (from === "pack") {
      this.say(reasonText("camp chest take only"));
      return;
    }
    const r = this.act({ kind: "camp-take" });
    if (r !== undefined && r !== "sent") this.say(reasonText(r));
    this.refresh();
  }

  private sendSome(side: Side, slot: number, most: number): void {
    if (this.camp !== undefined) {
      this.campTake(side);
      return;
    }
    const r = this.act({
      kind: "chest-send",
      side,
      slot,
      most: Number.isFinite(most) ? most : undefined,
    });
    this.selected = undefined;
    this.splitting = false;
    if (r !== "sent") this.say(r === undefined ? "" : r);
    this.refresh();
  }

  private fill(): void {
    const r = this.act({ kind: "chest-fill" });
    if (r !== "sent") this.say(r === undefined ? "Filled into the chest." : r);
    this.refresh();
  }

  private sort(): void {
    this.selected = undefined;
    this.act({ kind: "chest-sort" });
    this.refresh();
  }

  private refresh(): void {
    this.syncCamp();
    for (const side of ["chest", "pack"] as const) {
      const inv = this.inv(side);
      this.cells[side].forEach((c, i) => {
        const stack = inv.slot(i);
        const picked = this.selected?.side === side && this.selected.slot === i;
        const here = this.cursor.side === side && this.cursor.slot === i;
        const { x, y, visible } = c.box.hit;
        const frac =
          visible && stack?.id === "tool:can" ? canFraction(this.state) : -1;
        const u = SLOT / 16;
        c.can.draw(x + 2 * u, y + 13 * u, 12 * u, 2 * u, frac);
        if (side === "chest" && !visible) return;
        c.box.set(picked ? "selected" : here ? "hover" : "empty");
        const key = stack
          ? gradedIconKey(stack.id, this.state.toolTiers)
          : undefined;
        c.icon.setVisible(key !== undefined);
        if (key) {
          fitIcon(c.icon, key, SLOT - 8);
          c.icon.setTint(QUALITY_TINT[splitQuality(stack!.id).quality]);
        }
        c.count.setText(stack && stack.count > 1 ? String(stack.count) : "");
        c.mark
          .setPosition(x + 2, y + 2)
          .setVisible(!!stack && hallWants(this.state, stack.id));
      });
    }
    this.splitLabel?.setLabel(this.splitting ? "Split: on" : "Split");
    if (this.splitting)
      this.say(
        this.selected
          ? "Split is on: tap where half of that stack should go."
          : "Split is on: tap a stack, then where half of it should go.",
      );
    else if (this.note.text.startsWith("Split is on")) this.say("");
  }

  /** The camp chest's one gift is gone once the rules say so (taken here, or by a guest's `applied`). */
  private syncCamp(): void {
    const slot = this.camp !== undefined ? this.chest.items.slot(0) : null;
    if (!slot || campChestContents(this.state, this.camp!)) return;
    this.chest.items.remove(slot.id, 1);
    this.found = `You found ${itemById(slot.id)?.name ?? slot.id}.`;
    this.say(this.found);
  }

  /** The farm is paused behind this screen, so this drives the chest's lid swing (ID7g). */
  update(): void {
    updateChestLids(this.scene.get("farm") as FarmScene, performance.now());
  }

  private close(): void {
    audio.sfx("chest.close");
    this.scene.stop();
    this.scene.resume("farm");
    if (this.camp !== undefined)
      (this.scene.get("farm") as FarmScene).campClosed(this.found);
  }
}
