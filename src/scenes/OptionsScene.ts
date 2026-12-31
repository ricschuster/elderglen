import { partsFor, SCHEMES } from "../core/controlschemes";
import { controlLines } from "../core/lessons";
import { helpCard } from "./help-card";
import Phaser from "phaser";
import {
  ACTIONS,
  keyLabel,
  rebind,
  resetAction,
  resetAll,
  saveSettings,
  swapBinding,
  type Profile,
  type Settings,
} from "../core/bindings";
import {
  centreView,
  closeWindow,
  frame,
  isHosted,
  Menu,
  MESSAGE_Y,
  type Row,
  UI_SIZE_KEY,
  WORLD_ZOOM_KEY,
  hintLine,
  footWords,
} from "./panel";
import { takeEsc } from "./escape";
import { button, type UiButton } from "./ui-kit";
import { ASSIST_NAMES, type Assist } from "../core/fishing";
import { stepPercent, UI_MAX, UI_MIN, ZOOM_MAX, ZOOM_MIN } from "../core/view";
import { browserSettingsStore, loadDeviceSettings } from "./storage";
import { audio } from "../audio/engine";
import { currentSession, GuestSession, isGuest } from "../net/session";
import type { MarkName } from "../core/marks";
import credits from "../content/audio-credits.json";

export const PROFILE_NAMES: Record<Profile, string> = {
  desktop: "Desktop",
  touch: "Touch",
};

/**
 * The options screen, opened from the title (note 45 step 3). It holds the
 * view (world zoom, UI size and window mode, note 64) and the controls: the
 * profile, the touch scheme, and the desktop key list, which stand on a page of
 * their own behind one row (note 146 S5). Zoom and UI size apply at once, here
 * and in the farm.
 * Choosing a key row waits for the next key press; a key already in use asks
 * before it swaps. Changes apply at once and are saved when the screen closes.
 */
export class OptionsScene extends Phaser.Scene {
  private settings!: Settings;
  private menu!: Menu;
  private message!: Phaser.GameObjects.Text;
  private hint!: ReturnType<typeof hintLine>;
  /** Back to the list from the controls page; "Close" on the list itself. */
  private back!: UiButton;
  private page: "main" | "controls" = "main";
  /** The row of the list to come back to. */
  private mainCursor = 0;
  /** The action waiting for a key, if any. */
  private capturing: string | undefined;
  /** A key that is taken, waiting for the player to confirm the swap. */
  private clash: { action: string; other: string } | undefined;

  constructor() {
    super("options");
  }

  init(data?: { page?: "controls" }): void {
    this.page = data?.page ?? "main";
    this.mainCursor = 0;
    this.settings = loadDeviceSettings();
    this.capturing = undefined;
    this.clash = undefined;
  }

  create(): void {
    this.card = [];
    const { message, close } = frame(this, "Options", () => this.escape());
    this.message = message;
    // The menu page's key caps stand higher, so the line above them does too.
    if (isHosted(this)) message.setY(MESSAGE_Y - 5);
    this.say("");
    this.hint = hintLine(this, "");
    // One button at the foot: the frame's Close, or one of our own as a menu tab.
    this.back =
      close ?? button(this, 808, 448, 96, 44, "Back", () => this.escape());
    this.menu = new Menu(this, {
      x: 24,
      y: 64,
      w: 912,
      title: "",
      visible: 8,
    });
    this.menu.setFocus(true);
    this.showPage(this.page);
    const kb = this.input.keyboard;
    const idle = (f: () => void) => () => {
      if (!this.capturing && !this.clash) f();
    };
    kb?.on(
      "keydown-UP",
      idle(() => this.menu.move(-1)),
    );
    kb?.on(
      "keydown-DOWN",
      idle(() => this.menu.move(1)),
    );
    kb?.on(
      "keydown-LEFT",
      idle(() => this.menu.press(0)),
    );
    kb?.on(
      "keydown-RIGHT",
      idle(() => this.menu.press(1)),
    );
    kb?.on("keydown-ENTER", () => {
      if (this.clash) this.confirmSwap();
      else if (!this.capturing) this.menu.press(0);
    });
    kb?.on("keydown", (e: KeyboardEvent) => this.onKey(e));
  }

  private say(text: string): void {
    this.message.setText(
      text || "Changes are saved when you close this screen.",
    );
  }

  private label(id: string): string {
    return ACTIONS.find((a) => a.id === id)?.label ?? id;
  }

  /** Turn to the list or the controls page; the list keeps its selected row. */
  private showPage(page: "main" | "controls"): void {
    const controls = page === "controls";
    if (controls && this.page === "main") this.mainCursor = this.menu.cursor;
    this.page = page;
    this.menu.cursor = controls ? 0 : this.mainCursor;
    this.menu.setTitle(controls ? "Controls for this device" : "Settings");
    this.hint.setText(
      footWords(
        controls
          ? "Up and Down: move   Left and Right: choose, change or default   Enter: select   Esc: back"
          : "Up and Down: move   Left and Right: smaller or larger   Enter: select   Esc: close",
      ),
    );
    this.back.setLabel(controls ? "Back" : "Close");
    if (isHosted(this)) this.back.setVisible(controls);
    this.say("");
    this.refresh();
  }

  /**
   * The menu offers Esc to its tab first: true when this screen used it, to
   * leave a key prompt or the controls page.
   */
  menuEscape(): boolean {
    if (this.card.length > 0) {
      takeEsc(this);
      this.closeCard();
      return true;
    }
    if (!this.menuBusy() && this.page === "main") return false;
    takeEsc(this);
    this.escape();
    return true;
  }

  /** The menu asks before it closes or switches tab: a key capture owns Esc and E. */
  menuBusy(): boolean {
    return this.capturing !== undefined || this.clash !== undefined;
  }

  /** Save the device settings and, for a guest, tell the host the combat ones (note 109). */
  private persist(): void {
    saveSettings(browserSettingsStore, this.settings);
    const net = currentSession();
    if (net instanceof GuestSession)
      net.client.sendSettings({
        assist: this.settings.combatAssist,
        noCreatures: this.settings.noCreatures,
      });
  }

  /** The menu is closing: keep what was changed. */
  beforeMenuClose(): void {
    this.persist();
  }

  /** Esc backs out of a key prompt, then of the controls page, then closes. */
  private escape(): void {
    if (this.card.length > 0) return this.closeCard();
    if (this.capturing || this.clash) {
      this.capturing = undefined;
      this.clash = undefined;
      this.say("");
      return;
    }
    if (this.page === "controls") return this.showPage("main");
    this.close();
  }

  private startCapture(action: string): void {
    this.clash = undefined;
    this.capturing = action;
    this.say(`Press a key for "${this.label(action)}". Esc: cancel`);
  }

  private onKey(e: KeyboardEvent): void {
    if (!this.capturing || this.clash) return;
    e.preventDefault();
    if (e.code === "Escape") return;
    const action = this.capturing;
    const r = rebind(this.settings.bindings, action, e.code);
    if (r.kind === "ok") {
      this.settings.bindings = r.bindings;
      this.capturing = undefined;
      this.say(`${this.label(action)} is now ${keyLabel(e.code)}.`);
      this.refresh();
    } else if (r.kind === "reserved") {
      this.say(`${keyLabel(e.code)} cannot be used. Press another key.`);
    } else if (r.kind === "conflict") {
      this.capturing = undefined;
      this.clash = { action, other: r.with };
      this.say(
        `${keyLabel(e.code)} is used by "${this.label(r.with)}". Enter: swap   Esc: cancel`,
      );
    }
  }

  private confirmSwap(): void {
    const c = this.clash;
    if (!c) return;
    this.settings.bindings = swapBinding(
      this.settings.bindings,
      c.action,
      c.other,
    );
    this.clash = undefined;
    this.say(
      `Swapped: ${this.label(c.action)} is now ${keyLabel(this.settings.bindings[c.action] ?? "")}.`,
    );
    this.refresh();
  }

  private mark(on: boolean, text: string): string {
    return on ? `[${text}]` : text;
  }

  private refresh(): void {
    this.menu.setRows(
      this.page === "controls" ? this.controlRows() : this.mainRows(),
    );
  }

  /** A group's mark stands by its first row (note 167); the others stay in line with it. */
  private group(mark: MarkName, rows: Row[]): Row[] {
    return rows.map((row, i) => ({ ...row, icon: i === 0 ? mark : "" }));
  }

  private mainRows(): Row[] {
    const s = this.settings;
    const screen = this.group("screen", [
      this.percentRow("World zoom", "worldZoom", ZOOM_MIN, ZOOM_MAX),
      this.percentRow("UI size", "uiSize", UI_MIN, UI_MAX),
      ...this.windowRows(),
    ]);
    const sound = this.group("sound", this.soundRows());
    const game = this.group("game", [
      {
        label: "Fishing assist",
        detail: "bigger bar, calmer fish",
        buttons: ([0, 1, 2] as Assist[]).map((a) => ({
          toggle: true,
          text: this.mark(s.fishingAssist === a, ASSIST_NAMES[a]),
          run: () => {
            s.fishingAssist = a;
            this.refresh();
          },
        })),
      },
      {
        label: "Hints",
        detail: "your next goal, and lights to it",
        buttons: [true, false].map((on) => ({
          toggle: true,
          text: this.mark(s.hints === on, on ? "On" : "Off"),
          run: () => {
            s.hints = on;
            this.refresh();
          },
        })),
      },
      {
        label: "Combat assist",
        detail: "half damage, nothing lost",
        buttons: [false, true].map((on) => ({
          toggle: true,
          text: this.mark(s.combatAssist === on, on ? "On" : "Off"),
          run: () => {
            s.combatAssist = on;
            this.refresh();
          },
        })),
      },
      {
        label: "Creatures in the mine",
        detail: "turn them off to dig in peace",
        buttons: [false, true].map((off) => ({
          toggle: true,
          text: this.mark(s.noCreatures === off, off ? "None" : "Some"),
          run: () => {
            s.noCreatures = off;
            this.refresh();
          },
        })),
      },
      {
        label: "Prompts",
        detail: "what Action does, by the thing",
        buttons: [true, false].map((on) => ({
          toggle: true,
          text: this.mark(s.prompts === on, on ? "On" : "Off"),
          run: () => {
            s.prompts = on;
            this.refresh();
          },
        })),
      },
    ]);
    const controls = this.group("controls", [
      {
        label: "Controls for this device",
        detail: PROFILE_NAMES[s.profile],
        buttons: [{ text: "Open", run: () => this.showPage("controls") }],
      },
    ]);
    // A guest's farm is the host's, so there is nothing here for them to manage.
    const saves = isGuest()
      ? []
      : this.group("game", [
          {
            label: "Saves",
            detail: "copy, save to file, load, backups",
            buttons: [{ text: "Open", run: () => this.openSaves() }],
          },
        ]);
    return [...screen, ...sound, ...game, ...controls, ...saves];
  }

  /** The controls page: the profile, its hints box, and its schemes or keys. */
  private controlRows(): Row[] {
    const s = this.settings;
    const rows: Row[] = [
      {
        label: "Profile",
        buttons: (Object.keys(PROFILE_NAMES) as Profile[]).map((p) => ({
          text: this.mark(s.profile === p, PROFILE_NAMES[p]),
          run: () => {
            s.profile = p;
            this.capturing = undefined;
            this.clash = undefined;
            this.say("");
            this.refresh();
          },
        })),
      },
      {
        label: "Control hints",
        detail: "every control, on one card",
        buttons: [{ text: "Show", run: () => this.showCard() }],
      },
    ];
    if (s.profile === "touch") {
      for (const d of SCHEMES)
        rows.push({
          label: d.name,
          buttons: [
            {
              text: this.mark(s.touchScheme === d.id, "Use this"),
              run: () => {
                s.touchScheme = d.id;
                this.refresh();
              },
            },
          ],
        });
    } else {
      for (const a of ACTIONS) {
        rows.push({
          label: a.label,
          detail: keyLabel(s.bindings[a.id] ?? a.key),
          buttons: [
            { text: "Change", run: () => this.startCapture(a.id) },
            {
              text: "Default",
              run: () => {
                s.bindings = resetAction(s.bindings, a.id);
                this.say(`${a.label} is back to ${keyLabel(a.key)}.`);
                this.refresh();
              },
            },
          ],
        });
      }
      rows.push({
        label: "Reset all keys",
        buttons: [
          {
            text: "Reset",
            run: () => {
              s.bindings = resetAll();
              this.refresh();
            },
          },
        ],
      });
    }
    return this.group("controls", rows);
  }

  /** The card of controls over this screen (note 148). */
  private card: Phaser.GameObjects.GameObject[] = [];

  private showCard(): void {
    const s = this.settings;
    const lines = controlLines(
      s.profile === "touch"
        ? { touch: true, parts: partsFor(s.touchScheme, false) }
        : { touch: false, bindings: s.bindings },
    );
    this.card = helpCard(this, lines, 960, 540, () => this.closeCard());
  }

  private closeCard(): void {
    for (const o of this.card) o.destroy();
    this.card = [];
  }

  /** The Saves screen: over a running farm, or in place of this screen at the title. */
  private openSaves(): void {
    this.persist();
    if (!isHosted(this)) return void this.scene.start("saves");
    // The menu under it must not hear Esc or E, nor this screen its arrows.
    this.scene.pause("menu");
    this.scene.pause();
    this.scene.launch("saves", { from: "options" });
  }

  /** A setting in 5 percent steps: Left and Right press the two buttons. */
  private percentRow(
    label: string,
    key: "worldZoom" | "uiSize",
    min: number,
    max: number,
  ): Row {
    const change = (dir: 1 | -1) => () => {
      const next = stepPercent(this.settings[key], dir, min, max);
      this.settings[key] = next;
      this.registry.set(
        key === "worldZoom" ? WORLD_ZOOM_KEY : UI_SIZE_KEY,
        next,
      );
      // The UI size also scales this screen's box, so redraw it now.
      centreView(this);
      this.refresh();
    };
    return {
      label,
      detail: `${this.settings[key]}%`,
      buttons: [
        { text: "Smaller", run: change(-1), enabled: this.settings[key] > min },
        { text: "Larger", run: change(1), enabled: this.settings[key] < max },
      ],
    };
  }

  /** Which sound credit the "Sound credits" row shows next. */
  private creditAt = 0;

  /** Music, effects and ambient volume in steps of 10, mute, and the credits (note 107). */
  private soundRows(): Row[] {
    const a = this.settings.audio;
    const volume = (
      label: string,
      key: "musicVolume" | "sfxVolume" | "ambientVolume",
    ): Row => {
      const change = (dir: 1 | -1) => () => {
        a[key] = Math.min(100, Math.max(0, a[key] + dir * 10));
        audio.applySettings(a);
        this.persist();
        audio.sfx("ui.confirm");
        this.refresh();
      };
      return {
        label,
        detail: `${a[key]}%`,
        buttons: [
          { text: "Quieter", run: change(-1), enabled: a[key] > 0 },
          { text: "Louder", run: change(1), enabled: a[key] < 100 },
        ],
      };
    };
    return [
      volume("Music volume", "musicVolume"),
      volume("Effects volume", "sfxVolume"),
      volume("Ambient volume", "ambientVolume"),
      {
        label: "Sound",
        detail: "mute everything",
        buttons: [false, true].map((m) => ({
          toggle: true,
          text: this.mark(a.muted === m, m ? "Muted" : "On"),
          run: () => {
            a.muted = m;
            audio.applySettings(a);
            this.persist();
            this.refresh();
          },
        })),
      },
      {
        label: "Sound credits",
        detail: `${credits.credits.length} credits`,
        buttons: [
          {
            text: "Next",
            run: () => {
              const c =
                credits.credits[this.creditAt++ % credits.credits.length];
              if (c) this.say(`${c.title} by ${c.author} (${c.licence}).`);
            },
          },
        ],
      },
    ];
  }

  /**
   * Window mode as far as a browser can express it: Windowed and Fullscreen.
   * Borderless Windowed needs the desktop wrapper (note 64). The browser asks
   * for a tap or key press each time, so the mode is not saved.
   */
  private windowRows(): Row[] {
    if (!this.scale.fullscreen.available) return [];
    const full = this.scale.isFullscreen;
    return [
      {
        label: "Window mode",
        buttons: [
          {
            text: this.mark(!full, "Windowed"),
            run: () => {
              this.scale.stopFullscreen();
              this.time.delayedCall(250, () => this.refresh());
            },
          },
          {
            text: this.mark(full, "Fullscreen"),
            run: () => {
              this.scale.startFullscreen();
              this.time.delayedCall(250, () => this.refresh());
            },
          },
        ],
      },
    ];
  }

  private close(): void {
    this.persist();
    // As a tab of the in-game menu it closes back to the farm, not the title.
    if (isHosted(this)) return closeWindow(this);
    this.scene.start("title");
  }
}
