import Phaser from "phaser";
import { audio } from "../audio/engine";
import { DEBUG_TOOLS } from "../core/debugtools";
import { hasButtons } from "../core/controlschemes";
import { heldAt, rowOf, TOOLBAR_SIZE, type Held } from "../core/toolbar";
import { SLOT_COUNT } from "../core/inventory";
import { BAR_MARGIN, barWidth, COL_PAD, SLOT_BIG } from "../core/view";
import { iconKey as itemIcon, TOOL_ICONS, toolTierKey } from "./art";
import { QUALITY_TINT, splitQuality } from "../core/quality";
import { itemById } from "../core/items";
import type { GameState } from "../core/save";
import { weaponById } from "../core/combat";
import type { Settings } from "../core/bindings";
import { desktopHint } from "./controls";
import { HudPanel, PANEL_BOTTOM, PANEL_LEFT_BASE } from "./hudpanel";
import { itemTip, type ItemTip } from "../core/itemtip";
import { canFraction, canWaterLine } from "../core/canwater";
import { Tooltip } from "./tooltip";
import { toolAway, type Upgradable } from "../core/upgrades";
import {
  INK,
  inset,
  resizeBox,
  slot as kitSlot,
  TEXT,
  tipBox,
  type UiSlot,
} from "./ui-kit";

/** Text on the dark world: light with a one pixel dark outline (note 124 call 8). */
const WORLD_TEXT = {
  color: INK.light,
  stroke: INK.outline,
  strokeThickness: 2,
} as const;
/** The thin rim of the toolbar strip around the slots, in HUD units. */
const RIM = 4;
/** The slot the HUD is first drawn for; `layout` resizes it (note 102). */
const SLOT = SLOT_BIG;
const GAP = 4;
// Layout is drawn for a 960 by 540 window, then each object is shifted by its
// anchor when the real window size is known (`layout`).
const BASE_W = 960;
const BASE_H = 540;
/** Touch: the toolbar is a column down the left edge, with the map drawn beside it. */
const COL_X = COL_PAD;
const COL_TOP = COL_PAD;
/** The column width the side readouts are first placed for (the big slot). */
const COL_W_BIG = SLOT_BIG + 2 * COL_X;
/** A drag moves the column when the finger travels this far, in HUD units. */
const DRAG_MIN = 6;
const USE_R = 52;
const EAT_R = 36;

/** Short text for a slot, until the art pass gives items icons. */
function caption(held: Held, g: GameState): string {
  if (held.kind === "tool") {
    // The icon and its tooltip name the tool and its tier; only "away" needs words.
    return toolAway(g, held.tool) ? "(smithy)" : "";
  }
  if (held.kind === "empty") return "";
  const weapon = weaponById(held.id);
  if (weapon) return weapon.short;
  return String(held.count);
}

/**
 * The on-screen interface: a status readout, the toolbar and a use button. It
 * draws from the game state and reports taps through two callbacks. Every
 * object here belongs to the UI camera.
 */
export class Hud {
  readonly objects: Phaser.GameObjects.GameObject[] = [];
  private readonly status: Phaser.GameObjects.Text;
  private readonly message: Phaser.GameObjects.Text;
  private readonly panel: HudPanel;
  private readonly hint: Phaser.GameObjects.Text;
  private readonly hintBox: Phaser.GameObjects.NineSlice;
  private readonly strip: Phaser.GameObjects.NineSlice;
  private readonly slotUis: UiSlot[] = [];
  private readonly slots: Phaser.GameObjects.Rectangle[] = [];
  private readonly captions: Phaser.GameObjects.Text[] = [];
  /** The can's water bar under its icon: a dark track and a blue fill per slot (note 103). */
  private readonly meters: {
    back: Phaser.GameObjects.Rectangle;
    fill: Phaser.GameObjects.Rectangle;
  }[] = [];
  private readonly icons: Phaser.GameObjects.Image[] = [];
  private readonly heldName: Phaser.GameObjects.Text;
  private readonly rowButton: Phaser.GameObjects.Rectangle;
  private readonly rowText: Phaser.GameObjects.Text;
  private usePressed = false;
  private useParts: Phaser.GameObjects.GameObject[] = [];
  private actionParts: Phaser.GameObjects.GameObject[] = [];
  private useLabel?: Phaser.GameObjects.Text;
  private buttonKey = "";
  /** Objects shifted with a window edge, and where they sit in the base layout. */
  private readonly pinned: {
    o: Phaser.GameObjects.Components.Transform;
    x: number;
    y: number;
    h: "l" | "c" | "r";
    v: "t" | "b";
  }[] = [];
  /** The HUD's size in its own units, and its scale on screen. */
  private uw = BASE_W;
  private uh = BASE_H;
  private scale = 1;
  /** The touch profile shows the on-screen buttons; desktop does not. */
  private readonly touch: boolean;
  /** Which row of backpack slots the bar is showing. */
  private row = 0;
  private hintsOn = true;
  /** Touch column: the first slot position shown, and how many fit. */
  private scrollTop = 0;
  private visibleCount = 1;
  private lastAt = -1;
  /** Desktop bar slot size in HUD units (note 102): 64, or 44 in a small window. */
  private slot = SLOT;
  /** Touch: how far the column width has moved from COL_W_BIG so far. */
  private colShifted = COL_W_BIG;
  private sideObjects: Phaser.GameObjects.Components.Transform[] = [];
  private readonly tooltip: Tooltip;
  private lastState: GameState | undefined;
  private lastMessage = "";
  private drag: { y: number; top: number; moved: boolean } | undefined;

  constructor(
    scene: Phaser.Scene,
    onSelect: (index: number) => void,
    onUse: () => void,
    onAction: () => void,
    onSkills: () => void,
    onCraft: () => void,
    onHats: () => void,
    onJournal: () => void,
    onRow: () => void,
    onDebug: (() => void) | undefined,
    settings: Settings,
  ) {
    this.touch = settings.profile === "touch";
    const ox = this.touch ? COL_W_BIG : 0;
    this.status = scene.add.text(16 + ox, 16, "", {
      ...TEXT.title,
      ...WORLD_TEXT,
    });
    // The hint sits in a tooltip box so it reads over any ground.
    this.hint = scene.add.text(32 + ox, 124, "", TEXT.body);
    this.hintBox = tipBox(scene, 16 + ox, 112, 40, 40);
    this.strip = inset(scene, 0, 0, 40, 40).setAlpha(0.85);
    this.hintBox.setDepth(0);
    this.hint.setDepth(1);
    // The hint is for a keyboard; touch has the stick and the buttons, and
    // desktop has no on-screen buttons (note 45).
    this.hint.setText(this.touch ? "" : desktopHint(settings.bindings));
    this.hintsOn = settings.showHints && !this.touch;
    this.showHint();
    this.message = scene.add.text(16 + ox, 84, "", {
      ...TEXT.body,
      ...WORLD_TEXT,
    });
    // Clock panel, energy and health bars (note 102).
    this.panel = new HudPanel(
      scene,
      this.touch,
      hasButtons(settings.touchScheme),
      USE_R,
    );
    this.objects.push(...this.panel.objects);
    this.objects.push(
      this.strip,
      this.status,
      this.hintBox,
      this.hint,
      this.message,
    );
    this.sideObjects = [this.status, this.hintBox, this.hint, this.message];

    const BAR_W = barWidth(SLOT);
    const BAR_Y = BASE_H - SLOT - BAR_MARGIN;
    const left = (BASE_W - BAR_W) / 2;
    this.heldName = scene.add
      .text(BASE_W / 2, BAR_Y - 14, "", { ...TEXT.body, ...WORLD_TEXT })
      .setOrigin(0.5, 1);
    this.objects.push(this.heldName);
    this.tooltip = new Tooltip(scene);
    this.objects.push(...this.tooltip.objects);
    for (let i = 0; i < TOOLBAR_SIZE; i++) {
      const x = left + i * (SLOT + GAP);
      const ui = kitSlot(scene, x, BAR_Y, "empty", SLOT / 16);
      const box = ui.hit;
      if (this.touch) {
        // A tap selects; a drag along the column scrolls it.
        box.on("pointerdown", (p: Phaser.Input.Pointer) => {
          this.drag = { y: p.y, top: this.scrollTop, moved: false };
        });
        box.on("pointerup", () => {
          const d = this.drag;
          this.drag = undefined;
          if (d && !d.moved) onSelect(this.indexOf(i));
        });
        box.on("pointerupoutside", () => (this.drag = undefined));
      } else box.on("pointerdown", () => onSelect(this.indexOf(i)));
      // Stack counts: the number style, light with a dark outline, in the slot's corner.
      const text = scene.add
        .text(x + SLOT - 5, BAR_Y + SLOT - 3, "", {
          ...TEXT.number,
          ...WORLD_TEXT,
          align: "right",
          wordWrap: { width: SLOT - 4 },
        })
        .setOrigin(1, 1);
      const icon = scene.add
        .image(x + SLOT / 2, BAR_Y + SLOT / 2, TOOL_ICONS.hoe)
        .setVisible(false);
      this.tooltip.attach(
        box,
        () => {
          const g = this.lastState;
          if (!g) return undefined;
          const held = heldAt(g, this.indexOf(i));
          if (held.kind === "empty") return undefined;
          return held.kind === "tool"
            ? itemTip(
                `tool:${held.tool}`,
                g.toolTiers[held.tool as Upgradable],
                held.tool === "can" ? canWaterLine(g) : undefined,
              )
            : itemTip(held.id);
        },
        () => ({ w: this.uw, h: this.uh }),
      );
      this.slots.push(box);
      this.slotUis.push(ui);
      this.captions.push(text);
      this.icons.push(icon);
      const back = scene.add
        .rectangle(x, BAR_Y, SLOT - 8, 4, 0x000000, 0.7)
        .setOrigin(0)
        .setVisible(false);
      const fill = scene.add
        .rectangle(x, BAR_Y, SLOT - 8, 4, 0x4aa8ff)
        .setOrigin(0)
        .setVisible(false);
      this.meters.push({ back, fill });
      this.objects.push(ui.img, box, icon, text, back, fill);
    }

    if (this.touch)
      scene.input.on("pointermove", (p: Phaser.Input.Pointer) => {
        const d = this.drag;
        if (!d || !p.isDown) return;
        const dy = (p.y - d.y) / this.scale;
        if (Math.abs(dy) < DRAG_MIN && !d.moved) return;
        d.moved = true;
        this.scrollTop = d.top - Math.round(dy / this.step());
      });
    // On touch the Row button sits at the foot of the column, beside it.
    const rowX = this.touch ? COL_W_BIG + 8 : left;
    const rowY = this.touch ? BASE_H - 48 : BAR_Y - 46;
    this.rowButton = scene.add
      .rectangle(rowX, rowY, 90, 40, 0x000000, 0.5)
      .setOrigin(0)
      .setStrokeStyle(2, 0xffffff, 0.5)
      .setInteractive({ useHandCursor: true })
      .on("pointerdown", onRow);
    this.rowText = scene.add
      .text(rowX + 45, rowY + 20, "Row", {
        ...TEXT.body,
        color: "#ffffff",
      })
      .setOrigin(0.5);
    this.objects.push(this.rowButton, this.rowText);

    const use = scene.add
      .circle(BASE_W - USE_R - 24, BAR_Y - USE_R - 16, USE_R, 0xf2d16b, 0.45)
      .setStrokeStyle(3, 0xffffff, 0.7)
      .setInteractive({ useHandCursor: true });
    use.on("pointerdown", () => {
      this.usePressed = true;
      onUse();
    });
    // Holding the button repeats the swing (`43_wood_source.md`).
    for (const up of ["pointerup", "pointerout", "pointerupoutside"])
      use.on(up, () => (this.usePressed = false));
    const useText = scene.add
      .text(use.x, use.y, "Use", { ...TEXT.body, color: "#ffffff" })
      .setOrigin(0.5);
    const eat = scene.add
      .circle(use.x, use.y - USE_R - 44, EAT_R, 0x8fd18a, 0.45)
      .setStrokeStyle(3, 0xffffff, 0.7)
      .setInteractive({ useHandCursor: true });
    eat.on("pointerdown", onAction);
    const eatText = scene.add
      .text(eat.x, eat.y, "Action", { ...TEXT.body, color: "#ffffff" })
      .setOrigin(0.5);
    const skills = scene.add
      .rectangle(BASE_W - 16 - 90, 16, 90, 40, 0x000000, 0.5)
      .setOrigin(0)
      .setStrokeStyle(2, 0xffffff, 0.5)
      .setInteractive({ useHandCursor: true });
    skills.on("pointerdown", onSkills);
    const skillsText = scene.add
      .text(skills.x + 45, 36, "Menu", { ...TEXT.body, color: "#ffffff" })
      .setOrigin(0.5);
    const craft = scene.add
      .rectangle(skills.x - 96, 16, 90, 40, 0x000000, 0.5)
      .setOrigin(0)
      .setStrokeStyle(2, 0xffffff, 0.5)
      .setInteractive({ useHandCursor: true });
    craft.on("pointerdown", onCraft);
    const craftText = scene.add
      .text(craft.x + 45, 36, "Craft", { ...TEXT.body, color: "#ffffff" })
      .setOrigin(0.5);
    const hats = scene.add
      .rectangle(craft.x - 96, 16, 90, 40, 0x000000, 0.5)
      .setOrigin(0)
      .setStrokeStyle(2, 0xffffff, 0.5)
      .setInteractive({ useHandCursor: true });
    hats.on("pointerdown", onHats);
    const hatsText = scene.add
      .text(hats.x + 45, 36, "Hats", { ...TEXT.body, color: "#ffffff" })
      .setOrigin(0.5);
    const journal = scene.add
      .rectangle(hats.x - 96, 16, 90, 40, 0x000000, 0.5)
      .setOrigin(0)
      .setStrokeStyle(2, 0xffffff, 0.5)
      .setInteractive({ useHandCursor: true });
    journal.on("pointerdown", onJournal);
    const journalText = scene.add
      .text(journal.x + 45, 36, "Journal", {
        ...TEXT.body,
        color: "#ffffff",
      })
      .setOrigin(0.5);
    if (this.touch) {
      // Menu and Journal stack under the clock panel; Craft and Hats sit beside it.
      const put = (
        r: Phaser.GameObjects.Rectangle,
        t: Phaser.GameObjects.Text,
        x: number,
        y: number,
      ) => {
        r.setPosition(x, y);
        t.setPosition(x + 45, y + 20);
      };
      const colX = PANEL_LEFT_BASE + 86;
      put(skills, skillsText, colX, PANEL_BOTTOM + 52);
      put(journal, journalText, colX, PANEL_BOTTOM + 8);
      put(craft, craftText, PANEL_LEFT_BASE - 96, 16);
      put(hats, hatsText, PANEL_LEFT_BASE - 192, 16);
    }
    this.objects.push(
      journal,
      journalText,
      use,
      useText,
      eat,
      eatText,
      skills,
      skillsText,
      craft,
      craftText,
      hats,
      hatsText,
    );
    if (this.touch) {
      // The column is placed from the top in `update`; only these ride the foot.
      this.heldName.setOrigin(0, 1).setPosition(COL_W_BIG + 8, BASE_H - 56);
      this.pin("l", "b", [this.heldName, this.rowButton, this.rowText]);
    }
    this.pin("r", "b", [use, useText, eat, eatText]);
    this.pin("r", "t", [
      skills,
      skillsText,
      craft,
      craftText,
      hats,
      hatsText,
      journal,
      journalText,
    ]);
    // Which buttons show depends on the scheme and, for the weapon schemes, on
    // the held item (note 27). Tap-to-move has none: a tap uses the held tool
    // and every Action job has a tap target.
    this.useParts = [use, useText];
    this.actionParts = [eat, eatText];
    this.useLabel = useText;
    this.setButtons(false, false, false);
    if (!this.touch)
      for (const o of [
        use,
        useText,
        eat,
        eatText,
        skills,
        skillsText,
        craft,
        craftText,
        hats,
        hatsText,
        journal,
        journalText,
      ])
        o.setVisible(false).disableInteractive();
    // Dev builds only: the debug menu's touch button (`42_debug_menu.md`).
    if (onDebug && this.touch && DEBUG_TOOLS) {
      const dbg = scene.add
        .rectangle(
          skills.x,
          this.touch ? PANEL_BOTTOM + 96 : 64,
          90,
          40,
          0x000000,
          0.5,
        )
        .setOrigin(0)
        .setStrokeStyle(2, 0xffffff, 0.5)
        .setInteractive({ useHandCursor: true });
      dbg.on("pointerdown", onDebug);
      const dbgText = scene.add
        .text(dbg.x + 45, dbg.y + 20, "DBG", {
          ...TEXT.body,
          color: "#ffffff",
        })
        .setOrigin(0.5);
      this.objects.push(dbg, dbgText);
      this.pin("r", "t", [dbg, dbgText]);
    }
  }

  /** Anchor objects to the horizontal centre or right, and top or bottom. */
  private pin(
    h: "l" | "c" | "r",
    v: "t" | "b",
    list: Phaser.GameObjects.Components.Transform[],
  ): void {
    for (const o of list) this.pinned.push({ o, x: o.x, y: o.y, h, v });
  }

  /**
   * Lay the HUD out in a window of `uw` by `uh` HUD units, shown at `scale`.
   * The status readout stays top left; the toolbar sits bottom centre, the
   * buttons bottom right and top right.
   */
  layout(uw: number, uh: number, scale: number, slot = SLOT): void {
    this.slot = slot;
    const shift = this.touch ? this.colW() - this.colShifted : 0;
    this.colShifted += shift;
    if (shift !== 0) for (const o of this.sideObjects) o.x += shift;
    this.uw = uw;
    this.uh = uh;
    this.scale = scale;
    const dx = uw - BASE_W;
    const dy = uh - BASE_H;
    this.panel.layout(uw, uh);
    this.visibleCount = Math.max(
      1,
      Math.floor((uh - 2 * COL_TOP + GAP) / this.step()),
    );
    for (const p of this.pinned) {
      const edge =
        p.h === "l"
          ? this.touch
            ? this.colShifted - COL_W_BIG
            : 0
          : p.h === "c"
            ? dx / 2
            : dx;
      p.o.x = p.x + edge;
      p.o.y = p.y + (p.v === "b" ? dy : 0);
    }
    if (!this.touch) this.placeBar();
  }

  /** Desktop: size and place the bottom bar for the slot size and window. */
  private placeBar(): void {
    const s = this.slot;
    const left = (this.uw - barWidth(s)) / 2;
    const barY = this.uh - s - BAR_MARGIN;
    this.heldName.setPosition(this.uw / 2, barY - 14);
    this.rowButton.setPosition(left, barY - 46);
    this.rowText.setPosition(left + 45, barY - 26);
    this.strip.setPosition(left - RIM, barY - RIM);
    resizeBox(this.strip, barWidth(s) + 2 * RIM, s + 2 * RIM);
    this.slotUis.forEach((ui, i) => {
      const x = left + i * (s + GAP);
      ui.move(x, barY, s / 16);
      this.captions[i]!.setPosition(x + s - 5, barY + s - 3).setWordWrapWidth(
        s - 4,
      );
      const d = Math.round(s * 0.75);
      this.icons[i]!.setPosition(x + s / 2, barY + s / 2).setDisplaySize(d, d);
    });
  }

  /** Touch column: the slot step and the column width for the slot size. */
  private step(): number {
    return this.slot + GAP;
  }

  private colW(): number {
    return this.slot + 2 * COL_X;
  }

  /** Show or hide the control hint box. Touch has no keyboard hint. */
  setHintsShown(on: boolean): void {
    this.hintsOn = on && !this.touch;
    this.showHint();
  }

  private showHint(): void {
    const on = this.hintsOn;
    this.hint.setVisible(on);
    this.hintBox.setVisible(on);
    resizeBox(this.hintBox, this.hint.width + 32, this.hint.height + 24);
  }

  /** Screen pixels the toolbar column takes from the left edge: touch only. */
  insetLeft(scale: number): number {
    return this.touch ? this.colW() * scale : 0;
  }

  /** Show or hide the Use and Action buttons (touch only; desktop has none). */
  setButtons(use: boolean, action: boolean, one: boolean): void {
    const key = `${use}${action}${one}`;
    if (!this.touch || key === this.buttonKey) return;
    this.buttonKey = key;
    const set = (parts: Phaser.GameObjects.GameObject[], on: boolean): void => {
      for (const o of parts) {
        const g = o as Phaser.GameObjects.GameObject & {
          setVisible(v: boolean): unknown;
        };
        g.setVisible(on);
        if (o.input) o.input.enabled = on;
      }
    };
    set(this.useParts, use);
    set(this.actionParts, action);
    this.useLabel?.setText(one ? "Do" : "Use");
  }

  /** True while a finger or the mouse holds the Use button. */
  get useHeld(): boolean {
    return this.usePressed;
  }

  /** The toolbar index that bar slot i stands for, given the row shown. */
  private indexOf(i: number): number {
    return i + this.row * SLOT_COUNT;
  }

  /** Show a tip near a screen point (the world's hover and long press, such as over a chest). */
  showTipAt(tip: ItemTip, sx: number, sy: number): void {
    this.tooltip.show(
      tip,
      { x: sx / this.scale, y: sy / this.scale - 8, w: 0, h: 24 },
      { w: this.uw, h: this.uh },
    );
  }

  /** Show a tip above a screen box (for example a tile), kept on screen. */
  showTipOver(
    tip: ItemTip,
    box: { x: number; y: number; w: number; h: number },
  ): void {
    this.tooltip.show(
      tip,
      {
        x: box.x / this.scale,
        y: box.y / this.scale,
        w: box.w / this.scale,
        h: box.h / this.scale,
      },
      { w: this.uw, h: this.uh },
    );
  }

  hideTip(): void {
    this.tooltip.hide();
  }

  /** True if a screen point falls on the toolbar, which owns its touches. */
  covers(x: number, y: number): boolean {
    const ux = x / this.scale;
    const uy = y / this.scale;
    // On touch the whole left strip is the toolbar's; the map starts beside it.
    if (this.touch) return ux <= this.colW();
    const bar = barWidth(this.slot);
    const left = (this.uw - bar) / 2;
    return (
      uy >= this.uh - this.slot - BAR_MARGIN && ux >= left && ux <= left + bar
    );
  }

  update(
    g: GameState,
    selected: number,
    message: string,
    showHealth = false,
    note = "",
  ): void {
    this.lastState = g;
    this.panel.update(g, showHealth);
    this.status.setText(note);
    this.message.setText(message);
    // A new line of news chimes, unless the action that made it already made a sound.
    if (message !== this.lastMessage && message !== "" && audio.quietFor(300))
      audio.sfx("ui.notify");
    this.lastMessage = message;
    const now = heldAt(g, selected);
    this.heldName.setText(
      now.kind === "item" ? (itemById(now.id)?.name ?? now.id) : "",
    );
    this.row = rowOf(selected);
    const multiRow = g.inventory.size > SLOT_COUNT;
    this.rowButton.setVisible(multiRow && this.touch);
    this.rowText.setVisible(multiRow && this.touch);
    // Tools are ordinary pack stacks, so every row shows the same twelve slots.
    const order: number[] = [];
    for (let i = 0; i < this.slots.length; i++) order.push(i);
    if (this.touch) {
      // Keep the held slot in view, then clamp the scroll to the column.
      const at = order.indexOf(
        this.slots.findIndex((_, i) => this.indexOf(i) === selected),
      );
      if (at >= 0 && at !== this.lastAt) {
        if (at < this.scrollTop) this.scrollTop = at;
        if (at >= this.scrollTop + this.visibleCount)
          this.scrollTop = at - this.visibleCount + 1;
      }
      this.lastAt = at;
      const most = Math.max(0, order.length - this.visibleCount);
      this.scrollTop = Math.min(most, Math.max(0, this.scrollTop));
    }
    if (this.touch) {
      const n = Math.min(this.visibleCount, order.length);
      this.strip.setPosition(COL_X - RIM, COL_TOP - RIM);
      resizeBox(
        this.strip,
        this.slot + 2 * RIM,
        n * this.step() - GAP + 2 * RIM,
      );
    }
    this.slots.forEach((box, i) => {
      const ui = this.slotUis[i]!;
      const index = this.indexOf(i);
      let shown = true;
      if (this.touch) {
        const k = order.indexOf(i) - this.scrollTop;
        shown = shown && k >= 0 && k < this.visibleCount;
        const y = COL_TOP + k * this.step();
        const sl = this.slot;
        ui.move(COL_X, y, sl / 16);
        this.icons[i]!.setPosition(COL_X + sl / 2, y + sl / 2);
        this.captions[i]!.setPosition(
          COL_X + sl - 5,
          y + sl - 3,
        ).setWordWrapWidth(sl - 4);
      }
      ui.setVisible(shown);
      this.icons[i]!.setVisible(shown);
      this.captions[i]!.setVisible(shown);
      ui.set(index === selected ? "selected" : "empty");
      const held = heldAt(g, index);
      const iconKey =
        held.kind === "tool"
          ? toolTierKey(
              TOOL_ICONS[held.tool],
              g.toolTiers[held.tool as Upgradable] ?? 0,
            )
          : held.kind === "item"
            ? itemIcon(held.id)
            : undefined;
      const icon = this.icons[i]!;
      icon.setVisible(shown && iconKey !== undefined);
      if (iconKey) {
        icon.setTexture(iconKey);
        const d = Math.round(this.slot * 0.75);
        icon.setDisplaySize(d, d);
      }
      const quality =
        held.kind === "item" ? splitQuality(held.id).quality : "normal";
      icon.setTint(QUALITY_TINT[quality]);
      this.captions[i]!.setText(caption(held, g));
      const m = this.meters[i]!;
      const frac =
        held.kind === "tool" && held.tool === "can" ? canFraction(g) : -1;
      const showMeter = shown && frac >= 0;
      const mw = box.width - 8;
      m.back
        .setVisible(showMeter)
        .setPosition(box.x + 4, box.y + box.height - 8);
      m.back.setSize(mw, 4);
      m.fill
        .setVisible(showMeter && frac > 0)
        .setPosition(box.x + 4, box.y + box.height - 8);
      m.fill.setSize(Math.max(1, Math.round(mw * frac)), 4);
    });
  }
}
