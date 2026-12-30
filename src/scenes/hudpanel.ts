import Phaser from "phaser";
import type { GameState } from "../core/save";
import { DAY_START } from "../core/clock";
import { TIRED_WARNINGS } from "../core/energyrules";
import { dateOf } from "../core/calendar";
import {
  barFraction,
  barLabel,
  barsInset,
  effectWords,
  timeLeftText,
  eventIcon,
  iconWords,
  type PanelIcon,
  healthBarShown,
  shortDate,
  weatherIcon,
} from "../core/hudpanel";
import {
  clockBox,
  COLOR,
  INK,
  energyFrame,
  resizeBox,
  TEXT,
  tipBox,
  UNIT,
  fontPx,
} from "./ui-kit";
import { itemById } from "../core/items";
import {
  effectOf,
  MEAL_SLOTS,
  minutesLeft,
  type MealSlot,
} from "../core/meals";
import { iconKey } from "./art";
import { fitIcon } from "./icon-fit";

/**
 * The clock panel (top right) and the energy and health bars (bottom right), notes 102, 124
 * and 146 (G8). Everything is drawn at two HUD units a pixel, half the menu windows' size.
 */
type Hover = "energy" | "health" | PanelIcon | MealSlot;

export const PANEL_W = 228;
const PANEL_H = 122;
const PANEL_TOP = 8;
const MARGIN = 16;
const PX = 2;
/** The dial (37 by 26 art pixels) stands in the upper left, the date and time right of it. */
const DIAL_X = 18;
const DIAL_Y = 16;
const COLUMN_X = 102;
const DATE_Y = 28;
const TIME_Y = 53;
/** The right end of the event icon and the money. */
const RIGHT_X = PANEL_W - 18;
/** A fine line, and under it one row: weather and season at the left, the money at the right. */
const RULE_Y = 74;
const ROW_Y = 94;
const WEATHER_X = 32;
const SEASON_X = 64;
/** A very long amount takes the coin's place: the money never runs into the season icon. */
const MONEY_LEFT = SEASON_X + 18;
const COIN_W = 9 * PX;
const COIN_GAP = 8;
/** The panel's text: the time 30 px, the date and the money 20 px. */
const TIME_TEXT = { ...fontPx(3), color: INK.ink };
const DATE_TEXT = { ...fontPx(2), color: INK.ink };
const MONEY_TEXT = { ...fontPx(2), color: INK.danger };
const BAR_W = 36;
/** How long the energy bar shakes after a swing, and how fast its E blinks, while energy is low. */
const SHAKE_MS = 400;
const BLINK_MS = 450;
const BAR_H = 132;
const BAR_GAP = 6;
/** The bar's well in art pixels: its walls, its top, and the letter's plate under its floor. */
const WELL_X = 5;
const WELL_TOP = 5;
const WELL_FOOT = 17;
/** The middle of the letter's plate, in HUD units from the bar's foot. */
const PLATE_Y = 20;
/** Where the panel ends, in HUD units: buttons that stack under it start below this. */
export const PANEL_BOTTOM = PANEL_TOP + PANEL_H;
/** The panel's left edge in the base 960 wide layout, for buttons placed beside it. */
export const PANEL_LEFT_BASE = 960 - MARGIN - PANEL_W;

/** The food and drink badges above the bars: the dish's picture and the time left. */
const BADGE_W = 40;
const BADGE_H = 64;
const BADGE_GAP = 6;
const BADGE_ICON = 32;

/** The fine line across the panel: a shadow (cream 1) over a light (cream 4). */
const RULE = { shadow: 0xa89070, light: COLOR.light } as const;
/** The dial's hand turns one step an hour, 6:00 to 2:00, from the left of the dome to the right. */
const DIAL_STEPS = 20;
/** The hand's pivot in the dial's art pixels (on the horizon, at the middle) and its length. */
const PIVOT: [number, number] = [18, 21];
const HAND_LEN = 13;
/** The hand's edge: ink by day, deep azure (azure 0) once the hand is past dusk (8 pm). */
const HAND_EDGE_NIGHT = 0x14144c;
const NIGHT_STEP = 14;

interface Badge {
  slot: MealSlot;
  bg: Phaser.GameObjects.NineSlice;
  icon: Phaser.GameObjects.Image;
  left: Phaser.GameObjects.Text;
  hit: Phaser.GameObjects.Rectangle;
}

interface Bar {
  frame: Phaser.GameObjects.NineSlice;
  fill: Phaser.GameObjects.TileSprite;
}

/** One panel for the date, time, weather, season and money, and the two bars, all kit pieces. */
export class HudPanel {
  readonly objects: Phaser.GameObjects.GameObject[] = [];
  private readonly gfx: Phaser.GameObjects.Graphics;
  private readonly clockBg: Phaser.GameObjects.NineSlice;
  private readonly coin: Phaser.GameObjects.Image;
  private readonly weather: Phaser.GameObjects.Image;
  private readonly event: Phaser.GameObjects.Image;
  private readonly season: Phaser.GameObjects.Image;
  private readonly dial: Phaser.GameObjects.Image;
  private readonly date: Phaser.GameObjects.Text;
  private readonly time: Phaser.GameObjects.Text;
  private readonly gold: Phaser.GameObjects.Text;
  private readonly energyTag: Phaser.GameObjects.Text;
  private readonly healthTag: Phaser.GameObjects.Text;
  private readonly tip: Phaser.GameObjects.Text;
  private readonly tipBg: Phaser.GameObjects.NineSlice;
  private readonly energyBar: Bar;
  private readonly healthBar: Bar;
  private readonly energyHit: Phaser.GameObjects.Rectangle;
  private readonly iconHits: Record<PanelIcon, Phaser.GameObjects.Rectangle>;
  private readonly healthHit: Phaser.GameObjects.Rectangle;
  private uw = 960;
  private uh = 540;
  private readonly inset: number;
  private readonly badges: Badge[];
  private hover: Hover | undefined;
  private pinnedTip = false;
  private state: GameState | undefined;
  /** Low energy shakes the bar until this scene time, and starts again with each swing (note 150). */
  private shakeUntil = 0;
  private lastEnergy = Infinity;

  constructor(
    scene: Phaser.Scene,
    private readonly touch: boolean,
    stick: boolean,
    buttonRadius: number,
  ) {
    this.inset = barsInset(touch && stick, buttonRadius);
    this.clockBg = clockBox(scene, 0, 0, PANEL_W, PANEL_H, PX);
    const pic = (key: string) =>
      scene.add.image(0, 0, key).setOrigin(0).setScale(PX);
    this.coin = pic("ui-coin");
    this.weather = pic("ui-weather-sun");
    this.season = pic("ui-season-spring");
    this.event = pic("ui-event-festival");
    this.dial = pic("ui-dial-big");
    this.gfx = scene.add.graphics();
    this.date = scene.add.text(0, 0, "", DATE_TEXT).setOrigin(0, 0.5);
    this.time = scene.add.text(0, 0, "", TIME_TEXT).setOrigin(0, 0.5);
    this.gold = scene.add.text(0, 0, "", MONEY_TEXT).setOrigin(1, 0.5);
    // The letter stands on the vellum plate at the bar's foot.
    const tag = { ...TEXT.body, color: INK.ink };
    this.energyBar = this.makeBar(scene);
    this.healthBar = this.makeBar(scene);
    this.energyTag = scene.add.text(0, 0, "E", tag).setOrigin(0.5);
    this.healthTag = scene.add.text(0, 0, "H", tag).setOrigin(0.5);
    this.tipBg = tipBox(scene, 0, 0, 40, 40).setVisible(false).setDepth(1001);
    this.tip = scene.add
      .text(0, 0, "", TEXT.body)
      .setVisible(false)
      .setDepth(1001);
    const hit = () =>
      scene.add.rectangle(0, 0, BAR_W, BAR_H, 0xffffff, 0.001).setOrigin(0);
    this.energyHit = hit().setInteractive();
    this.healthHit = hit().setInteractive();
    // The clock panel's small pictures say what they are (note 148).
    const spot = () =>
      scene.add
        .rectangle(0, 0, 28, 28, 0xffffff, 0.001)
        .setName("tip")
        .setInteractive();
    this.iconHits = { weather: spot(), season: spot(), event: spot() };
    this.badges = MEAL_SLOTS.map((slot) => ({
      slot,
      bg: tipBox(scene, 0, 0, BADGE_W, BADGE_H),
      icon: scene.add.image(0, 0, "ui-coin"),
      left: scene.add
        .text(0, 0, "", { ...TEXT.body, color: INK.ink })
        .setOrigin(0.5),
      hit: scene.add
        .rectangle(0, 0, BADGE_W, BADGE_H, 0xffffff, 0.001)
        .setOrigin(0)
        .setName("tip")
        .setInteractive(),
    }));
    for (const b of this.badges)
      for (const o of [b.bg, b.icon, b.left, b.hit]) o.setVisible(false);
    for (const [h, which] of [
      [this.energyHit, "energy"],
      [this.healthHit, "health"],
      [this.iconHits.weather, "weather"],
      [this.iconHits.season, "season"],
      [this.iconHits.event, "event"],
      ...this.badges.map((b) => [b.hit, b.slot] as const),
    ] as const) {
      // The panel redraws only as the minutes pass, so the tip draws itself.
      h.on("pointerover", () => {
        // A finger over it is a tap, which pointerdown answers.
        if (this.touch) return;
        this.hover = which;
        this.drawTip();
      });
      h.on("pointerout", () => {
        if (!this.pinnedTip) this.hover = undefined;
        this.drawTip();
      });
      // A tap shows the words or the exact number on touch and stays until the next tap.
      h.on("pointerdown", () => {
        if (!this.touch) return;
        const shown = this.pinnedTip && this.hover === which;
        // After the scene's own answer to this same touch, which puts any open tip away.
        scene.time.delayedCall(0, () => {
          this.pinnedTip = !shown;
          this.hover = shown ? undefined : which;
          this.drawTip();
        });
      });
    }
    // Any next touch puts it away: left open, it covered the goal line for hours (note 148).
    scene.input.on("pointerdown", () => {
      if (!this.pinnedTip) return;
      this.pinnedTip = false;
      this.hover = undefined;
      this.drawTip();
    });
    this.objects.push(
      this.clockBg,
      this.coin,
      this.weather,
      this.season,
      this.event,
      this.dial,
      this.gfx,
      this.date,
      this.time,
      this.gold,
      this.energyBar.frame,
      this.energyBar.fill,
      this.healthBar.frame,
      this.healthBar.fill,
      this.energyTag,
      this.healthTag,
      this.energyHit,
      this.healthHit,
      ...Object.values(this.iconHits),
      ...this.badges.flatMap((b) => [b.bg, b.icon, b.left, b.hit]),
      this.tipBg,
      this.tip,
    );
  }

  private makeBar(scene: Phaser.Scene): Bar {
    const frame = energyFrame(scene, 0, 0, BAR_W, BAR_H, PX);
    const fill = scene.add
      .tileSprite(0, 0, 8, 1, "ui-energy-fill")
      .setOrigin(0)
      .setScale(PX);
    return { frame, fill };
  }

  /** Re-anchor to the window corners; sizes are HUD units. */
  layout(uw: number, uh: number): void {
    this.uw = uw;
    this.uh = uh;
    const x0 = this.panelX();
    this.clockBg.setPosition(x0, PANEL_TOP);
    this.dial.setPosition(x0 + DIAL_X, PANEL_TOP + DIAL_Y);
    this.date.setPosition(x0 + COLUMN_X, PANEL_TOP + DATE_Y);
    this.time.setPosition(x0 + COLUMN_X, PANEL_TOP + TIME_Y);
    this.gold.setPosition(x0 + RIGHT_X, PANEL_TOP + ROW_Y - 2);
    const top = this.barTop();
    const plate = top + BAR_H - PLATE_Y;
    this.energyTag.setPosition(this.energyX() + BAR_W / 2, plate);
    this.healthTag.setPosition(this.healthX() + BAR_W / 2, plate);
    this.energyHit.setPosition(this.energyX(), top);
    const row = PANEL_TOP + ROW_Y;
    this.iconHits.weather.setPosition(x0 + WEATHER_X, row);
    this.iconHits.season.setPosition(x0 + SEASON_X, row);
    this.iconHits.event.setPosition(x0 + RIGHT_X - 14, PANEL_TOP + DATE_Y);
    this.healthHit.setPosition(this.healthX(), top);
    this.energyBar.frame.setPosition(this.energyX(), top);
    this.healthBar.frame.setPosition(this.healthX(), top);
    const y = top - BADGE_GAP - BADGE_H;
    for (const b of this.badges) {
      const x = this.badgeX(b.slot);
      b.bg.setPosition(x, y);
      b.hit.setPosition(x, y);
      b.icon.setPosition(x + BADGE_W / 2, y + 7 + BADGE_ICON / 2);
      b.left.setPosition(x + BADGE_W / 2, y + BADGE_H - 19);
    }
  }

  /** Food stands over the health bar, the drink over the energy bar. */
  private badgeX = (slot: MealSlot): number =>
    (slot === "food" ? this.healthX() : this.energyX()) + (BAR_W - BADGE_W) / 2;

  private drawBadges(g: GameState): void {
    for (const b of this.badges) {
      const mins = minutesLeft(g.meals, b.slot, g.day.clock);
      const on = mins > 0;
      const key = on ? iconKey(g.meals[b.slot]!.dish) : undefined;
      if (key) fitIcon(b.icon, key, BADGE_ICON);
      b.icon.setVisible(key !== undefined);
      b.left.setText(on ? timeLeftText(mins) : "").setVisible(on);
      b.bg.setVisible(on);
      b.hit.setVisible(on);
      if (!on && this.hover === b.slot) this.hover = undefined;
    }
  }

  private panelX = (): number => this.uw - MARGIN - PANEL_W;
  private energyX = (): number => this.uw - MARGIN - this.inset - BAR_W;
  private healthX = (): number => this.energyX() - BAR_W - BAR_GAP;
  private barTop = (): number => this.uh - MARGIN - BAR_H;

  update(g: GameState, canBeHurt: boolean): void {
    const { clock, energy } = g.day;
    this.date.setText(shortDate(clock.day));
    this.time.setText(clock.format());
    this.gold.setText(String(Math.floor(g.money)));
    const { health } = g.combat;
    const showHealth = healthBarShown(canBeHurt, health.current, health.max);
    this.healthTag.setVisible(showHealth);
    this.healthHit.setVisible(showHealth);
    this.healthBar.frame.setVisible(showHealth);
    if (!showHealth && this.hover === "health") this.hover = undefined;

    const x0 = this.panelX();
    const gx = this.gfx;
    gx.clear();
    this.drawHand(gx, clock.minutes, x0 + DIAL_X, PANEL_TOP + DIAL_Y);
    const ruleW = PANEL_W - 2 * DIAL_X;
    gx.fillStyle(RULE.shadow, 1);
    gx.fillRect(x0 + DIAL_X, PANEL_TOP + RULE_Y, ruleW, PX);
    gx.fillStyle(RULE.light, 1);
    gx.fillRect(x0 + DIAL_X, PANEL_TOP + RULE_Y + PX, ruleW, PX);
    const row = PANEL_TOP + ROW_Y;
    centre(
      this.weather.setTexture(`ui-weather-${weatherIcon(g.weather)}`),
      x0 + WEATHER_X,
      row,
    );
    centre(
      this.season.setTexture(`ui-season-${dateOf(clock.day).season}`),
      x0 + SEASON_X,
      row,
    );
    const coinX = x0 + RIGHT_X - this.gold.width - COIN_GAP - COIN_W;
    this.coin
      .setPosition(Math.round(coinX), row - COIN_W / 2)
      .setVisible(coinX >= x0 + MONEY_LEFT);
    // A pennant on a festival day, a gift on a villager's birthday, beside the date.
    const ev = eventIcon(clock.day);
    this.event.setVisible(ev !== undefined);
    if (ev) {
      this.event.setTexture(`ui-event-${ev}`);
      centre(
        this.event,
        x0 + RIGHT_X - this.event.displayWidth / 2,
        PANEL_TOP + DATE_Y,
      );
    }

    this.iconHits.event.setVisible(ev !== undefined);
    if (!ev && this.hover === "event") this.hover = undefined;

    const top = this.barTop();
    this.bar(this.energyBar, energy.current, energy.max, top, true);
    if (energy.current < this.lastEnergy && energy.current <= TIRED_WARNINGS[0])
      this.shakeUntil = this.energyTag.scene.time.now + SHAKE_MS;
    this.lastEnergy = energy.current;
    this.bar(this.healthBar, health.current, health.max, top, showHealth);

    this.state = g;
    this.drawBadges(g);
    this.drawTip();
  }

  /** The words of the picture or bar under the pointer, or tapped. */
  private drawTip(): void {
    const g = this.state;
    if (!g) return;
    const { clock, energy } = g.day;
    const { health } = g.combat;
    const top = this.barTop();
    const x0 = this.panelX();
    const shown = this.hover;
    this.tip.setVisible(shown !== undefined);
    this.tipBg.setVisible(shown !== undefined);
    if (shown === "energy" || shown === "health") {
      const [name, value, x] =
        shown === "energy"
          ? (["Energy", energy, this.energyX()] as const)
          : (["Health", health, this.healthX()] as const);
      this.showTip(barLabel(name, value.current, value.max), (w, h) => [
        x - 6 - w,
        top + BAR_H / 2 - h / 2,
      ]);
    } else if (shown === "food" || shown === "drink") {
      const dish = g.meals[shown]?.dish ?? "";
      this.showTip(
        effectWords(
          itemById(dish)?.name ?? dish,
          effectOf(dish)?.text ?? "",
          minutesLeft(g.meals, shown, clock),
        ),
        (w, h) => [
          this.energyX() + BAR_W - w,
          top - BADGE_GAP - BADGE_H - 4 - h,
        ],
      );
    } else if (shown)
      // Left of the panel, level with its picture.
      this.showTip(iconWords(shown, clock.day, g.weather), (w, h) => [
        x0 - w - 4,
        this.iconHits[shown].y - h / 2,
      ]);
  }

  private showTip(
    words: string,
    at: (w: number, h: number) => [number, number],
  ): void {
    this.tip.setText(words);
    const w = Math.ceil((this.tip.width + 28) / UNIT) * UNIT;
    const h = Math.ceil((this.tip.height + 20) / UNIT) * UNIT;
    resizeBox(this.tipBg, w, h);
    const [x, y] = at(w, h);
    this.tipBg.setPosition(Math.round(x), Math.round(y));
    this.tip.setPosition(Math.round(x) + 14, Math.round(y) + 10);
  }

  /** An ink hand from the dial's base centre, one art pixel wide, moved a whole step an hour. */
  private drawHand(
    g: Phaser.GameObjects.Graphics,
    minutes: number,
    dx: number,
    dy: number,
  ): void {
    const step = Math.min(
      DIAL_STEPS,
      Math.max(0, Math.floor((minutes - DAY_START) / 60)),
    );
    const a = Math.PI * (1 - step / DIAL_STEPS);
    const cells: [number, number][] = [];
    for (let r = 1; r <= HAND_LEN; r++)
      cells.push([
        Math.round(PIVOT[0] + r * Math.cos(a)),
        Math.round(PIVOT[1] - r * Math.sin(a)),
      ]);
    // A cream hand with a one pixel edge, drawn under all of the cream.
    for (const [ox, oy] of [
      [-1, 0],
      [1, 0],
      [0, -1],
      [0, 1],
    ] as const)
      for (const [px, py] of cells) {
        g.fillStyle(step < NIGHT_STEP ? COLOR.ink : HAND_EDGE_NIGHT, 1);
        g.fillRect(dx + (px + ox) * PX, dy + (py + oy) * PX, PX, PX);
      }
    g.fillStyle(COLOR.light, 1);
    for (const [px, py] of cells)
      g.fillRect(dx + px * PX, dy + py * PX, PX, PX);
  }

  /** Each frame: a tired farmer's bar shakes with every swing, and its E blinks red until they eat or sleep (note 150). */
  tick(now: number): void {
    const low = this.lastEnergy <= TIRED_WARNINGS[0];
    const lit = low && Math.floor(now / BLINK_MS) % 2 === 0;
    this.energyTag.setColor(lit ? INK.danger : INK.ink);
    const step = now < this.shakeUntil ? Math.floor(now / 50) % 4 : 0;
    const dx = [0, -PX, 0, PX][step]!;
    if (dx === this.shake) return;
    this.shake = dx;
    const x = this.energyX() + dx;
    this.energyBar.frame.x = x;
    this.energyBar.fill.x = x + WELL_X * PX;
    this.energyTag.x = x + BAR_W / 2;
  }

  private shake = 0;

  /** The fill is whole art pixels tall, from the well's floor up; low energy swaps the fill. */
  private bar(
    b: Bar,
    cur: number,
    max: number,
    top: number,
    on: boolean,
  ): void {
    const f = barFraction(cur, max);
    const wellPx = BAR_H / PX - WELL_TOP - WELL_FOOT;
    const px = Math.round(wellPx * f);
    b.fill.setVisible(on && px > 0);
    if (!on || px <= 0) return;
    b.fill.setTexture(f < 1 / 3 ? "ui-energy-low" : "ui-energy-fill");
    b.fill.setSize(BAR_W / PX - 2 * WELL_X, px);
    b.fill.setPosition(
      b.frame.x + WELL_X * PX,
      top + (BAR_H / PX - WELL_FOOT - px) * PX,
    );
  }
}

/** Put a picture's middle at a point, its corner on whole units so its pixels stay square. */
function centre(o: Phaser.GameObjects.Image, x: number, y: number): void {
  o.setPosition(
    Math.round(x - o.displayWidth / 2),
    Math.round(y - o.displayHeight / 2),
  );
}
