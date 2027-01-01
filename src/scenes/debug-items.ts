import { audio } from "../audio/engine";
import Phaser from "phaser";
import { giveItem } from "../core/debug";
import {
  DEBUG_WEAR,
  clearWear,
  debugSearch,
  giveAllWear,
  takeOffWear,
  giveWearNow,
  wearNow,
} from "../core/debugedit";
import { gearLines } from "../core/equipment";
import { hatById } from "../core/hats";
import { canHaveQuality } from "../core/hasquality";
import { STACK_SIZE } from "../core/inventory";
import { allItems, itemById, ITEM_GROUPS, type ItemDef } from "../core/items";
import { QUALITIES, withQuality, type Quality } from "../core/quality";
import type { GameState } from "../core/save";
import { hatCell, playerBody } from "./art-body";
import { isGiftRibbon, ribbonHatKey } from "./art-ribbons";
import { wornShape } from "./pack-worn";
import { CellGrid, DETAIL_W, DETAIL_X, detailPanel } from "./item-grid";
import { button, inset, INK, TEXT } from "./ui-kit";

export const ITEMS_X = 176;
const BAR_Y = 80;
const GRID_Y = 126;
const BOTTOM = 446;
const COLS = 6;
type Wear = (typeof DEBUG_WEAR)[number];
type Entry = ItemDef | Wear;
const isWear = (e: Entry): e is Wear => "kind" in e;
const WEAR_GROUPS = ["Hats", "Shirts", "Trousers"];
/** Where the hat sits in its body cell, as a share of the cell's height. */
const HAT_AT = 0.17;

/** A hat, shirt or trousers in its own colour. */
function wearPicture(
  scene: Phaser.Scene,
  e: Wear,
  x: number,
  y: number,
  at = HAT_AT,
) {
  const colour = Phaser.Display.Color.HexStringToColor(e.color).color;
  if (e.kind !== "hat") return wornShape(scene, e.kind, x, y, colour);
  const cell = hatCell("down", 0, playerBody());
  const ribbon = isGiftRibbon(e.id);
  return scene.add
    .image(
      x,
      y,
      ribbon
        ? ribbonHatKey(scene, e.id, hatById(e.id)!.color, cell.key)
        : cell.key,
    )
    .setOrigin(0.5, at)
    .setFlipX(cell.flip)
    .setScale(4)
    .setTint(ribbon ? 0xffffff : colour);
}

/** What the Items page remembers while the menu is up and between openings. */
export interface ItemsMemory {
  query: string;
  group: string | undefined;
  quality: Quality;
}

/**
 * The debug menu's Items page (note 146 G30): every item as an icon grid, a
 * search box over all groups, a group filter and give buttons. As the Hats page
 * it shows hats, shirts and trousers, and a tap puts one in the backpack.
 */
export class ItemsPage {
  private readonly grid: CellGrid;
  private items: Entry[] = [];
  private bar: { destroy(): void }[] = [];
  private detail: { destroy(): void }[] = [];
  /** A hidden text field, only to raise the keyboard on a touch screen. */
  private input: HTMLInputElement | undefined;

  constructor(
    private readonly scene: Phaser.Scene,
    private readonly state: GameState,
    private readonly memory: ItemsMemory,
    private readonly say: (text: string) => void,
    private readonly onEscape: () => void,
    private readonly wear = false,
  ) {
    this.grid = new CellGrid(scene, {
      x: ITEMS_X,
      y: GRID_Y,
      cols: COLS,
      bottom: BOTTOM,
      cells: () =>
        this.items.map((i) =>
          isWear(i)
            ? {
                art: (x: number, y: number) => wearPicture(scene, i, x, y),
              }
            : {
                item: i.id,
                count: state.inventory.count(this.idOf(i)),
                short: i.name,
              },
        ),
      onShow: () => this.drawDetail(),
      ...(wear ? { onPick: () => this.give(1) } : {}),
    });
    this.filter();
  }

  destroy(): void {
    this.grid.destroy();
    for (const o of [...this.bar.splice(0), ...this.detail.splice(0)])
      o.destroy();
    this.input?.remove();
    this.input = undefined;
  }

  /** Esc clears the search first. False when there was nothing to clear. */
  clear(): boolean {
    if (!this.memory.query) return false;
    this.setQuery("");
    return true;
  }

  /** A key on the page: typing searches, arrows move, Enter gives. */
  key(e: KeyboardEvent): void {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const arrows: Record<string, [number, number]> = {
      ArrowLeft: [-1, 0],
      ArrowRight: [1, 0],
      ArrowUp: [0, -1],
      ArrowDown: [0, 1],
    };
    const arrow = arrows[e.key];
    if (arrow) {
      if (e.shiftKey && arrow[0]) this.stepGroup(arrow[0]);
      else this.grid.move(...arrow);
    } else if (e.key === "Enter") this.give(e.shiftKey ? 10 : 1);
    else if (e.key === "Backspace")
      this.setQuery(this.memory.query.slice(0, -1));
    else if (e.key.length === 1 && e.key !== "`")
      this.setQuery(this.memory.query + e.key);
  }

  private setQuery(query: string): void {
    this.memory.query = query.slice(0, 24);
    if (this.input && this.input.value !== this.memory.query)
      this.input.value = this.memory.query;
    this.filter();
  }

  private owns(e: Wear): boolean {
    const w = this.state.wardrobe;
    return e.kind === "hat" ? w.has(e.id) : w.hasPiece(e.kind, e.id);
  }

  private all(): readonly Entry[] {
    return this.wear ? DEBUG_WEAR : allItems();
  }

  private stepGroup(step: number): void {
    const names = this.wear
      ? WEAR_GROUPS
      : [undefined, ...ITEM_GROUPS.filter((g) => this.sizeOf(g))];
    const at = names.indexOf(this.memory.group);
    this.memory.group = names[(at + step + names.length) % names.length];
    // Picking a group ends a search, which looks in all of them.
    this.setQuery("");
  }

  private sizeOf(group: string): number {
    return debugSearch(this.all(), "", group).length;
  }

  private filter(): void {
    this.items = debugSearch(this.all(), this.memory.query, this.memory.group);
    this.grid.reset();
    this.drawBar();
    this.grid.draw();
  }

  draw(): void {
    this.grid.draw();
  }

  private drawBar(): void {
    for (const o of this.bar.splice(0)) o.destroy();
    const { query, group } = this.memory;
    const box = inset(this.scene, ITEMS_X, BAR_Y, 244, 40).setInteractive();
    box.on("pointerup", (p: Phaser.Input.Pointer) => {
      if (p.wasTouch) this.openKeyboard();
    });
    const words = this.scene.add
      .text(
        ITEMS_X + 12,
        BAR_Y + 19,
        query
          ? `${query}_`
          : `Type to search all ${this.wear ? "clothes" : "items"}`,
        { ...TEXT.body, color: query ? INK.ink : INK.inkSoft },
      )
      .setOrigin(0, 0.5);
    const found = this.scene.add
      .text(ITEMS_X + 256, BAR_Y + 19, `${this.items.length} found`, TEXT.small)
      .setOrigin(0, 0.5);
    const name = this.scene.add
      .text(
        DETAIL_X + DETAIL_W / 2,
        BAR_Y + 19,
        query ? "All groups" : (group ?? "All groups"),
        TEXT.body,
      )
      .setOrigin(0.5);
    if (name.width > DETAIL_W - 108)
      name.setScale((DETAIL_W - 108) / name.width, 1);
    this.bar.push(
      box,
      words,
      found,
      name,
      button(this.scene, DETAIL_X, BAR_Y, 48, 40, "<", () =>
        this.later(() => this.stepGroup(-1)),
      ),
      button(this.scene, DETAIL_X + DETAIL_W - 48, BAR_Y, 48, 40, ">", () =>
        this.later(() => this.stepGroup(1)),
      ),
    );
    if (query)
      this.bar.push(
        button(this.scene, ITEMS_X + 328, BAR_Y, 56, 40, "Clear", () =>
          this.later(() => this.setQuery("")),
        ),
      );
  }

  /** A redraw destroys the button that asked for it, so wait for its event to end. */
  private later(run: () => void): void {
    this.scene.time.delayedCall(0, run);
  }

  private openKeyboard(): void {
    if (!this.input) {
      const input = document.createElement("input");
      input.type = "search";
      input.autocapitalize = "none";
      input.autocomplete = "off";
      input.setAttribute("aria-label", "Search items");
      input.style.cssText =
        "position:fixed;left:0;top:0;width:1px;height:1px;opacity:0;font-size:16px";
      // Kept from the game, so no key is taken twice or swallowed by a capture.
      input.addEventListener("keydown", (e) => {
        e.stopPropagation();
        if (e.key === "Escape") this.onEscape();
        else if (e.key === "Enter") input.blur();
      });
      input.addEventListener("input", () => this.setQuery(input.value));
      document.body.append(input);
      this.input = input;
    }
    this.input.value = this.memory.query;
    this.input.focus();
  }

  private idOf(item: Entry): string {
    return canHaveQuality(item.id)
      ? withQuality(item.id, this.memory.quality)
      : item.id;
  }

  /** Give the shown item; a stack is as much of one as still fits. */
  private give(n: number): void {
    const item = this.items[this.grid.shown];
    if (!item) return;
    if (isWear(item)) {
      const ok = giveWearNow(this.state, item.kind, item.id);
      audio.sfx(ok ? "ui.click" : "ui.error");
      this.say(ok ? `${item.name} given.` : "No room in the backpack.");
      return this.grid.draw();
    }
    const id = this.idOf(item);
    const count = Math.min(n, this.state.inventory.room(id));
    const ok = count > 0 && giveItem(this.state, id, count) === "ok";
    audio.sfx(ok ? "ui.click" : "ui.error");
    this.say(
      ok
        ? `${count} ${itemById(id)?.name ?? id} given.`
        : "No room in the backpack.",
    );
    this.grid.draw();
  }

  private drawWear(item: Wear): void {
    const w = this.state.wardrobe;
    const group = item.group.toLowerCase();
    const worn = w.wornOf(item.kind) === item.id;
    this.detail = detailPanel(this.scene, GRID_Y, BOTTOM, {
      title: item.name,
      about: `${worn ? "worn" : this.owns(item) ? "owned" : "not owned"}`,
      art: (x, y) => [wearPicture(this.scene, item, x + 32, y + 32)],
    });
    const rows: [string, () => void, string][] = [
      [
        `Wear this ${item.kind === "pants" ? "pair" : item.kind}`,
        () => wearNow(this.state, item.kind, item.id),
        `You wear the ${item.name}.`,
      ],
      [
        `Give all ${group}`,
        () => giveAllWear(this.state, item.kind),
        `All ${group} given.`,
      ],
      ["Take off", () => takeOffWear(this.state, item.kind), "Taken off."],
      [
        `Clear all ${group}`,
        () => clearWear(this.state, item.kind),
        `All ${group} cleared.`,
      ],
    ];
    rows.forEach(([text, run, said], i) =>
      this.detail.push(
        button(
          this.scene,
          DETAIL_X + 16,
          BOTTOM - 212 + i * 52,
          DETAIL_W - 32,
          44,
          text,
          () =>
            this.later(() => {
              run();
              this.say(said);
              this.grid.draw();
            }),
        ),
      ),
    );
  }

  private drawDetail(): void {
    for (const o of this.detail.splice(0)) o.destroy();
    const item = this.items[this.grid.shown];
    if (!item) {
      this.detail = [
        this.scene.add.text(
          DETAIL_X + 16,
          GRID_Y + 16,
          "Nothing found.",
          TEXT.body,
        ),
      ];
      return;
    }
    if (isWear(item)) return this.drawWear(item);
    const id = this.idOf(item);
    this.detail = detailPanel(this.scene, GRID_Y, BOTTOM, {
      item: id,
      title: itemById(id)?.name ?? item.name,
      about: `id: ${id}\nheld ${this.state.inventory.count(id)}\n${[item.group ?? "Other", ...gearLines(id)].join("\n")}`,
      aboutLines: 8,
    });
    const x = DETAIL_X + 16;
    const w = (DETAIL_W - 32 - 8) / 3;
    [
      ["Give 1", 1],
      ["Give 10", 10],
      ["Stack", STACK_SIZE],
    ].forEach(([text, n], i) => {
      this.detail.push(
        button(
          this.scene,
          x + i * (w + 4),
          BOTTOM - 56,
          w,
          44,
          text as string,
          () => this.later(() => this.give(n as number)),
        ),
      );
    });
    if (canHaveQuality(item.id))
      this.detail.push(
        button(
          this.scene,
          x,
          BOTTOM - 108,
          DETAIL_W - 32,
          44,
          `Quality: ${this.memory.quality}`,
          () =>
            this.later(() => {
              const at = QUALITIES.indexOf(this.memory.quality);
              this.memory.quality = QUALITIES[(at + 1) % QUALITIES.length]!;
              this.grid.draw();
            }),
        ),
      );
  }
}
