import { reasonText } from "../core/tools";
import { isKeepsake } from "../core/keepsakes";
import { dispatch, followGuest } from "./guestlive";
import Phaser from "phaser";
import { isDrag } from "../core/dragscroll";
import { dateText } from "../core/calendar";
import { farmTypeById } from "../core/farmtypes";
import { itemById } from "../core/items";
import { rodById, type RodDef } from "../core/fishing";
import {
  fitFromSlot,
  isTackle,
  lastOnRod,
  onRod,
  rigLines,
  takeOffRig,
  type RigResult,
} from "../core/rodfit";
import { currentSession, GuestSession } from "../net/session";
import {
  dropOnTrash,
  dropStack,
  handSlot,
  moveStack,
  sortPack,
  splitStack,
} from "../core/packmenu";
import { QUALITY_TINT, splitQuality } from "../core/quality";
import { itemTip } from "../core/itemtip";
import { MAX_SLOTS } from "../core/inventory";
import { CanBar } from "./can-bar";
import { canFraction, canWaterLine } from "../core/canwater";
import { Tooltip } from "./tooltip";
import { pointerLine } from "./marks";
import { hallMark } from "./hall-mark";
import { hallLine, hallWants, spareGoods } from "../core/hallwants";
import { toolOfId } from "../core/toolitems";
import type { GameState } from "../core/save";
import { fitIcon } from "./icon-fit";
import { gradedIconKey } from "./art";
import { footWords, frame, hintLine } from "./panel";
import { STATE_KEY } from "./state";
import { WornPanel } from "./pack-worn";
import { wornStep, type WornKey } from "../core/wornslots";
import { isWearKind, type WearKind } from "../core/hats";
import { wearInReach } from "../core/wear";
import { button, slot, TEXT, type UiButton, type UiSlot } from "./ui-kit";

const COLS = 12;
const CELL = 64;
const GAP = 8;
const LEFT = (960 - (COLS * (CELL + GAP) - GAP)) / 2;
const TOP = 66;
/** The top of the lower part, below three pack rows. */
const LOW = TOP + 3 * (CELL + GAP) + 6;
const TOOL_NAMES: Record<string, string> = {
  hoe: "Hoe",
  can: "Watering can",
  axe: "Axe",
  pickaxe: "Pickaxe",
  scythe: "Scythe",
};

const HINT =
  "Tap or drag a stack to a slot. Tap a worn thing to take it off.   Esc or E: close";
/** Send home shows while no more than this many slots are free. */
const HOME_FREE = 3;
/** A finger held this long on a rod takes a lure or the bait off it: later than the words come up. */
const TAKE_OFF_MS = 1300;
const HINT_FULL =
  "The backpack is full. Send home takes what you can spare to your shipping bin, or a stack you choose.   Esc or E: close";

/**
 * The Pack tab (note 49): the whole backpack. The tools are stacks in it (note 102).
 * Tap a stack, then tap a slot to move or swap it. Split puts half of the
 * selected stack where you tap next. Sort merges and orders; Trash destroys
 * the selected stack, asking first for anything of value.
 */
export class PackScene extends Phaser.Scene {
  private state!: GameState;
  private selected: number | undefined;
  private cursor = 0;
  /** The worn slot the keyboard stands on; undefined while it is in the pack. */
  private wornKey: WornKey | undefined;
  private splitting = false;
  private trashAsked = false;
  private homeAsked = false;
  private cells: {
    slot: UiSlot;
    icon: Phaser.GameObjects.Image;
    count: Phaser.GameObjects.Text;
    can: CanBar;
    mark: Phaser.GameObjects.Image;
    rig: Phaser.GameObjects.Image[];
  }[] = [];
  private tooltip!: Tooltip;
  private info!: Phaser.GameObjects.Text;
  private note!: Phaser.GameObjects.Text;
  /** A message for the status line, shown once by the next refresh (then the line follows the stack again). */
  private flash: string | undefined;
  private splitBtn!: UiButton;
  private trashBtn!: UiButton;
  private hint!: ReturnType<typeof hintLine>;
  private pointerHelp = (): void => undefined;
  private homeBtn!: UiButton;
  private dragIcon!: Phaser.GameObjects.Image;
  /** A mouse press on a stack, not yet a drag until the pointer moves a few pixels. */
  private press: { slot: number; x: number; y: number } | undefined;
  private dragging: number | undefined;
  private worn!: WornPanel;
  /** Bait and lures are the farm's, and a guest fishes without them (note 109). */
  private guest = false;
  /** The rod change that would throw a worn lure away, asked for once. */
  private wornAsked: string | undefined;
  /** A finger held on a rod with an empty hand. */
  private holding: Phaser.Time.TimerEvent | undefined;

  constructor() {
    super("pack");
  }

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.selected = undefined;
    this.cursor = 0;
    this.wornKey = undefined;
    this.splitting = false;
    this.trashAsked = this.homeAsked = false;
    this.flash = undefined;
    this.press = undefined;
    this.dragging = undefined;
    this.cells = [];
    this.guest = currentSession() instanceof GuestSession;
    this.wornAsked = this.holding = undefined;
  }

  create(): void {
    // No title: in the menu its name plate says Pack, and opened on its own a title sat under the first row.
    const { message } = frame(this, "", () => {
      this.scene.stop();
      this.scene.resume("farm");
    });
    this.note = message;
    // The second action is a press of its own here, not the browser's menu.
    this.input.mouse?.disableContextMenu();
    this.tooltip = new Tooltip(this);
    for (let i = 0; i < this.state.inventory.size; i++) {
      const x = LEFT + (i % COLS) * (CELL + GAP);
      const y = TOP + Math.floor(i / COLS) * (CELL + GAP);
      const cell = slot(this, x, y);
      const box = cell.hit;
      box.on("pointerdown", (p: Phaser.Input.Pointer) => this.down(i, p));
      this.tooltip.attach(
        box,
        () => this.tipFor(i),
        () => ({ w: 960, h: 540 }),
      );
      const icon = this.add
        .image(x + CELL / 2, y + CELL / 2 - 3, "__DEFAULT")
        .setDisplaySize(54, 54)
        .setVisible(false);
      const count = this.add
        .text(x + CELL - 6, y + CELL - 4, "", TEXT.number)
        .setOrigin(1, 1);
      const can = new CanBar(this);
      const mark = hallMark(this, x, y, CELL);
      // What a rod carries, small along the foot of its cell.
      const rig = [0, 1, 2].map((n) =>
        this.add
          .image(x + 13 + n * 19, y + CELL - 13, "__DEFAULT")
          .setVisible(false),
      );
      this.cells.push({ slot: cell, icon, count, can, mark, rig });
    }

    this.info = this.add.text(276, LOW + 4, "", {
      ...TEXT.body,
      lineSpacing: 10,
    });
    this.button(492, LOW, "Sort", () => this.sort());
    this.splitBtn = this.button(596, LOW, "Split", () => this.toggleSplit());
    this.trashBtn = this.button(700, LOW, "Trash", () => this.trash(), true);
    // A full backpack far from home left only Trash (note 148, player m20): the stack goes to the shipping bin.
    this.homeBtn = this.button(700, LOW + 52, "Send home", () =>
      this.sendHome(),
    );
    this.button(804, LOW, "Wear", () => this.wear());
    this.button(804, LOW + 52, "Projects", () => this.leaveFor("journal"));
    this.worn = new WornPanel(this, this.state, LEFT, LOW, {
      tap: (k) => this.tapWorn(k),
      say: (text) => (text ? this.note.setText(text) : this.refresh()),
    });
    this.dragIcon = this.add
      .image(0, 0, "__DEFAULT")
      .setDisplaySize(54, 54)
      .setAlpha(0.8)
      .setDepth(100)
      .setVisible(false);
    this.input.on("pointermove", (p: Phaser.Input.Pointer) => this.move(p));
    this.input.on("pointerup", (p: Phaser.Input.Pointer) => this.up(p));
    this.hint = hintLine(this, HINT);
    this.pointerHelp = pointerLine(
      this,
      "Tap or drag to move. Tap a worn thing to take it off.",
      () => this.free() > 0,
    );

    this.lockedSlots();
    // A guest's rings and boots go on at the host; the pack redraws when its answer arrives.
    followGuest(
      this,
      () => this.refresh(),
      (text) => {
        this.flash = text;
        this.refresh();
      },
    );

    const kb = this.input.keyboard;
    kb?.on("keydown-LEFT", () => this.moveCursor(-1, 0));
    kb?.on("keydown-RIGHT", () => this.moveCursor(1, 0));
    kb?.on("keydown-UP", () => this.moveCursor(0, -1));
    kb?.on("keydown-DOWN", () => this.moveCursor(0, 1));
    kb?.on("keydown-ENTER", () => {
      if (this.wornKey === undefined) this.tap(this.cursor);
      else this.tapWorn(this.wornKey);
    });
    // Said once on opening: the first slot's name stands on this line otherwise.
    if (this.worn.hatWaiting)
      this.flash =
        "You have a hat to wear. Pick it up, then the hat slot by your farmer.";
    this.refresh();
  }

  /** The rod in a pack slot, when bait can be shown or changed on it here. */
  private rodAt(i: number): RodDef | undefined {
    const stack = this.state.inventory.slot(i);
    return stack && !this.guest ? rodById(stack.id) : undefined;
  }

  private tipFor(i: number) {
    const id = this.state.inventory.slot(i)?.id;
    if (!id) return undefined;
    const base = splitQuality(id).base;
    const tiers = this.state.toolTiers as Record<string, number>;
    const rod = this.rodAt(i);
    let extra =
      base === "tool:can" ? canWaterLine(this.state) : hallLine(this.state, id);
    if (rod) {
      const lines = rigLines(this.state.tackle, rod.id);
      const last = lastOnRod(this.state.tackle, rod.id);
      if (last && this.selected === undefined)
        lines.push(
          this.sys.game.device.input.touch && this.input.activePointer.wasTouch
            ? `Keep holding to take off the ${last}.`
            : `Right click to take off the ${last}.`,
        );
      extra = lines.join("\n");
    }
    return itemTip(
      id,
      base.startsWith("tool:") ? (tiers[base.slice(5)] ?? 0) : 0,
      extra,
      this.state.day.clock.day,
    );
  }

  /** Bait or a lure from slot `from` pressed or dropped on slot `to`. False when that is not what this is. */
  private fitRod(from: number, to: number): boolean {
    const stack = this.state.inventory.slot(from);
    if (from === to || !stack || !isTackle(stack.id)) return false;
    if (!rodById(this.state.inventory.slot(to)?.id)) return false;
    const rod = this.rodAt(to);
    if (!rod) {
      this.flash = "A guest fishes without bait or lures.";
      return true;
    }
    const asked = `${from}>${rod.id}`;
    const r = fitFromSlot(
      this.state.tackle,
      this.state.inventory,
      rod,
      from,
      this.wornAsked === asked,
    );
    // What came off stays in the hand; else the hand is empty.
    const now = this.state.inventory.slot(from);
    this.selected =
      r.kind !== "done" || (now && now.id !== stack.id) ? from : undefined;
    this.splitting = false;
    this.rigSaid(r, asked);
    return true;
  }

  /** The second action with an empty hand: the last lure off a rod, then the bait. False when there is none. */
  private takeOffRod(i: number): boolean {
    const rod = this.rodAt(i);
    if (!rod || this.selected !== undefined) return false;
    const asked = `off>${rod.id}`;
    const r = takeOffRig(
      this.state.tackle,
      this.state.inventory,
      rod,
      this.wornAsked === asked,
    );
    if (!r) return false;
    this.cursor = i;
    this.rigSaid(r, asked);
    return true;
  }

  private rigSaid(r: RigResult, asked: string): void {
    this.wornAsked = r.kind === "ask" ? asked : undefined;
    this.flash = r.kind === "done" ? r.said : r.why;
  }

  private letGo(): void {
    this.holding?.remove();
    this.holding = undefined;
  }

  /** The rows a bigger backpack would add, faded: they take no stack (note 146 G32). */
  private lockedSlots(): void {
    const locked = (MAX_SLOTS - this.state.inventory.size) / COLS;
    if (locked <= 0) return;
    const top = TOP + (this.state.inventory.size / COLS) * (CELL + GAP);
    for (let i = this.state.inventory.size; i < MAX_SLOTS; i++) {
      const { hit, img } = slot(
        this,
        LEFT + (i % COLS) * (CELL + GAP),
        TOP + Math.floor(i / COLS) * (CELL + GAP),
      );
      img.setAlpha(0.18);
      const say = () =>
        this.note.setText("A bigger backpack is sold at the general store.");
      hit.on("pointerover", say);
      hit.on("pointerdown", say);
      // A finger "leaves" as it lifts: keep the words up after a tap.
      hit.on("pointerout", (p: Phaser.Input.Pointer) => {
        if (!p.wasTouch) this.refresh();
      });
    }
    // Said on them as well: a row of faint squares was taken for free room (note 148, player 24).
    this.tooltip.avoid = this.add
      .text(
        480,
        top + (locked * (CELL + GAP) - GAP) / 2,
        "Your backpack ends here. The general store sells a bigger one, east of its counter.",
        TEXT.body,
      )
      .setOrigin(0.5);
  }

  private wear(): void {
    const stack =
      this.selected === undefined
        ? undefined
        : this.state.inventory.slot(this.selected);
    if (!stack) {
      this.flash = footWords("Tap something to wear first, then Wear.");
      this.refresh();
      return;
    }
    this.equip(stack.id, undefined, this.selected);
    this.refresh();
  }

  /**
   * A tap on a slot round the farmer (note 169, ruling 2): the selected stack
   * goes on, else what is worn comes off. What leaves the slot is then in the hand.
   */
  private tapWorn(k: WornKey): void {
    const inv = this.state.inventory;
    const worn = this.worn.wornId(k);
    const before = inv.save().map((s) => s?.id);
    const from = this.selected;
    this.trashAsked = false;
    if (from !== undefined) {
      if (this.wearInto(from, k) && worn)
        this.selected = handSlot(inv, before, worn, from);
    } else if (!worn) this.flash = this.emptySaid(k);
    else {
      const why = dispatch(this.state, { kind: "equip", slot: k });
      if (why !== "sent" && why) this.flash = why;
      else this.selected = handSlot(inv, before, worn);
    }
    this.refresh();
  }

  /** What to do about an empty slot pressed with an empty hand. */
  private emptySaid(k: WornKey): string {
    if (!isWearKind(k))
      return footWords("Tap a ring or boots in the pack, then this slot.");
    if (k !== "hat" && wearInReach(this.state, k).length === 0)
      return `${k === "shirt" ? "Shirts" : "Trousers"} are made at the sewing machine.`;
    const what = { hat: "a hat", shirt: "a shirt", pants: "trousers" }[k];
    return footWords(`Tap ${what} in the pack, then this slot.`);
  }

  /** Put the stack in pack slot `from` on in a slot round the farmer. */
  private wearInto(from: number, k: WornKey): boolean {
    const stack = this.state.inventory.slot(from);
    if (!stack || !this.equip(stack.id, k, from)) return false;
    this.splitting = false;
    return true;
  }

  /** Put an item on, through the host in a shared game. True unless it was refused at once. */
  private equip(
    id: string,
    slot?: number | "boots" | WearKind,
    from?: number,
  ): boolean {
    const why = dispatch(this.state, { kind: "equip", id, slot, from });
    if (why !== "sent" && why) {
      this.flash =
        why === "That cannot be worn." && slot !== undefined
          ? "That does not go there."
          : why;
      return false;
    }
    this.selected = undefined;
    return true;
  }

  /** Leave the menu for a screen of its own over the farm. */
  private leaveFor(key: "journal"): void {
    this.scene.stop("menu");
    this.scene.launch(key, { section: "projects" });
  }

  private button(
    x: number,
    y: number,
    label: string,
    run: () => void,
    danger = false,
  ): UiButton {
    return button(this, x, y, 96, 44, label, run, { danger });
  }

  /** Arrow keys: down from the last pack row goes to the slots round the farmer, up comes back. */
  private moveCursor(dx: number, dy: number): void {
    if (this.wornKey !== undefined)
      this.wornKey = wornStep(this.wornKey, dx, dy);
    else {
      const next = this.cursor + dx + dy * COLS;
      if (next < 0) return;
      if (next < this.state.inventory.size) this.cursor = next;
      else if (dy > 0) this.wornKey = this.cursor % COLS < 2 ? 0 : "hat";
      else return;
    }
    this.refresh();
  }

  /**
   * Press on a slot. A press on a stack (mouse or touch) becomes a drag once it
   * moves a few pixels, and a tap when it lifts without moving. An empty slot
   * taps at once.
   */
  private down(i: number, p: Phaser.Input.Pointer): void {
    this.wornKey = undefined;
    this.letGo();
    if (!this.state.inventory.slot(i)) {
      this.tap(i);
      return;
    }
    if (!p.wasTouch && p.rightButtonDown() && this.takeOffRod(i)) {
      this.refresh();
      // The words under the mouse follow the rod.
      const b = this.cells[i]!.slot.hit.getBounds();
      const tip = this.tipFor(i);
      if (tip)
        this.tooltip.show(
          tip,
          { x: b.x, y: b.y, w: b.width, h: b.height },
          { w: 960, h: 540 },
        );
      return;
    }
    this.press = { slot: i, x: p.worldX, y: p.worldY };
    if (p.wasTouch && this.selected === undefined && this.rodAt(i))
      this.holding = this.time.delayedCall(TAKE_OFF_MS, () => {
        if (this.dragging !== undefined || !this.takeOffRod(i)) return;
        this.press = undefined;
        this.tooltip.hide();
        this.refresh();
      });
  }

  private move(p: Phaser.Input.Pointer): void {
    if (!this.press) return;
    if (this.dragging === undefined) {
      if (!isDrag(p.worldX - this.press.x, p.worldY - this.press.y)) return;
      this.letGo();
      this.dragging = this.press.slot;
      const key = gradedIconKey(
        this.state.inventory.slot(this.dragging)!.id,
        this.state.toolTiers,
      );
      if (key) fitIcon(this.dragIcon, key, 54);
      this.dragIcon.setVisible(key !== undefined);
    }
    this.dragIcon.setPosition(p.worldX, p.worldY);
  }

  private up(p: Phaser.Input.Pointer): void {
    const press = this.press;
    this.press = undefined;
    this.letGo();
    if (!press) return;
    const from = this.dragging;
    this.dragging = undefined;
    this.dragIcon.setVisible(false);
    if (from === undefined) {
      this.tap(press.slot);
      return;
    }
    // A confirm only carries over when the same stack is dropped on Trash again.
    this.trashAsked = this.trashAsked && this.selected === from;
    this.selected = undefined;
    this.splitting = false;
    if (this.trashBtn.hit.getBounds().contains(p.worldX, p.worldY)) {
      this.trashSlotAt(from);
      return;
    }
    const on = this.worn.at(p.worldX, p.worldY);
    if (on !== undefined) {
      this.wearInto(from, on);
      this.refresh();
      return;
    }
    const to = this.cells.findIndex((c) =>
      c.slot.hit.getBounds().contains(p.worldX, p.worldY),
    );
    if (to >= 0 && this.fitRod(from, to)) {
      // A drag has no hand to hold what came off: it lies in its slot.
      this.selected = undefined;
      this.cursor = to;
    } else if (dropStack(this.state.inventory, from, to < 0 ? undefined : to)) {
      this.cursor = to;
    }
    this.refresh();
  }

  private tap(i: number): void {
    this.cursor = i;
    this.trashAsked = false;
    const inv = this.state.inventory;
    if (this.selected === undefined) {
      if (inv.slot(i)) this.selected = i;
    } else if (this.selected === i) {
      this.selected = undefined;
      this.splitting = false;
    } else if (!this.fitRod(this.selected, i)) {
      const from = this.selected;
      const ok = this.splitting
        ? splitStack(inv, from, i)
        : moveStack(inv, from, i);
      if (ok) {
        // After a split the stack stays selected to split again; a move lets go.
        this.selected = this.splitting && inv.slot(from) ? from : undefined;
        if (!this.selected) this.splitting = false;
      }
    }
    this.refresh();
  }

  private toggleSplit(): void {
    this.splitting = !this.splitting && this.selected !== undefined;
    this.refresh();
  }

  private sort(): void {
    this.selected = undefined;
    this.splitting = false;
    sortPack(this.state.inventory);
    this.refresh();
  }

  /** True when a new kind of thing would find no slot. */
  private free(): number {
    const inv = this.state.inventory;
    let n = 0;
    for (let i = 0; i < inv.size; i++) if (!inv.slot(i)) n++;
    return n;
  }

  /** Ship the chosen stack from wherever the farmer is. Only while the backpack is full or nearly, so the bin keeps its use. */
  private sendHome(): void {
    const stack =
      this.selected === undefined
        ? undefined
        : this.state.inventory.slot(this.selected);
    if (!stack) {
      if (this.sendSpares()) return;
    } else {
      this.homeAsked = false;
      const name = itemById(splitQuality(stack.id).base)?.name ?? stack.id;
      const { id, count } = stack;
      const why = dispatch(this.state, { kind: "ship", id, n: count });
      if (why === "sent") return;
      this.flash = why
        ? reasonText(why)
        : `${count} ${name} went to your shipping bin, to be sold tonight. Take it back there until then.`;
      if (!why) this.selected = undefined;
    }
    this.refresh();
  }

  /** With no stack chosen, all that can be spared goes at one press, and a second to be sure. True when a host answers. */
  private sendSpares(): boolean {
    const spares = spareGoods(this.state);
    const names = spares.map(
      (s) => itemById(splitQuality(s.id).base)?.name.toLowerCase() ?? s.id,
    );
    const list = [...new Set(names)];
    if (list.length === 0) {
      this.flash = "Nothing here to spare. Choose a stack, then Send home.";
      return false;
    }
    const words = `${list.slice(0, 8).join(", ")}${list.length > 8 ? ` and ${list.length - 8} more` : ""}`;
    this.homeAsked = !this.homeAsked;
    if (this.homeAsked) {
      this.flash = `To be sold tonight: ${words}. Press Send home again to send them.`;
      return false;
    }
    let sent = false;
    for (const { id, count } of spares)
      if (dispatch(this.state, { kind: "ship", id, n: count }) === "sent")
        sent = true;
    this.flash = `Gone to your shipping bin: ${words}. Take them back there until night.`;
    return sent;
  }

  private trash(): void {
    if (this.selected === undefined) {
      this.flash = footWords("Tap a stack first, then Trash.");
      this.refresh();
      return;
    }
    this.trashSlotAt(this.selected);
  }

  private trashSlotAt(i: number): void {
    const r = dropOnTrash(this.state.inventory, i, this.trashAsked, true);
    if (r.kind === "refused") {
      const id = this.state.inventory.slot(i)?.id;
      this.flash =
        id && isKeepsake(id)
          ? "A keepsake cannot be thrown away."
          : "Tools cannot be thrown away.";
      this.refresh();
      return;
    }
    if (r.kind === "confirm") {
      this.selected = i;
      this.trashAsked = true;
      const stack = this.state.inventory.slot(i);
      const name = stack
        ? (itemById(splitQuality(stack.id).base)?.name ?? stack.id)
        : "this";
      this.flash = `Destroy ${name}${stack && stack.count > 1 ? ` x${stack.count}` : ""}? Trash it again to confirm, or tap another slot to keep it.`;
      this.refresh();
      return;
    }
    this.selected = undefined;
    this.splitting = false;
    this.trashAsked = false;
    this.refresh();
  }

  private refresh(): void {
    const inv = this.state.inventory;
    const free = this.free();
    const full = free === 0;
    // Room for a few stacks at one go: with the first one sent the button was gone (note 148, player n8).
    this.homeBtn.setVisible(free <= HOME_FREE);
    this.hint.setText(footWords(full ? HINT_FULL : HINT));
    this.pointerHelp();
    this.cells.forEach((c, i) => {
      const stack = inv.slot(i);
      const picked = i === this.selected;
      const here = i === this.cursor && this.wornKey === undefined;
      c.slot.set(picked ? "selected" : here ? "hover" : "empty");
      const key = stack
        ? gradedIconKey(stack.id, this.state.toolTiers)
        : undefined;
      c.icon.setVisible(key !== undefined);
      if (key) {
        fitIcon(c.icon, key, 54);
        c.icon.setTint(QUALITY_TINT[splitQuality(stack!.id).quality]);
      }
      c.count.setText(stack && stack.count > 1 ? String(stack.count) : "");
      c.mark.setVisible(!!stack && hallWants(this.state, stack.id));
      const frac = stack?.id === "tool:can" ? canFraction(this.state) : -1;
      const { x, y } = c.slot.hit;
      c.can.draw(x + 4, y + CELL - 8, CELL - 8, 4, frac);
      const carried =
        stack && !this.guest ? onRod(this.state.tackle, stack.id) : [];
      // The rod stands smaller and higher, so what it carries has a row of its own.
      const loaded = carried.length > 0;
      c.icon.setY(y + CELL / 2 - (loaded ? 11 : 3));
      if (key && loaded) fitIcon(c.icon, key, 40);
      c.rig.forEach((img, n) => {
        const small =
          carried[n] && gradedIconKey(carried[n], this.state.toolTiers);
        img.setVisible(!!small);
        if (small) fitIcon(img, small, 20);
      });
    });
    const { look, farmType } = this.state;
    const farm = look.farmName
      ? `${look.farmName} Farm`
      : `Farm: ${farmTypeById(farmType).name}`;
    this.info.setText(
      [
        farm,
        look.name,
        `${this.state.money}g`,
        dateText(this.state.day.clock.day),
      ].filter(Boolean),
    );
    this.worn.refresh(this.wornKey);
    this.splitBtn.setLabel(this.splitting ? "Split: on" : "Split");
    const at = this.selected ?? this.cursor;
    const stack = inv.slot(at);
    if (this.flash !== undefined) {
      this.note.setText(this.flash);
      this.flash = undefined;
    } else if (this.wornKey !== undefined)
      this.note.setText(this.worn.describe(this.wornKey));
    else if (stack) {
      const { base, quality } = splitQuality(stack.id);
      const tool = toolOfId(base);
      const name = tool
        ? (TOOL_NAMES[tool] ?? tool)
        : (itemById(base)?.name ?? base);
      this.note.setText(
        `${name}${quality === "normal" ? "" : ` (${quality})`} x${stack.count}`,
      );
    } else this.note.setText("");
  }
}
