import { audio } from "../audio/engine";
import Phaser from "phaser";
import { hiddenTabs } from "../core/menupages";
import { isGuest } from "../net/session";
import type { GameState } from "../core/save";
import { escTaken } from "./escape";
import { STATE_KEY } from "./state";
import { TEXT } from "./ui-kit";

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
const TAB_H = 40;
const TAB_GAP = 3;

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
  private boxes: Phaser.GameObjects.Rectangle[] = [];

  constructor() {
    super("menu");
  }

  init(data?: { tab?: MenuTab }): void {
    this.tab = MENU_TABS.some((t) => t.key === data?.tab)
      ? (data!.tab as MenuTab)
      : "pack";
    this.boxes = [];
    const g = this.registry.get(STATE_KEY) as GameState | undefined;
    const hide = g ? hiddenTabs(g, isGuest()) : [];
    this.tabs = MENU_TABS.filter((t) => !hide.includes(t.key));
    if (!this.tabs.some((t) => t.key === this.tab))
      this.tab = this.tabs[0]!.key;
  }

  create(): void {
    const left = 8;
    this.tabs.forEach((t, i) => {
      const x = left + i * (TAB_W + TAB_GAP);
      const box = this.add
        .rectangle(x, 4, TAB_W, TAB_H, 0x2f4a35, 1)
        .setOrigin(0)
        .setStrokeStyle(2, 0xffffff, 0.6)
        .setInteractive({ useHandCursor: true })
        .setDepth(10);
      box.on("pointerdown", () => this.show(t.key));
      this.add
        .text(x + TAB_W / 2, 4 + TAB_H / 2, t.label, {
          ...TEXT.body,
          color: "#ffffff",
        })
        .setOrigin(0.5)
        .setDepth(11);
      this.boxes.push(box);
    });
    // A touch screen has no Esc: a Close button ends the strip.
    this.add
      .rectangle(888, 4, 64, TAB_H, 0xa0482e, 1)
      .setOrigin(0)
      .setStrokeStyle(2, 0xffffff, 0.8)
      .setInteractive({ useHandCursor: true })
      .setDepth(10)
      .on("pointerdown", () => this.close());
    this.add
      .text(920, 4 + TAB_H / 2, "X", { ...TEXT.body, color: "#ffffff" })
      .setOrigin(0.5)
      .setDepth(11);
    const kb = this.input.keyboard;
    kb?.on("keydown-ESC", () => {
      if (!escTaken(this)) this.close();
    });
    kb?.on("keydown-E", () => this.close());
    kb?.on("keydown-PAGE_UP", () => this.step(-1));
    kb?.on("keydown-PAGE_DOWN", () => this.step(1));
    this.events.once("shutdown", () => this.scene.stop(this.tab));
    this.launchTab();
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
    this.scene.stop(this.tab);
    this.tab = tab;
    this.launchTab();
  }

  private step(by: number): void {
    const i = this.tabs.findIndex((t) => t.key === this.tab);
    this.show(this.tabs[(i + by + this.tabs.length) % this.tabs.length]!.key);
  }

  private launchTab(): void {
    this.scene.launch(this.tab, { menuHost: true });
    // Scenes draw in list order, and some tabs were registered before the farm:
    // put the tab above everything, then the strip above the tab.
    this.scene.bringToTop(this.tab);
    this.scene.bringToTop();
    this.boxes.forEach((b, i) => {
      const on = this.tabs[i]!.key === this.tab;
      b.setFillStyle(on ? 0xa0482e : 0x2f4a35, 1);
      b.setStrokeStyle(on ? 3 : 2, 0xffffff, on ? 1 : 0.6);
    });
  }

  private close(): void {
    if (this.busy()) return;
    this.hooks().beforeMenuClose?.();
    this.scene.stop(this.tab);
    this.scene.stop();
    this.scene.resume("farm");
  }
}
