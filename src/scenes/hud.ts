import { GoalLine } from "./goalline";
import { NewsFeed } from "./newsfeed";
import type { NewsLog } from "../core/messages";
import Phaser from "phaser";
import { audio } from "../audio/engine";
import { DEBUG_TOOLS } from "../core/debugtools";
import { hasButtons } from "../core/controlschemes";
import { heldAt, rowOf, TOOLBAR_SIZE, type Held } from "../core/toolbar";
import { SLOT_COUNT } from "../core/inventory";
import {
  BAR_MARGIN,
  barWidth,
  COL_PAD,
  SLOT_BIG,
  SLOT_SMALL,
  TOP_ROW_EXTRA,
} from "../core/view";
import { fitIcon } from "./icon-fit";
import { iconKey as itemIcon, TOOL_ICONS, toolTierKey } from "./art";
import { QUALITY_TINT, splitQuality } from "../core/quality";
import { itemById } from "../core/items";
import type { GameState } from "../core/save";
import { weaponById } from "../core/combat";
import type { Settings } from "../core/bindings";
import { helpCard, LessonLine } from "./help-card";
import { HudPanel, PANEL_BOTTOM, PANEL_LEFT_BASE, PANEL_W } from "./hudpanel";
import { itemTip, type ItemTip } from "../core/itemtip";
import { CanBar } from "./can-bar";
import { hallMark, markScale } from "./hall-mark";
import { hallLine, hallWants } from "../core/hallwants";
import { canFraction, canWaterLine } from "../core/canwater";
import { Tooltip } from "./tooltip";
import { toolAway, type Upgradable } from "../core/upgrades";
import {
  button as kitButton,
  INK,
  inset,
  resizeBox,
  slot as kitSlot,
  TEXT,
  tipBox,
  type UiButton,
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
/** Desktop: the bar goes up when the player's feet are below this share of the screen's height (note 102). */
const BAR_UP_AT = 0.6;
/** ...and back down once they are above this one, so it does not flicker on one row. */
const BAR_DOWN_AT = 0.55;
/** HUD units between the top bar and the clock panel, and the window's left edge. */
const TOP_GAP = 12;
const EAT_R = 36;

/** The goal line under the clock panel, or left of it on touch, where the buttons are (note 148). */
const GOAL_GAP = 6;
const GOAL_W_TOUCH = 188;
const GOAL_Y_TOUCH = 16;

/** The pieces of a kit button, for lists of objects. */
function parts(
  b: UiButton,
): (
  | Phaser.GameObjects.NineSlice
  | Phaser.GameObjects.Text
  | Phaser.GameObjects.Rectangle
)[] {
  return [b.face, b.label, b.hit];
}

/** Short text for a slot, until the art pass gives items icons. */
function caption(held: Held, g: GameState): string {
  if (held.kind === "tool") {
    // The icon and its tooltip name the tool and its tier; only "away" needs words.
    return toolAway(g, held.tool) ? "(smithy)" : "";
  }
  if (held.kind === "empty") return "";
  // A weapon's picture and tooltip name it; its short name ran into the next slot (note 148).
  if (weaponById(held.id)) return "";
  return String(held.count);
}

/** Width of the pack row button. */
const ROW_W = 76;

/**
 * The on-screen interface: a status readout, the toolbar and a use button. It
 * draws from the game state and reports taps through two callbacks. Every
 * object here belongs to the UI camera.
 */
export class Hud {
  readonly objects: Phaser.GameObjects.GameObject[] = [];
  private readonly status: Phaser.GameObjects.Text;
  private readonly news: NewsFeed;
  private readonly goal: GoalLine;
  private readonly panel: HudPanel;
  private readonly lesson: LessonLine;
  /** The card of controls, while it is up. */
  private card: Phaser.GameObjects.GameObject[] = [];
  private readonly strip: Phaser.GameObjects.NineSlice;
  private readonly slotUis: UiSlot[] = [];
  private readonly slots: Phaser.GameObjects.Rectangle[] = [];
  private readonly captions: Phaser.GameObjects.Text[] = [];
  /** The can's water strip on the slot's lower edge: a fill per slot, the well stays hidden (note 103, 124). */
  private readonly meters: CanBar[] = [];
  private readonly icons: Phaser.GameObjects.Image[] = [];
  private readonly marks: Phaser.GameObjects.Image[] = [];
  private readonly heldName: Phaser.GameObjects.Text;
  private readonly rowButton: UiButton;
  private usePressed = false;
  /** The on-screen buttons the prompt keeps clear of. */
  private readonly buttons: Phaser.GameObjects.Rectangle[] = [];
  private useParts: Phaser.GameObjects.GameObject[] = [];
  private actionParts: Phaser.GameObjects.GameObject[] = [];
  private useLabel?: Phaser.GameObjects.Text;
  private turnButton?: UiButton;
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
  /** True while a menu window is open over the farm. */
  private covered = false;
  /** Touch column: the first slot position shown, and how many fit. */
  private scrollTop = 0;
  private lastShown: [selected: number, health: boolean, note: string] = [
    0,
    false,
    "",
  ];
  private visibleCount = 1;
  private lastAt = -1;
  /** Desktop bar slot size in HUD units (note 102): 64, or 44 in a small window. */
  private slot = SLOT;
  /** Desktop: the bar is at the top while the player is low on the screen (note 102). */
  private barUp = false;
  /** Desktop: where the bar's slots are, in HUD units, for `covers`. */
  private barBox = { x: 0, y: 0, w: 0, h: 0 };
  /** The top left texts' first heights, so they can move under a top bar and back. */
  private sideBaseY: number[] = [];
  /** Touch: how far the column width has moved from COL_W_BIG so far. */
  private colShifted = COL_W_BIG;
  private sideObjects: Phaser.GameObjects.Components.Transform[] = [];
  private readonly tooltip: Tooltip;
  /** The world's own tip (chests, crops), apart from the slots' so neither hides the other. */
  private readonly worldTip: Tooltip;
  private readonly promptBox: Phaser.GameObjects.NineSlice;
  private readonly promptText: Phaser.GameObjects.Text;
  /** The key cap before the prompt's words, its letters, and the key it shows now. */
  private readonly promptCap: Phaser.GameObjects.NineSlice;
  private readonly promptKey: Phaser.GameObjects.Text;
  private capKey = "";
  private lastState: GameState | undefined;
  private chimed = 0;
  private drag: { y: number; top: number; moved: boolean } | undefined;

  constructor(
    private readonly scene: Phaser.Scene,
    onSelect: (index: number) => void,
    onUse: () => void,
    onAction: () => void,
    onSkills: () => void,
    onCraft: () => void,
    onHats: () => void,
    onJournal: () => void,
    onGoal: () => void,
    onRow: () => void,
    onDebug: (() => void) | undefined,
    onTurn: () => void,
    settings: Settings,
    /** New objects made later, so the world camera can be told to leave them. */
    private readonly onAdded: (o: Phaser.GameObjects.GameObject[]) => void,
  ) {
    this.touch = settings.profile === "touch";
    const ox = this.touch ? COL_W_BIG : 0;
    this.status = scene.add.text(16 + ox, 16, "", {
      ...TEXT.title,
      ...WORLD_TEXT,
    });
    this.strip = inset(scene, 0, 0, 40, 40).setAlpha(0.85);
    this.lesson = new LessonLine(scene, 16 + ox, 112);
    // Clock panel, energy and health bars (note 102).
    this.panel = new HudPanel(
      scene,
      this.touch,
      hasButtons(settings.touchScheme),
      USE_R,
    );
    this.objects.push(...this.panel.objects);
    this.objects.push(this.strip, this.status, ...this.lesson.objects);
    this.sideObjects = [this.status, ...this.lesson.objects];
    this.sideBaseY = this.sideObjects.map((o) => o.y);

    const BAR_W = barWidth(SLOT);
    const BAR_Y = BASE_H - SLOT - BAR_MARGIN;
    const left = (BASE_W - BAR_W) / 2;
    this.heldName = scene.add
      .text(BASE_W / 2, BAR_Y - 14, "", { ...TEXT.body, ...WORLD_TEXT })
      .setOrigin(0.5, 1);
    this.objects.push(this.heldName);
    this.news = new NewsFeed(scene);
    this.objects.push(...this.news.objects);
    this.goal = new GoalLine(
      scene,
      this.touch ? GOAL_W_TOUCH : PANEL_W,
      onGoal,
      this.touch,
    );
    this.objects.push(...this.goal.objects);
    this.tooltip = new Tooltip(scene);
    this.worldTip = new Tooltip(scene, 999);
    this.promptBox = tipBox(scene, 0, 0, 40, 32).setVisible(false);
    this.promptText = scene.add.text(0, 0, "", TEXT.body).setVisible(false);
    this.promptBox.setDepth(998);
    this.promptText.setDepth(998);
    this.objects.push(this.promptBox, this.promptText);
    this.promptCap = scene.add
      .nineslice(0, 0, "key", undefined, 16, 16, 4, 4, 0, 0)
      .setScale(2)
      .setDepth(998)
      .setVisible(false);
    this.promptKey = scene.add
      .text(0, 0, "", TEXT.body)
      .setOrigin(0.5)
      .setDepth(998)
      .setVisible(false);
    this.objects.push(this.promptCap, this.promptKey);
    this.objects.push(...this.worldTip.objects);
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
      const icon = scene.add
        .image(x + SLOT / 2, BAR_Y + SLOT / 2, TOOL_ICONS.hoe)
        .setVisible(false);
      // Stack counts: the number style, light with a dark outline, in the slot's corner, over the picture.
      const text = scene.add
        .text(x + SLOT - 5, BAR_Y + SLOT - 3, "", {
          ...TEXT.number,
          ...WORLD_TEXT,
          align: "right",
          wordWrap: { width: SLOT - 4 },
        })
        .setOrigin(1, 1);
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
            : itemTip(held.id, 0, hallLine(g, held.id), g.day.clock.day);
        },
        () => ({ w: this.uw, h: this.uh }),
      );
      this.slots.push(box);
      this.slotUis.push(ui);
      this.captions.push(text);
      this.icons.push(icon);
      const can = new CanBar(scene);
      this.meters.push(can);
      const mark = hallMark(scene, x, BAR_Y, SLOT);
      this.marks.push(mark);
      this.objects.push(ui.img, box, icon, text, ...can.parts, mark);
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
    this.rowButton = kitButton(scene, rowX, rowY, ROW_W, 40, "Row 1", () => {});
    this.rowButton.hit.on("pointerdown", () => {
      if (!this.pageDown()) onRow();
    });
    this.objects.push(...parts(this.rowButton));

    // Use and Action are kit buttons, square at the circles' diameter (the touch targets of
    // note 27 keep their size); the hold repeat and the actions ride the pointer down.
    const ux = BASE_W - USE_R - 24;
    const uy = BAR_Y - USE_R - 16;
    const use = kitButton(
      scene,
      ux - USE_R,
      uy - USE_R,
      2 * USE_R,
      2 * USE_R,
      "Use",
      () => {},
    );
    use.hit.on("pointerdown", () => {
      this.usePressed = true;
      onUse();
    });
    // Holding the button repeats the swing (`43_wood_source.md`).
    for (const up of ["pointerup", "pointerout", "pointerupoutside"])
      use.hit.on(up, () => (this.usePressed = false));
    const eat = kitButton(
      scene,
      ux - EAT_R,
      uy - USE_R - 44 - EAT_R,
      2 * EAT_R,
      2 * EAT_R,
      "Action",
      () => {},
    );
    eat.hit.on("pointerdown", onAction);
    const skills = this.hudButton(
      scene,
      BASE_W - 16 - 92,
      16,
      "Menu",
      onSkills,
    );
    const craft = this.hudButton(
      scene,
      skills.hit.x - 96,
      16,
      "Craft",
      onCraft,
    );
    const hats = this.hudButton(scene, craft.hit.x - 96, 16, "Hats", onHats);
    const journal = this.hudButton(
      scene,
      hats.hit.x - 96,
      16,
      "Journal",
      onJournal,
    );
    if (this.touch) {
      // Menu and Journal stack under the clock panel. Craft and Hats stood beside it, where a finger taps to walk
      // north, and six players opened them by mistake (note 148): by touch they are in the Menu, as a tab and the hat slot.
      const colX = PANEL_LEFT_BASE + (PANEL_W - 92) / 2;
      skills.move(colX, PANEL_BOTTOM + 52);
      journal.move(colX, PANEL_BOTTOM + 8);
    }
    const topRight = [skills, craft, hats, journal].flatMap(parts);
    this.objects.push(...parts(use), ...parts(eat), ...topRight);
    for (const b of [use, eat, skills, craft, hats, journal])
      this.buttons.push(b.hit);
    if (this.touch) {
      // The column is placed from the top in `update`; only these ride the foot.
      this.heldName.setOrigin(0, 1).setPosition(COL_W_BIG + 8, BASE_H - 56);
      this.pin("l", "b", [this.heldName, ...parts(this.rowButton)]);
    }
    this.pin("r", "b", [...parts(use), ...parts(eat)]);
    this.pin("r", "t", topRight);
    // Which buttons show depends on the scheme and, for the weapon schemes, on
    // the held item (note 27). Tap-to-move has none: a tap uses the held tool
    // and every Action job has a tap target.
    if (this.touch)
      for (const o of [...parts(craft), ...parts(hats)])
        o.setVisible(false).disableInteractive();
    this.useParts = parts(use);
    this.actionParts = parts(eat);
    this.useLabel = use.label;
    this.setButtons(false, false, false);
    if (!this.touch)
      for (const o of [...parts(use), ...parts(eat), ...topRight])
        o.setVisible(false).disableInteractive();
    // The Turn button of held furniture (note 130 F2): touch only, shown by `setTurnShown`.
    if (this.touch) {
      const turn = this.hudButton(
        scene,
        ux - 2 * USE_R - 100,
        uy - USE_R - 44 - EAT_R,
        "Turn",
        onTurn,
      );
      turn.setVisible(false);
      this.turnButton = turn;
      this.objects.push(...parts(turn));
      this.pin("r", "b", parts(turn));
    }
    // Dev builds only: the debug menu's touch button (`42_debug_menu.md`).
    if (onDebug && this.touch && DEBUG_TOOLS) {
      const dbg = this.hudButton(
        scene,
        skills.hit.x,
        PANEL_BOTTOM + 96,
        "DBG",
        onDebug,
      );
      this.objects.push(...parts(dbg));
      this.buttons.push(dbg.hit);
      this.pin("r", "t", parts(dbg));
    }
  }

  /** A 92 by 40 kit button that acts on the pointer down, like the old HUD buttons. */
  private hudButton(
    scene: Phaser.Scene,
    x: number,
    y: number,
    label: string,
    run: () => void,
  ): UiButton {
    const b = kitButton(scene, x, y, 92, 40, label, () => {});
    b.hit.on("pointerdown", run);
    return b;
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
    const panelX = PANEL_LEFT_BASE + dx;
    if (this.touch) this.goal.place(panelX - GOAL_W_TOUCH - 4, GOAL_Y_TOUCH);
    else this.goal.place(panelX, PANEL_BOTTOM + GOAL_GAP);
    this.visibleCount = Math.min(
      TOOLBAR_SIZE,
      Math.max(1, Math.floor((uh - 2 * COL_TOP + GAP) / this.step())),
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

  /** Desktop: the slot size the bar has at the top, left of the clock panel, or undefined if none fits. */
  private topSlot(): number | undefined {
    const room = this.uw - TOP_ROW_EXTRA;
    return [this.slot, SLOT_SMALL].find((s) => barWidth(s) <= room);
  }

  /**
   * Desktop: move the bar to the top while the player is low on the screen, as where the
   * camera stops at a map's south edge, and back (note 102, Stardew). `feetY` is in screen pixels.
   */
  followPlayer(feetY: number): void {
    if (this.touch) return;
    const share = feetY / this.scale / this.uh;
    const up = share > (this.barUp ? BAR_DOWN_AT : BAR_UP_AT);
    const want = up && this.topSlot() !== undefined;
    if (want === this.barUp) return;
    this.barUp = want;
    this.placeBar();
  }

  /** Desktop: size and place the bar for the slot size and window, at the bottom or the top. */
  private placeBar(): void {
    const top = this.barUp ? this.topSlot() : undefined;
    if (top === undefined) this.barUp = false;
    const s = top ?? this.slot;
    const w = barWidth(s);
    const left =
      top === undefined
        ? (this.uw - w) / 2
        : TOP_GAP + (this.uw - TOP_ROW_EXTRA - w) / 2;
    const barY = top === undefined ? this.uh - s - BAR_MARGIN : BAR_MARGIN;
    // A bottom bar owns its margin down to the window's edge too.
    this.barBox = {
      x: left,
      y: barY,
      w,
      h: top === undefined ? s + BAR_MARGIN : s,
    };
    // The held name rides above a bottom bar and under a top one.
    if (top === undefined)
      this.heldName.setOrigin(0.5, 1).setPosition(left + w / 2, barY - 14);
    else
      this.heldName.setOrigin(0.5, 0).setPosition(left + w / 2, barY + s + 14);
    // The row button stands left of the bar, or off its left end where there is no room.
    const beside = left - ROW_W - RIM - 6;
    this.rowButton.move(
      beside >= 4 ? beside : left,
      beside >= 4
        ? barY + (s - 40) / 2
        : top === undefined
          ? barY - 46
          : barY + s + RIM + 4,
    );
    this.strip.setPosition(left - RIM, barY - RIM);
    resizeBox(this.strip, w + 2 * RIM, s + 2 * RIM);
    this.slotUis.forEach((ui, i) => {
      const x = left + i * (s + GAP);
      ui.move(x, barY, s / 16);
      this.captions[i]!.setPosition(x + s - 5, barY + s - 3).setWordWrapWidth(
        s - 4,
      );
      const d = Math.round(s * 0.75);
      this.icons[i]!.setPosition(x + s / 2, barY + s / 2).setDisplaySize(d, d);
      this.marks[i]!.setPosition(x + 2, barY + 2).setScale(markScale(s));
    });
    // The top left texts step down under a top bar and its held name.
    const drop = top === undefined ? 0 : barY + s + RIM + 28;
    this.sideObjects.forEach((o, i) => o.setY(this.sideBaseY[i]! + drop));
    // What sits in the slots moves in the same frame (note 146 G23).
    this.tooltip.hide();
    if (this.lastState) this.drawMeters(this.lastState);
  }

  /** Touch column: the slot step and the column width for the slot size. */
  private step(): number {
    return this.slot + GAP;
  }

  private colW(): number {
    return this.slot + 2 * COL_X;
  }

  /** Draw the small news above the lowest parts of the HUD (note 146 G7). */
  showNews(log: NewsLog): void {
    // A new line chimes, unless the action that made it already made a sound.
    if (log.posted !== this.chimed && audio.quietFor(300))
      audio.sfx("ui.notify");
    this.chimed = log.posted;
    const bottomBar = !this.touch && !this.barUp;
    this.news.draw(
      this.covered ? [] : log.lines,
      this.touch ? this.colW() + 12 : 16,
      bottomBar
        ? this.barBox.y - 12
        : // By touch the row button and the held name stand in that corner (note 148).
          this.uh - (this.touch ? 84 : 16),
    );
  }

  /** The goal line (note 148): the current goal's words, and whether this is a moment to show them. */
  showGoal(words: string, shown: boolean, delta: number, item?: string): void {
    this.goal.tick(words, shown && !this.covered, delta, item);
    this.panel.tick(this.scene.time.now);
  }

  /** Whether the goal's box lies, or would lie, over this spot of the screen. */
  goalOver(x: number, y: number): boolean {
    return this.goal.over(x / this.scale, y / this.scale);
  }

  /** A goal was met: tick it, with the news' chime. */
  goalMet(title: string): void {
    this.goal.cheer(title);
    if (audio.quietFor(300)) audio.sfx("ui.notify");
  }

  /** The lesson line at the top left: its words, or empty for none. */
  showLesson(words: string): void {
    this.lesson.show(this.covered || this.card.length > 0 ? "" : words);
  }

  get cardOpen(): boolean {
    return this.card.length > 0;
  }

  /** The card of controls over the screen: open it, or put it away. */
  toggleCard(lines: readonly string[]): void {
    if (this.cardOpen) return this.closeCard();
    this.lesson.show("");
    this.card = helpCard(this.scene, lines, this.uw, this.uh, () =>
      this.closeCard(),
    );
    this.objects.push(...this.card);
    this.onAdded(this.card);
  }

  closeCard(): void {
    for (const o of this.card) {
      this.objects.splice(this.objects.indexOf(o), 1);
      o.destroy();
    }
    this.card = [];
  }

  /** A menu window is open (or gone again): the lesson and the card make room. */
  setCovered(on: boolean): void {
    this.covered = on;
    // The farm is paused under a window, so the goal line is hidden here and comes back with the next frame.
    if (on) {
      this.goal.hide();
      this.lesson.show("");
      this.closeCard();
    }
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

  /** Show or hide the Turn button (touch only): on while a turnable furniture piece is held in a house. */
  setTurnShown(on: boolean): void {
    this.turnButton?.setVisible(on);
    const hit = this.turnButton?.hit;
    if (hit?.input) hit.input.enabled = on;
  }

  /** True while a finger or the mouse holds the Use button. */
  get useHeld(): boolean {
    return this.usePressed;
  }

  /** What the toolbar covers now at the window's left and foot, in pixels of the window. */
  get room(): { left: number; foot: number } {
    const low = !this.touch && !this.barUp;
    return {
      left: this.insetLeft(this.scale),
      foot: low ? (this.uh - this.barBox.y) * this.scale : 0,
    };
  }

  /** The finger left the Use button while a screen had the farm paused. */
  dropUse(): void {
    this.usePressed = false;
  }

  /**
   * By touch the column is a window on the whole backpack, and its button turns a page: 1-9, 10-18, 16-24, and round
   * again. In rows of twelve it went 1-9, 4-12, 13-21, and a player lost the rod (note 148, players m20 and n15). What
   * is held stays in hand. True by touch.
   */
  private pageDown(): boolean {
    if (!this.touch) return false;
    const most = this.lastState
      ? this.lastState.inventory.size - this.visibleCount
      : 0;
    this.scrollTop =
      this.scrollTop >= most ? 0 : this.scrollTop + this.visibleCount;
    if (this.lastState) this.update(this.lastState, ...this.lastShown);
    return true;
  }

  /** The toolbar index that bar slot i stands for, given the row shown. */
  private indexOf(i: number): number {
    return i + (this.touch ? this.scrollTop : this.row * SLOT_COUNT);
  }

  /** Show the world's tip above a screen box (for example a tile), kept on screen. */
  showTipOver(
    tip: ItemTip,
    box: { x: number; y: number; w: number; h: number },
    finger = false,
  ): void {
    const bounds = { w: this.uw, h: this.uh };
    this.worldTip.show(tip, this.units(box), bounds, finger);
  }

  hideTip(): void {
    this.worldTip.hide();
  }

  private units(box: { x: number; y: number; w: number; h: number }) {
    return {
      x: box.x / this.scale,
      y: box.y / this.scale,
      w: box.w / this.scale,
      h: box.h / this.scale,
    };
  }

  /**
   * The action prompt by a screen box (note 148): above it, or under it when the
   * thing stands below the player, so it never covers the farmer.
   */
  showPrompt(
    text: string,
    box: { x: number; y: number; w: number; h: number },
    under: boolean,
    key = "",
  ): void {
    const b = this.units(box);
    this.promptText.setText(text).setVisible(true);
    if (key && key !== this.capKey) this.setCap(key);
    this.promptCap.setVisible(!!key);
    this.promptKey.setVisible(!!key);
    const cap = key ? this.promptCap.width * 2 + 8 : 0;
    const w = Math.ceil((cap + this.promptText.width + 28) / 4) * 4;
    const h =
      Math.ceil((Math.max(key ? 32 : 0, this.promptText.height) + 16) / 4) * 4;
    const left = this.touch ? this.colW() + 4 : 4;
    let x = Math.round(
      Math.max(left, Math.min(this.uw - w - 4, b.x + b.w / 2 - w / 2)),
    );
    let y = Math.round(
      Math.max(
        4,
        Math.min(this.uh - h - 4, under ? b.y + b.h + 4 : b.y - h - 4),
      ),
    );
    const hits = (o: { x: number; y: number; right: number; bottom: number }) =>
      x < o.right && x + w > o.x && y < o.bottom && y + h > o.y;
    // It steps left of the clock, the goal line and the buttons, off the toolbar,
    // and under the lesson line.
    const panel = this.uw - (BASE_W - PANEL_LEFT_BASE);
    const beside = [
      { x: panel, y: 0, right: this.uw, bottom: PANEL_BOTTOM },
      this.goal.bounds(),
      ...this.buttons.filter((b) => b.visible).map((b) => b.getBounds()),
    ].flatMap((o) => (o ? [o] : []));
    // Stepping clear of one may run into its neighbour, so furthest right first.
    for (const o of beside.sort((a, c) => c.x - a.x))
      if (hits(o)) x = Math.round(o.x - w - 4);
    const bar = this.barBox;
    if (
      !this.touch &&
      hits({ ...bar, right: bar.x + bar.w, bottom: bar.y + bar.h })
    )
      y = Math.round(this.barUp ? bar.y + bar.h + 4 : bar.y - h - 4);
    const l = this.lesson.bounds();
    if (l && hits(l)) y = Math.round(l.bottom + 4);
    resizeBox(this.promptBox, w, h);
    this.promptBox.setPosition(x, y).setVisible(true);
    const at = x + Math.round((w - cap - this.promptText.width) / 2);
    this.promptText.setPosition(
      at + cap,
      y + Math.round((h - this.promptText.height) / 2),
    );
    const mid = y + Math.round(h / 2);
    this.promptCap.setPosition(at + this.promptCap.width, mid);
    this.promptKey.setPosition(at + this.promptCap.width, mid - 2);
  }

  /** True on the prompt bubble: by touch it says "Tap: ..." and looks like a button, so it is one (note 148). */
  onPrompt(x: number, y: number): boolean {
    return (
      this.promptBox.visible &&
      this.promptBox.getBounds().contains(x / this.scale, y / this.scale)
    );
  }

  hidePrompt(): void {
    this.promptBox.setVisible(false);
    this.promptText.setVisible(false);
    this.promptCap.setVisible(false);
    this.promptKey.setVisible(false);
  }

  /** A letter on a blank cap; Space, Enter and Esc have their own. */
  private setCap(key: string): void {
    this.capKey = key;
    const own = ["Space", "Enter", "Esc"].includes(key);
    const label = own ? "" : key;
    this.promptKey.setText(label);
    const mark = own
      ? `key-${key.toLowerCase()}`
      : label.length > 1
        ? "key-wide"
        : "key";
    // In whole art pixels, two units each.
    const wide =
      mark === "key-wide"
        ? Math.max(32, Math.ceil((this.promptKey.width + 20) / 4) * 2)
        : 16;
    this.promptCap.setTexture(mark).setSize(wide, 16);
  }

  /** True if a screen point falls on the toolbar, which owns its touches. */
  covers(x: number, y: number): boolean {
    const ux = x / this.scale;
    const uy = y / this.scale;
    // On touch the whole left strip is the toolbar's; the map starts beside it.
    const row = this.rowButton.hit;
    if (row.input?.enabled && row.getBounds().contains(ux, uy)) return true;
    if (this.goal.covers(ux, uy) || this.cardOpen) return true;
    if (this.touch) return ux <= this.colW();
    const b = this.barBox;
    return uy >= b.y && uy <= b.y + b.h && ux >= b.x && ux <= b.x + b.w;
  }

  update(g: GameState, selected: number, showHealth = false, note = ""): void {
    this.lastState = g;
    this.lastShown = [selected, showHealth, note];
    this.panel.update(g, showHealth);
    this.status.setText(note);
    const now = heldAt(g, selected);
    this.heldName.setText(
      now.kind === "item" ? (itemById(now.id)?.name ?? now.id) : "",
    );
    this.row = rowOf(selected);
    const multiRow =
      g.inventory.size > (this.touch ? this.visibleCount : SLOT_COUNT);
    this.rowButton.setVisible(multiRow);
    this.rowButton.hit.input!.enabled = multiRow;
    this.rowButton.label?.setText(
      `Row ${this.row + 1}/${Math.ceil(g.inventory.size / SLOT_COUNT)}`,
    );
    if (this.touch) {
      // Bring a newly held slot into view by its page, then keep the window inside the backpack.
      const n = this.visibleCount;
      const seen = selected >= this.scrollTop && selected < this.scrollTop + n;
      if (selected !== this.lastAt && !seen)
        this.scrollTop = Math.floor(selected / n) * n;
      this.lastAt = selected;
      const most = Math.max(0, g.inventory.size - n);
      this.scrollTop = Math.min(most, Math.max(0, this.scrollTop));
      const first = this.scrollTop;
      this.rowButton.label?.setText(
        `${first + 1}-${first + n} / ${g.inventory.size}`,
      );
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
        shown = i < this.visibleCount;
        const y = COL_TOP + i * this.step();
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
        fitIcon(icon, iconKey, Math.round(this.slot * 0.75));
      }
      const quality =
        held.kind === "item" ? splitQuality(held.id).quality : "normal";
      icon.setTint(QUALITY_TINT[quality]);
      this.captions[i]!.setText(caption(held, g));
      const mark = this.marks[i]!;
      mark.setVisible(shown && held.kind === "item" && hallWants(g, held.id));
      if (this.touch)
        mark
          .setPosition(ui.img.x + 2, ui.img.y + 2)
          .setScale(markScale(this.slot));
    });
    this.drawMeters(g);
  }

  /** The can's bar sits in its slot: redrawn whenever the slot moves, so it never lags the bar. */
  private drawMeters(g: GameState): void {
    this.slots.forEach((box, i) => {
      const held = heldAt(g, this.indexOf(i));
      const frac =
        box.visible && held.kind === "tool" && held.tool === "can"
          ? canFraction(g)
          : -1;
      // A thin strip along the slot's inner bottom edge, 2 art pixels thick and 12 wide,
      // so the icon stays whole.
      const u = box.width / 16;
      this.meters[i]!.draw(
        box.x + 2 * u,
        box.y + 13 * u,
        12 * u,
        2 * u,
        frac,
        u,
      );
    });
  }
}
