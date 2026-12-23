import { audio } from "../audio/engine";
import Phaser from "phaser";
import { hiddenTabs } from "../core/menupages";
import { isGuest } from "../net/session";
import type { GameState } from "../core/save";
import { escTaken } from "./escape";
import { STATE_KEY } from "./state";
import { closeButton, STRIP_H, tab } from "./ui-kit";

/** The tabs of the in-game menu, in Stardew's order (note 49). */
export const MENU_TABS = [
  { key: "pack", label: "Pack" },
  { key: "skills", label: "Skills" },
  { key: "social", label: "Social" },
  { key: "map", label: "Map" },
  { key: "crafting", label: "Craft" },
  { key: "animals", label: "Animals" },
  { key: "special", label: "Special" },
  { key: "collections", label: "Collect" },
  { key: "guide", label: "Guide" },
  { key: "options", label: "Options" },
  { key: "exit", label: "Exit" },
] as const;

export type MenuTab = (typeof MENU_TABS)[number]["key"];

/** What a tab scene may offer the menu that hosts it. */
interface TabHooks {
  /** True while the tab owns the keyboard (a key capture), so Esc, E and Page keys wait. */
  menuBusy?: () => boolean;
  /** Called before the menu closes, so the tab can save. */
  beforeMenuClose?: () => void;
}

const TAB_W = 72;
const TAB_GAP = 3;
/** The on tab runs to the panel's inner line: panel rows 0 to 9 are 40 units. */
const ON_H = STRIP_H + 40;
/** Off tabs stand on the frame, a pixel lower than the on tab's foot would be. */
const OFF_TOP = 4;
const OFF_BOTTOM = STRIP_H + 16;

/**
 * The tabbed in-game menu (note 49). It draws only the tab strip. Each tab is
 * its own scene, launched under the strip with `menuHost` set so its frame
 * leaves the top band alone. Esc or E closes, Page Up and Page Down switch.
 * The farm stays paused behind it, and so does the clock.
 */
export class MenuScene extends Phaser.Scene {
  private tab: MenuTab = "pack";
  /** The tabs shown: Animals and Special Items stay hidden until they have something (note 49). */
  private tabs: (typeof MENU_TABS)[number][] = [...MENU_TABS];
  private tabObjs: Phaser.GameObjects.GameObject[] = [];

  constructor() {
    super("menu");
  }

  init(data?: { tab?: MenuTab }): void {
    this.tab = MENU_TABS.some((t) => t.key === data?.tab)
      ? (data!.tab as MenuTab)
      : "pack";
    this.tabObjs = [];
    const g = this.registry.get(STATE_KEY) as GameState | undefined;
    const hide = g ? hiddenTabs(g, isGuest()) : [];
    this.tabs = MENU_TABS.filter((t) => !hide.includes(t.key));
    if (!this.tabs.some((t) => t.key === this.tab))
      this.tab = this.tabs[0]!.key;
  }

  create(): void {
    // A touch screen has no Esc: a close button ends the strip.
    closeButton(this, 872, 0, () => this.close());
    const kb = this.input.keyboard;
    kb?.on("keydown-ESC", () => {
      if (!escTaken(this)) this.close();
    });
    kb?.on("keydown-E", () => this.close());
    kb?.on("keydown-PAGE_UP", () => this.step(-1));
    kb?.on("keydown-PAGE_DOWN", () => this.step(1));
    this.events.once("shutdown", () => this.stopTab());
    this.launchTab();
  }

  /** The strip: the current tab opens into the panel (bottom at 40, the panel's rim), the others sit lower. */
  private drawTabs(): void {
    this.tabObjs.forEach((o) => o.destroy());
    this.tabObjs = [];
    this.tabs.forEach((t, i) => {
      const on = t.key === this.tab;
      const x = 8 + i * (TAB_W + TAB_GAP);
      const made = tab(
        this,
        x,
        on ? 0 : OFF_TOP,
        TAB_W,
        on ? ON_H : OFF_BOTTOM - OFF_TOP,
        t.label,
        on,
        // The hit area stays at least the old 36 units.
        on ? ON_H : 36,
        on ? 22 : (OFF_BOTTOM - OFF_TOP) / 2,
      );
      made.hit.on("pointerdown", () => this.show(t.key));
      this.tabObjs.push(made.hit, made.label);
    });
  }

  private hooks(): TabHooks {
    return this.scene.get(this.tab) as unknown as TabHooks;
  }

  private busy(): boolean {
    // A screen opened over the tab (the gallery shelf) pauses it and owns Esc.
    if (this.scene.isPaused(this.tab)) return true;
    return this.hooks().menuBusy?.() === true;
  }

  private show(tab: MenuTab): void {
    if (tab === this.tab || this.busy()) return;
    this.hooks().beforeMenuClose?.();
    audio.sfx("ui.tab");
    this.stopTab();
    this.tab = tab;
    this.launchTab();
  }

  private step(by: number): void {
    const i = this.tabs.findIndex((t) => t.key === this.tab);
    this.show(this.tabs[(i + by + this.tabs.length) % this.tabs.length]!.key);
  }

  /**
   * Stop the tab and take `menuHost` back. A scene keeps its last data, so the same screen opened on its
   * own later (the collections from the hat box) would have no title and no Close button.
   */
  private stopTab(): void {
    const { settings } = this.scene.get(this.tab).scene;
    this.scene.stop(this.tab);
    settings.data = {};
  }

  private launchTab(): void {
    this.scene.launch(this.tab, { menuHost: true });
    // Scenes draw in list order, and some tabs were registered before the farm:
    // put the tab above everything, then the strip above the tab.
    this.scene.bringToTop(this.tab);
    this.scene.bringToTop();
    this.drawTabs();
  }

  private close(): void {
    if (this.busy()) return;
    this.hooks().beforeMenuClose?.();
    this.stopTab();
    this.scene.stop();
    this.scene.resume("farm");
  }
}
