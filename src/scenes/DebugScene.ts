import Phaser from "phaser";
import type { GameState } from "../core/save";
import { footprintAt, placedFootprint } from "../core/placement";
import { siteOf } from "../core/animals";
import { cabinRect } from "../core/cabins";
import { farmTypeById, isFarmMap } from "../core/farmtypes";
import { debugBuildingTier } from "../core/debug";
import { ItemsPage, type ItemsMemory } from "./debug-items";
import {
  DEBUG_GROUPS,
  groupPage,
  here,
  type DebugHost,
  type FarmView,
  type GroupId,
  type Page,
  type RowsGroupId,
} from "./debug-pages";
import { iconKey } from "./art";
import { fitIcon } from "./icon-fit";
import { frame, Menu, hintLine } from "./panel";
import { STATE_KEY } from "./state";
import { button, COLOR, TEXT } from "./ui-kit";

/** The registry keys that keep the menu where it was left. */
const GROUP_KEY = "debugGroup";
const ITEMS_KEY = "debugItems";
const HATS_KEY = "debugHats";
const PAGE_X = 176;

/**
 * The dev-only debug menu (`42_debug_menu.md`), drawn over the paused farm.
 * It is registered only in dev builds. A side list of groups; the Items group
 * is a searchable grid (`debug-items.ts`), the rest are lists of rows
 * (`debug-pages.ts`).
 */
export class DebugScene extends Phaser.Scene {
  private state!: GameState;
  private message!: Phaser.GameObjects.Text;
  private money!: Phaser.GameObjects.Text;
  private hint!: ReturnType<typeof hintLine>;
  private group: GroupId = "items";
  /** The lists opened over the group's own, the last one shown. */
  private stack: Page[] = [];
  private menu: Menu | undefined;
  private itemsPage: ItemsPage | undefined;
  private side: { destroy(): void }[] = [];
  /** Something on the map changed, so closing the menu reloads it. */
  private rebuilt = false;
  private startGroup: GroupId | undefined;

  constructor() {
    super("debug");
  }

  init(data?: { group?: GroupId }): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.startGroup = data?.group;
    this.rebuilt = false;
    this.stack = [];
    this.side = [];
    this.menu = undefined;
    this.itemsPage = undefined;
  }

  create(): void {
    const { money, message } = frame(this, "Debug menu", () => this.back());
    this.money = money;
    this.message = message;
    this.hint = hintLine(this, "");
    const kb = this.input.keyboard;
    kb?.addCapture("TAB");
    kb?.on("keydown", (e: KeyboardEvent) => this.onKey(e));
    this.events.once("shutdown", () => {
      kb?.removeCapture("TAB");
      this.itemsPage?.destroy();
      this.itemsPage = undefined;
    });
    this.show(
      this.startGroup ??
        (this.registry.get(GROUP_KEY) as GroupId | undefined) ??
        "items",
    );
  }

  private onKey(e: KeyboardEvent): void {
    const step =
      e.key === "PageDown" || (e.key === "Tab" && !e.shiftKey)
        ? 1
        : e.key === "PageUp" || e.key === "Tab"
          ? -1
          : 0;
    if (step) {
      const n = DEBUG_GROUPS.length;
      const at = DEBUG_GROUPS.findIndex((g) => g.id === this.group);
      this.show(DEBUG_GROUPS[(at + step + n) % n]!.id);
    } else if (this.itemsPage) this.itemsPage.key(e);
    else if (e.key === "ArrowUp") this.menu?.move(-1);
    else if (e.key === "ArrowDown") this.menu?.move(1);
    else if (/^[1-5]$/.test(e.key)) this.menu?.press(Number(e.key) - 1);
  }

  /** Open a group at its first page. */
  private show(group: GroupId): void {
    this.group = group;
    this.registry.set(GROUP_KEY, group);
    this.stack = [];
    this.message.setText("");
    this.hint.setText(
      group === "items" || group === "hats"
        ? `Type: search   Enter: ${group === "hats" ? "wear" : "give"}   Tab: next group   Esc: clear, close`
        : "Arrows: move   1-5: press   Tab: next group   Esc: back, close",
    );
    this.drawSide();
    this.open();
  }

  /** Make the group's page, or the list on top of it, anew. */
  private open(): void {
    this.menu?.destroy();
    this.menu = undefined;
    this.itemsPage?.destroy();
    this.itemsPage = undefined;
    if (this.group === "items" || this.group === "hats") {
      const wear = this.group === "hats";
      const key = wear ? HATS_KEY : ITEMS_KEY;
      let memory = this.registry.get(key) as ItemsMemory | undefined;
      if (!memory) {
        const group = wear ? "Hats" : undefined;
        memory = { query: "", group, quality: "normal" };
        this.registry.set(key, memory);
      }
      this.itemsPage = new ItemsPage(
        this,
        this.state,
        memory,
        (text) => this.message.setText(text),
        () => this.back(),
        wear,
      );
    } else {
      const page = this.page();
      this.menu = new Menu(this, {
        x: PAGE_X,
        y: 82,
        w: 740,
        title: page.title,
      });
      this.menu.setFocus(true);
    }
    this.refresh();
  }

  private page(): Page {
    return (
      this.stack.at(-1) ?? groupPage(this.host(), this.group as RowsGroupId)
    );
  }

  private drawSide(): void {
    for (const o of this.side.splice(0)) o.destroy();
    DEBUG_GROUPS.forEach((g, i) => {
      const x = 44;
      const y = 80 + i * 37;
      this.side.push(
        button(this, x, y, 124, 36, "", () =>
          this.time.delayedCall(0, () => this.show(g.id)),
        ),
      );
      const key = iconKey(g.icon());
      if (key)
        this.side.push(fitIcon(this.add.image(x + 22, y + 17, key), key, 28));
      this.side.push(
        this.add.text(x + 44, y + 16, g.label, TEXT.body).setOrigin(0, 0.5),
      );
      if (g.id === this.group)
        this.side.push(
          this.add
            .rectangle(x, y, 124, 36, 0, 0)
            .setOrigin(0)
            .setStrokeStyle(4, COLOR.gold),
        );
    });
  }

  private host(): DebugHost {
    return {
      scene: this,
      state: this.state,
      say: (text) => this.say(text),
      push: (page) => {
        this.stack.push(page);
        this.message.setText("");
        this.time.delayedCall(0, () => this.open());
      },
      leaveFor: (data) => this.leaveFor(data),
      changed: () => (this.rebuilt = true),
      reload: () => this.leaveFor(here(this.host())),
      farm: () => this.scene.get("farm") as unknown as FarmView,
      replay: (id) => this.replay(id),
      items: (group) => {
        this.registry.set(ITEMS_KEY, { query: "", group, quality: "normal" });
        this.time.delayedCall(0, () => this.show("items"));
      },
    };
  }

  private replay(id: string): void {
    this.events.once("resume", () => this.scene.setVisible(true));
    this.scene.launch("heart-event", { id, replay: true, returnTo: "debug" });
    this.scene.bringToTop("heart-event");
    this.scene.setVisible(false);
    this.scene.pause();
  }

  /** Esc: clear the search, leave a list, or close the menu. */
  private back(): void {
    if (this.itemsPage?.clear()) return;
    if (this.stack.pop()) {
      this.message.setText("");
      this.open();
      return;
    }
    if (this.rebuilt) {
      this.reloadFarm();
      return;
    }
    this.scene.stop();
    this.scene.resume("farm");
  }

  private say(text: string): void {
    this.message.setText(text);
    // Deferred: the redraw destroys the button that may have called this.
    this.time.delayedCall(0, () => this.refresh());
  }

  private refresh(): void {
    this.money.setText(`Money ${this.state.money}g`);
    if (this.menu) this.menu.setRows(this.page().rows());
  }

  /** Reload the map in place, moving the player out of a building that now stands on them or is gone. */
  private reloadFarm(): void {
    const g = this.state;
    const farm = this.host().farm();
    const ts = farm.map.tileSize;
    const x = Math.floor(farm.pos.x / ts);
    const y = Math.floor(farm.pos.y / ts);
    const home = farmTypeById(g.farmType).map;
    for (const b of ["coop", "barn"] as const)
      if (farm.mapId === b && debugBuildingTier(g, b) === 0) {
        this.leaveFor({ map: home, entry: `from_${b}` });
        return;
      }
    const under = (r: { x: number; y: number; w: number; h: number }) =>
      x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h;
    const rects = (["coop", "barn", "stable"] as const).flatMap((b) => {
      const s = siteOf(g, b, farm.mapId);
      return s && debugBuildingTier(g, b) > 0 ? [footprintAt(b, s.x, s.y)] : [];
    });
    const silo = g.animals.silo
      ? placedFootprint(g, "silo", farm.mapId)
      : undefined;
    if (silo) rects.push(silo);
    for (const c of g.cabins?.cabins ?? []) rects.push(cabinRect(c));
    const at = { map: farm.mapId, entry: farm.entryName };
    this.leaveFor(
      isFarmMap(farm.mapId) && rects.some(under) ? at : { ...at, x, y },
    );
  }

  /** Close the menu and reload the farm scene on a map (as the Season jump does). */
  private leaveFor(data: {
    map: string;
    entry: string;
    x?: number;
    y?: number;
  }): void {
    this.scene.stop();
    this.scene.get("farm").scene.restart(data);
  }
}
