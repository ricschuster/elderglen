import { audio } from "../audio/engine";
import Phaser from "phaser";
import { loadDeviceSettings } from "./storage";
import { hiddenTabs } from "../core/menupages";
import { isGuest } from "../net/session";
import type { GameState } from "../core/save";
import { escTaken } from "./escape";
import { STATE_KEY } from "./state";
import { coverWorld } from "./panel";
import { closeButton, nameplate, tab, TAB_W, TEXT, tipBox } from "./ui-kit";

/** The tabs of the in-game menu, in Stardew's order (note 49). */
export const MENU_TABS = [
  { key: "pack", label: "Pack" },
  { key: "skills", label: "Skills" },
  { key: "social", label: "Social" },
  { key: "map", label: "Map" },
  { key: "crafting", label: "Crafting" },
  { key: "animals", label: "Animals" },
  { key: "special", label: "Special Items" },
  { key: "collections", label: "Collections" },
  { key: "guide", label: "Guide" },
  { key: "options", label: "Options" },
  { key: "exit", label: "Exit" },
] as const;

export type MenuTab = (typeof MENU_TABS)[number]["key"];

/** What a tab scene may offer the menu that hosts it. */
interface TabHooks {
  /** True while the tab owns the keyboard (a key capture), so Esc, E and Page keys wait. */
  menuBusy?: () => boolean;
  /** Offered Esc before the menu closes; true when the tab used it (a sub-page). */
  menuEscape?: () => boolean;
  /** Called before the menu closes, so the tab can save. */
  beforeMenuClose?: () => void;
}

const TAB_GAP = 4;
/** Clear of the panel's gold corner. */
const TABS_X = 32;
/** Where the open page's name plate ends: beside the close button. */
const NAME_RIGHT = 904;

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
  private tabObjs: { destroy(): void }[] = [];
  /** The name under the tab that the mouse is on. */
  private tip: { destroy(): void }[] = [];

  constructor() {
    super("menu");
  }

  init(data?: { tab?: MenuTab }): void {
    this.tab = MENU_TABS.some((t) => t.key === data?.tab)
      ? (data!.tab as MenuTab)
      : "pack";
    this.tabObjs = [];
    this.tip = [];
    const g = this.registry.get(STATE_KEY) as GameState | undefined;
    const hide = g ? hiddenTabs(g, isGuest()) : [];
    this.tabs = MENU_TABS.filter((t) => !hide.includes(t.key));
    if (!this.tabs.some((t) => t.key === this.tab))
      this.tab = this.tabs[0]!.key;
  }

  create(): void {
    // A touch screen has no Esc: a close button ends the strip.
    coverWorld(closeButton(this, 908, 2, () => this.close()));
    const kb = this.input.keyboard;
    kb?.on("keydown-ESC", () => {
      // A paused tab has a screen over it, which owns Esc.
      if (escTaken(this) || this.busyOver()) return;
      if (!this.hooks().menuEscape?.()) this.close();
    });
    kb?.on("keydown-E", () => this.close());
    // The map key turns to the Map page, and closes the menu from it.
    const { bindings } = loadDeviceSettings();
    kb?.on("keydown", (e: KeyboardEvent) => {
      if (e.code !== bindings.map || this.busy() || this.busyOver()) return;
      if (this.tab === "map") this.close();
      else this.show("map");
    });
    kb?.on("keydown-PAGE_UP", () => this.step(-1));
    kb?.on("keydown-PAGE_DOWN", () => this.step(1));
    this.events.once("shutdown", () => this.stopTab());
    this.launchTab();
  }

  /** The strip: an icon a page, the open one raised and joined to it, and the open page's name. */
  private drawTabs(): void {
    this.hideTip();
    this.tabObjs.forEach((o) => o.destroy());
    this.tabObjs = [];
    this.tabs.forEach((t, i) => {
      const x = TABS_X + i * (TAB_W + TAB_GAP);
      const made = tab(this, x, t.key, t.key === this.tab);
      made.hit.on("pointerdown", () => this.show(t.key));
      // A finger opens the page at once, and the plate names it.
      made.hit.on("pointerover", (p: Phaser.Input.Pointer) => {
        if (!p.wasTouch && t.key !== this.tab) this.showTip(x, t.label);
      });
      made.hit.on("pointerout", () => this.hideTip());
      this.tabObjs.push(...made.parts);
    });
    const open = this.tabs.find((t) => t.key === this.tab)!;
    this.tabObjs.push(...nameplate(this, NAME_RIGHT, 28, open.label));
  }

  private showTip(x: number, name: string): void {
    this.hideTip();
    const text = this.add
      .text(x + TAB_W / 2, 74, name, TEXT.body)
      .setOrigin(0.5)
      .setDepth(2);
    const w = Math.ceil((text.width + 32) / 8) * 8;
    const box = tipBox(this, x + TAB_W / 2 - w / 2, 56, w, 40).setDepth(1);
    this.tip = [box, text];
  }

  private hideTip(): void {
    this.tip.forEach((o) => o.destroy());
    this.tip = [];
  }

  private hooks(): TabHooks {
    return this.scene.get(this.tab) as unknown as TabHooks;
  }

  /** A screen opened over the tab (the gallery shelf) pauses it and owns Esc. */
  private busyOver(): boolean {
    return this.scene.isPaused(this.tab);
  }

  private busy(): boolean {
    if (this.busyOver()) return true;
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
