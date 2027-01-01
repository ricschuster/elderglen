import { audio } from "../audio/engine";
import Phaser from "phaser";
import { itemTip } from "../core/itemtip";
import { itemById } from "../core/items";
import { isOre } from "../core/ore";
import { isToolId } from "../core/toolitems";
import { sellMultiplier } from "../core/professions";
import type { GameState } from "../core/save";
import { tipOn } from "./marks";
import { frame, hintLine } from "./panel";
import { picture } from "./pixel-marks";
import { pendingByPlayer, settlementSplitText } from "../core/settlementsplit";
import {
  currentSession,
  GuestSession,
  HostSession,
  sendWorldIntent,
} from "../net/session";
import { closeWhenDone, followGuest } from "./guestlive";
import { STATE_KEY } from "./state";
import { iconKey } from "./art";
import { WINDOW_FILL } from "./panel";
import { button, COLOR, TEXT, INK, panel, inset } from "./ui-kit";
import { itemCell, itemIcon } from "./ui-items";
import { hallLine, hallWants } from "../core/hallwants";

/** The two grids of cells: the pack at the left, the bin at the right. */
const COLS = 6;
const ROWS = 3;
const STEP = 68;
const GRID_X = [44, 508] as const;
const GRID_Y = 108;

/** One cell's goods: what it shows, its words, and how all or a part of it moves. */
interface Entry {
  item: string;
  count: number;
  words: string;
  /** The coin for one. */
  unit: number;
  all: () => void;
  part: () => void;
}

/** The quantity prompt: which item, how many, and the most the backpack holds. */
interface Prompt {
  id: string;
  have: number;
  n: number;
}

/**
 * The shipping bin screen, drawn over the paused farm. The backpack is on the
 * left and what is in the bin on the right, both as cells of icons. Tapping a
 * stack moves all of it; a right click, or a tap with "Move: part" on, asks how
 * many to ship or takes one back. The goods last put in have their own line. Anything shipped can come back until the player
 * sleeps (`docs/design/28_shipping_bin.md`).
 */
export class BinScene extends Phaser.Scene {
  private state!: GameState;
  /** The cursor's cell and first shown row, for the pack and the bin. */
  private cursor: [number, number] = [0, 0];
  private first: [number, number] = [0, 0];
  private entries: [Entry[], Entry[]] = [[], []];
  private drawn: { destroy(): void }[] = [];
  private detail!: Phaser.GameObjects.Text;
  private waiting = false;
  /** A tap moves a part of the stack instead of all of it. */
  private partly = false;
  /** What this player shipped last here; a guest's bin does not say. */
  private lastId: string | undefined;
  private money!: Phaser.GameObjects.Text;
  private message!: Phaser.GameObjects.Text;
  private pays!: Phaser.GameObjects.Text;
  /** True at the mine hall, where only raw ore can be shipped (note 22). */
  private oreOnly = false;
  private column: 0 | 1 = 0;
  private prompt: Prompt | undefined;
  private promptObjects: { destroy(): void }[] = [];

  constructor() {
    super("bin");
  }

  init(data?: { oreOnly?: boolean }): void {
    this.oreOnly = data?.oreOnly === true;
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.column = 0;
    this.cursor = [0, 0];
    this.first = [0, 0];
    this.drawn = [];
    this.waiting = false;
    this.partly = false;
    this.lastId = undefined;
    this.prompt = undefined;
    this.promptObjects = [];
  }

  create(): void {
    followGuest(
      this,
      () => this.refresh(),
      (t) => this.say(t),
    );
    closeWhenDone(this);
    const { money, message } = frame(
      this,
      this.oreOnly ? "Ore bin" : "Shipping bin",
      () => this.back(),
    );
    this.money = money;
    const coin = this.add
      .image(money.x - 18, money.y + 12, picture(this, "mark-coin"))
      .setScale(2);
    tipOn(coin, "Your money");
    this.message = message;
    this.pays = this.add.text(48, 424, "", {
      ...TEXT.body,
      color: INK.ink,
    });
    this.detail = this.add.text(48, 402, "", {
      ...TEXT.body,
      color: INK.inkSoft,
    });
    hintLine(
      this,
      "Arrows: move  Tab: side  Enter: all  Space: part  Esc: close",
    );
    this.add.text(GRID_X[0], 82, "Backpack", TEXT.body);
    this.add.text(GRID_X[1], 82, "Shipped today", TEXT.body);
    const kb = this.input.keyboard;
    kb?.addCapture("TAB");
    const free = (f: () => void) => () => {
      if (!this.prompt) f();
    };
    kb?.on("keydown-UP", () =>
      this.prompt ? this.adjust(1) : this.move(0, -1),
    );
    kb?.on("keydown-DOWN", () =>
      this.prompt ? this.adjust(-1) : this.move(0, 1),
    );
    kb?.on(
      "keydown-LEFT",
      free(() => this.move(-1, 0)),
    );
    kb?.on(
      "keydown-RIGHT",
      free(() => this.move(1, 0)),
    );
    kb?.on(
      "keydown-TAB",
      free(() => this.focus(this.column === 0 ? 1 : 0)),
    );
    kb?.on("keydown-ENTER", () =>
      this.prompt ? this.confirm() : this.press(false),
    );
    kb?.on(
      "keydown-SPACE",
      free(() => this.press(true)),
    );
    this.input.mouse?.disableContextMenu();
    const wheel = (
      p: Phaser.Input.Pointer,
      _o: unknown,
      _x: number,
      dy: number,
    ) => {
      if (this.prompt) return;
      this.scroll(p.worldX < 480 ? 0 : 1, Math.sign(dy));
    };
    this.input.on("wheel", wheel);
    this.events.once("shutdown", () => this.input.off("wheel", wheel));
    this.refresh();
  }

  private focus(column: 0 | 1): void {
    this.column = column;
    this.refresh();
  }

  /** Step the cursor; past a side edge it goes over to the other grid. */
  private move(dx: number, dy: number): void {
    const side = this.column;
    const n = this.entries[side].length;
    const at = this.cursor[side];
    const col = at % COLS;
    if (dx > 0 && side === 0 && (col === COLS - 1 || at >= n - 1))
      return this.focus(1);
    if (dx < 0 && side === 1 && col === 0) return this.focus(0);
    const next = at + dx + dy * COLS;
    if (next < 0 || next >= n) return;
    this.point(side, next);
    this.refresh();
  }

  /** Put the cursor on a cell and scroll its row into view. */
  private point(side: 0 | 1, at: number): void {
    this.column = side;
    this.cursor[side] = at;
    const row = Math.floor(at / COLS);
    this.first[side] = Phaser.Math.Clamp(this.first[side], row - ROWS + 1, row);
  }

  private scroll(side: 0 | 1, step: number): void {
    const rows = Math.ceil(this.entries[side].length / COLS);
    const first = Phaser.Math.Clamp(
      this.first[side] + step,
      0,
      Math.max(0, rows - ROWS),
    );
    if (first === this.first[side]) return;
    this.first[side] = first;
    // The cursor comes along, so it stays on a shown row.
    const row = Math.floor(this.cursor[side] / COLS);
    const to = Phaser.Math.Clamp(row, first, first + ROWS - 1);
    this.cursor[side] = Math.min(
      this.cursor[side] + (to - row) * COLS,
      this.entries[side].length - 1,
    );
    this.refresh();
  }

  private press(part: boolean): void {
    const entry = this.entries[this.column][this.cursor[this.column]];
    if (part) entry?.part();
    else entry?.all();
  }

  private say(text: string): void {
    this.message.setText(text);
    this.refresh();
  }

  private name(id: string): string {
    return itemTip(id).name;
  }

  private ship(id: string, n: number): void {
    const g = this.state;
    this.lastId = id;
    const net = currentSession();
    if (net instanceof GuestSession)
      return void net.sendIntent({ kind: "ship", id, n, ore: this.oreOnly });
    if (net instanceof HostSession) {
      // Through the Room, so the guests' copies of the bin follow (note 108).
      const why = sendWorldIntent(net, {
        kind: "ship",
        id,
        n,
        ore: this.oreOnly,
      });
      audio.sfx(why === undefined ? "money.bin" : "ui.error");
      return this.say(
        why === undefined
          ? `Shipped ${n} ${this.name(id)}.`
          : `${this.name(id)} cannot be shipped.`,
      );
    }
    const mult = sellMultiplier(g.skills, id);
    const sent = this.oreOnly
      ? g.bin.shipOre(g.inventory, id, n, mult, g.players.localId)
      : g.bin.ship(g.inventory, id, n, mult, g.players.localId);
    audio.sfx(sent > 0 ? "money.bin" : "ui.error");
    this.say(
      sent > 0
        ? `Shipped ${sent} ${this.name(id)}.`
        : `${this.name(id)} cannot be shipped.`,
    );
  }

  /** Draw again on the next frame: the cell or button that asked is destroyed by it. */
  private refresh(): void {
    if (this.waiting) return;
    this.waiting = true;
    this.time.delayedCall(0, () => {
      this.waiting = false;
      this.draw();
    });
  }

  private packEntries(): Entry[] {
    const g = this.state;
    const ids: string[] = [];
    for (let i = 0; i < g.inventory.size; i++) {
      const slot = g.inventory.slot(i);
      if (
        slot &&
        !isToolId(slot.id) &&
        !ids.includes(slot.id) &&
        (!this.oreOnly || isOre(slot.id))
      )
        ids.push(slot.id);
    }
    return ids.map((id) => {
      const count = g.inventory.count(id);
      const unit = Math.floor(
        (itemById(id)?.sellPrice ?? 0) * sellMultiplier(g.skills, id),
      );
      return {
        item: id,
        count,
        unit,
        words: `${this.name(id)}  x${count}`,
        all: () => this.ship(id, count),
        part: () => this.ask({ id, have: count, n: 1 }),
      };
    });
  }

  private binEntries(): Entry[] {
    return this.state.bin.each().map((line, index) => ({
      item: line.id,
      count: line.count,
      unit: line.unit,
      words: `${this.name(line.id)}  x${line.count}`,
      all: () => this.take(index, line.count),
      part: () => this.take(index, 1),
    }));
  }

  private draw(): void {
    const g = this.state;
    this.money.setText(`${g.money}g`);
    for (const o of this.drawn.splice(0)) o.destroy();
    const split = settlementSplitText(pendingByPlayer(g.bin.each()));
    this.pays.setText("Tonight");
    this.price(48 + this.pays.width + 10, 434, g.bin.total(), "The bin pays");
    if (split)
      this.drawn.push(
        this.add.text(260, 424, `(${split})`, {
          ...TEXT.body,
          color: INK.inkSoft,
        }),
      );
    this.entries = [this.packEntries(), this.binEntries()];
    this.drawGrid(0, this.oreOnly ? "No ore to ship." : "Nothing to ship.");
    this.drawGrid(1, "The bin is empty.");
    this.drawLast();
    this.drawPicked();
    this.drawn.push(
      button(
        this,
        660,
        448,
        136,
        44,
        this.partly ? "Move: part" : "Move: all",
        () => {
          this.partly = !this.partly;
          this.refresh();
        },
      ),
    );
    // An open prompt stays on top of what was just drawn.
    if (this.prompt) this.drawPrompt();
  }

  /** A sum of coin: the coin and the number, centred on `mid`, words on hover. */
  private price(x: number, mid: number, gold: number, words: string): number {
    const coin = this.add
      .image(x + 11, mid, picture(this, "mark-coin"))
      .setScale(2);
    const number = this.add
      .text(x + 28, mid - 1, `${gold}`, TEXT.body)
      .setOrigin(0, 0.5);
    tipOn(coin, `${words} ${gold}g`);
    this.drawn.push(coin, number);
    return x + 28 + number.width;
  }

  /** The line about the picked goods: its name and count, and what one sells for. */
  private drawPicked(): void {
    const at = this.entries[this.column][this.cursor[this.column]];
    this.detail.setText(at ? at.words : "");
    if (!at) return;
    const end = this.price(
      48 + this.detail.width + 16,
      412,
      at.unit,
      "One sells for",
    );
    const wanted = hallLine(this.state, at.item);
    if (wanted)
      this.drawn.push(
        this.add.text(end + 24, 402, wanted, {
          ...TEXT.body,
          color: INK.inkSoft,
        }),
      );
  }

  private drawGrid(side: 0 | 1, empty: string): void {
    const list = this.entries[side];
    const x0 = GRID_X[side];
    this.cursor[side] = Math.max(
      0,
      Math.min(this.cursor[side], list.length - 1),
    );
    const rows = Math.ceil(list.length / COLS);
    this.first[side] = Math.max(0, Math.min(this.first[side], rows - ROWS));
    const from = this.first[side] * COLS;
    // An empty side shows its line alone: over the cells it could not be read (note 148, players n3 and n4).
    for (let i = 0; list.length > 0 && i < COLS * ROWS; i++) {
      const at = from + i;
      const entry = list[at];
      const x = x0 + (i % COLS) * STEP;
      const y = GRID_Y + Math.floor(i / COLS) * STEP;
      const cell = itemCell(this, x, y, {
        item: entry?.item,
        count: entry?.count,
        wanted: !!entry && hallWants(this.state, entry.item),
        selected: !!entry && side === this.column && at === this.cursor[side],
      });
      this.drawn.push(cell);
      if (!entry) continue;
      // Goods with no picture yet show the start of their name.
      if (!iconKey(entry.item))
        this.drawn.push(
          this.add
            .text(x + 32, y + 24, this.name(entry.item).slice(0, 6), TEXT.body)
            .setOrigin(0.5),
        );
      cell.hit.on("pointerover", () => {
        if (this.prompt) return;
        if (this.column === side && this.cursor[side] === at) return;
        this.point(side, at);
        this.refresh();
      });
      cell.hit.on("pointerdown", (p: Phaser.Input.Pointer) => {
        this.point(side, at);
        if (this.partly || p.rightButtonDown()) entry.part();
        else entry.all();
        this.refresh();
      });
    }
    if (list.length === 0)
      this.drawn.push(
        this.add
          .text(
            x0 + (COLS * STEP - 4) / 2,
            GRID_Y + (ROWS * STEP - 4) / 2,
            empty,
            {
              ...TEXT.body,
              color: INK.inkSoft,
            },
          )
          .setOrigin(0.5),
      );
    if (rows <= ROWS) return;
    const first = this.first[side];
    this.drawn.push(
      button(this, x0 + 260, 68, 68, 36, "Up", () => this.scroll(side, -1), {
        disabled: first === 0,
      }),
      button(this, x0 + 332, 68, 72, 36, "Down", () => this.scroll(side, 1), {
        disabled: first >= rows - ROWS,
      }),
    );
  }

  /** The goods last put in, with a way back right beside them. */
  private drawLast(): void {
    const g = this.state;
    const lines = g.bin.each();
    const by = g.players.localId;
    let index = lines.findIndex(
      (l) => l.id === this.lastId && (l.by ?? by) === by,
    );
    if (index < 0 || !(currentSession() instanceof GuestSession))
      index = g.bin.lastIndex(by);
    const line = lines[index];
    if (!line) return;
    const y = 334;
    const back = inset(this, 44, y, 868, 60);
    const icon = itemIcon(this, 156, y + 30, line.id, 40);
    this.drawn.push(
      back,
      this.add.text(64, y + 18, "Last in", { ...TEXT.body, color: INK.gold }),
      ...(icon ? [icon] : []),
      this.add.text(
        184,
        y + 18,
        `${this.name(line.id)}  x${line.count}  ${line.count * line.unit}g`,
        TEXT.body,
      ),
      button(this, 620, y + 8, 160, 44, "Take it back", () =>
        this.take(index, line.count),
      ),
      button(this, 788, y + 8, 108, 44, "Take 1", () => this.take(index, 1)),
    );
  }

  private take(index: number, n: number): void {
    const g = this.state;
    const line = g.bin.each()[index];
    if (!line) return;
    const id = line.id;
    const net = currentSession();
    if (net instanceof GuestSession)
      return void net.sendIntent({ kind: "take-back", index, n });
    if (net instanceof HostSession) {
      const why = sendWorldIntent(net, { kind: "take-back", index, n });
      return this.say(
        why === undefined
          ? `Took back ${n} ${this.name(id)}.`
          : "Your backpack is full.",
      );
    }
    const back = g.bin.takeBack(g.inventory, index, n);
    this.say(
      back > 0
        ? `Took back ${back} ${this.name(id)}.`
        : "Your backpack is full.",
    );
  }

  // ---- the quantity prompt -----------------------------------------------

  private ask(p: Prompt): void {
    this.prompt = p;
    this.drawPrompt();
  }

  private adjust(step: number): void {
    const p = this.prompt;
    if (!p) return;
    p.n = Phaser.Math.Clamp(p.n + step, 1, p.have);
    this.drawPrompt();
  }

  private confirm(): void {
    const p = this.prompt;
    if (!p) return;
    this.closePrompt();
    this.ship(p.id, p.n);
  }

  private closePrompt(): void {
    this.prompt = undefined;
    for (const o of this.promptObjects) o.destroy();
    this.promptObjects = [];
  }

  /** ESC and Close: drop the prompt first, then leave. */
  private back(): void {
    if (this.prompt) return this.closePrompt();
    this.scene.stop();
    this.scene.resume("farm");
  }

  private drawPrompt(): void {
    const p = this.prompt;
    for (const o of this.promptObjects) o.destroy();
    this.promptObjects = [];
    if (!p) return;
    const add = <T extends { destroy(): void }>(o: T): T => {
      this.promptObjects.push(o);
      return o;
    };
    // The backdrop blocks taps on the menus behind the prompt.
    add(
      this.add
        .rectangle(480, 270, WINDOW_FILL, WINDOW_FILL, COLOR.outline, 0.6)
        .setInteractive(),
    );
    add(panel(this, 210, 144, 540, 268));
    add(
      this.add
        .text(480, 200, `Ship ${this.name(p.id)}`, {
          ...TEXT.title,
          color: INK.gold,
        })
        .setOrigin(0.5),
    );
    add(
      this.add
        .text(480, 262, `${p.n} of ${p.have}`, {
          ...TEXT.title,
          color: INK.ink,
        })
        .setOrigin(0.5),
    );
    const key = (
      x: number,
      y: number,
      w: number,
      text: string,
      run: () => void,
    ) => {
      add(button(this, x - w / 2, y - 22, w, 44, text, run));
    };
    key(370, 262, 52, "-", () => this.adjust(-1));
    key(590, 262, 52, "+", () => this.adjust(1));
    key(400, 330, 80, "All", () => {
      p.n = p.have;
      this.drawPrompt();
    });
    key(496, 330, 92, "Ship", () => this.confirm());
    key(592, 330, 92, "Cancel", () => this.closePrompt());
    add(
      hintLine(this, "Up and down: change   Enter: ship   Esc: cancel", {
        y: 352,
        centre: true,
      }),
    );
  }
}
