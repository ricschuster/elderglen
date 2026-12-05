import Phaser from "phaser";
import type { GameState } from "../core/save";
import { DAY_START } from "../core/clock";
import {
  barFraction,
  barLabel,
  barsInset,
  clockLines,
  eventIcon,
  goldText,
  healthBarShown,
  weatherIcon,
  type EventIcon,
  type WeatherIcon,
} from "../core/hudpanel";
import {
  clockBox,
  COLOR,
  INK,
  inset,
  resizeBox,
  TEXT,
  tipBox,
  UNIT,
} from "./ui-kit";

/** The clock panel (top right) and the energy and health bars (bottom right), note 102 and 124. */
export const PANEL_W = 240;
const PANEL_TOP = 8;
const MARGIN = 16;
const CLOCK_H = 76;
const GOLD_H = 44;
const BAR_W = 40;
const BAR_H = 112;
const BAR_GAP = 8;
/** The bar frame's inner well in art pixels: 3 each side, 4 top and bottom (note 124). */
const WELL_X = 3;
const WELL_Y = 4;
/** Where the panel ends, in HUD units: buttons that stack under it start below this. */
export const PANEL_BOTTOM = PANEL_TOP + CLOCK_H + 4 + GOLD_H;
/** The panel's left edge in the base 960 wide layout, for buttons placed beside it. */
export const PANEL_LEFT_BASE = 960 - MARGIN - PANEL_W;

/**
 * The weather and event icons' colours, from the palette ramps: gold 3 (sun, bolt), glass 3
 * (cloud), azure 3 (rain), cream 4 (snow, poles, ribbons), cloth 3 (flag) and cloth 5 (gift).
 */
const ICON = {
  sun: 0xe8cc5d,
  cloud: 0xc5d5db,
  rain: 0x6f9cd6,
  white: COLOR.light,
  flag: 0xbd2d32,
  gift: 0xf7a17c,
} as const;
/** The dial's hand turns one step an hour, 6:00 to 2:00, from the left of the dome to the right. */
const DIAL_STEPS = 20;

interface Bar {
  frame: Phaser.GameObjects.NineSlice;
  fill: Phaser.GameObjects.TileSprite;
}

/**
 * The clock box, the gold box and the two bars are kit pieces (note 124 U3b); the weather
 * and event icons are still drawn from shapes. The dial stands left of the date and time.
 */
export class HudPanel {
  readonly objects: Phaser.GameObjects.GameObject[] = [];
  private readonly gfx: Phaser.GameObjects.Graphics;
  private readonly clockBg: Phaser.GameObjects.NineSlice;
  private readonly goldBg: Phaser.GameObjects.NineSlice;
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
  private readonly healthHit: Phaser.GameObjects.Rectangle;
  private uw = 960;
  private uh = 540;
  private readonly inset: number;
  private hover: "energy" | "health" | undefined;
  private pinnedTip = false;

  constructor(
    scene: Phaser.Scene,
    private readonly touch: boolean,
    stick: boolean,
    buttonRadius: number,
  ) {
    this.inset = barsInset(touch && stick, buttonRadius);
    this.clockBg = clockBox(scene, 0, 0, PANEL_W, CLOCK_H);
    this.goldBg = inset(scene, 0, 0, PANEL_W, GOLD_H);
    this.dial = scene.add.image(0, 0, "ui-dial").setOrigin(0).setScale(UNIT);
    this.gfx = scene.add.graphics();
    this.date = scene.add.text(0, 0, "", TEXT.body);
    this.time = scene.add.text(0, 0, "", TEXT.body);
    this.gold = scene.add.text(0, 0, "", { ...TEXT.body, color: INK.gold });
    const tag = {
      ...TEXT.body,
      color: INK.light,
      stroke: INK.outline,
      strokeThickness: 2,
    };
    this.energyBar = this.makeBar(scene);
    this.healthBar = this.makeBar(scene);
    this.energyTag = scene.add.text(0, 0, "E", tag).setOrigin(0.5, 0);
    this.healthTag = scene.add.text(0, 0, "H", tag).setOrigin(0.5, 0);
    this.tipBg = tipBox(scene, 0, 0, 40, 40).setVisible(false);
    this.tip = scene.add.text(0, 0, "", TEXT.body).setVisible(false);
    const hit = () =>
      scene.add.rectangle(0, 0, BAR_W, BAR_H, 0xffffff, 0.001).setOrigin(0);
    this.energyHit = hit().setInteractive();
    this.healthHit = hit().setInteractive();
    for (const [h, which] of [
      [this.energyHit, "energy"],
      [this.healthHit, "health"],
    ] as const) {
      h.on("pointerover", () => (this.hover = which));
      h.on("pointerout", () => {
        if (!this.pinnedTip) this.hover = undefined;
      });
      // A tap shows the exact number on touch and stays until the next tap.
      h.on("pointerdown", () => {
        if (!this.touch) return;
        this.pinnedTip = !(this.pinnedTip && this.hover === which);
        this.hover = this.pinnedTip ? which : undefined;
      });
    }
    this.objects.push(
      this.clockBg,
      this.goldBg,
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
      this.tipBg,
      this.tip,
      this.energyHit,
      this.healthHit,
    );
  }

  private makeBar(scene: Phaser.Scene): Bar {
    const frame = scene.add
      .nineslice(
        0,
        0,
        "ui-energy-frame",
        undefined,
        BAR_W / UNIT,
        BAR_H / UNIT,
        3,
        3,
        4,
        4,
      )
      .setOrigin(0)
      .setScale(UNIT);
    const fill = scene.add
      .tileSprite(0, 0, WELL_X + 1, 1, "ui-energy-fill")
      .setOrigin(0)
      .setScale(UNIT);
    return { frame, fill };
  }

  /** Re-anchor to the window corners; sizes are HUD units. */
  layout(uw: number, uh: number): void {
    this.uw = uw;
    this.uh = uh;
    const x0 = this.panelX();
    this.clockBg.setPosition(x0, PANEL_TOP);
    this.goldBg.setPosition(x0, PANEL_TOP + CLOCK_H + 4);
    this.dial.setPosition(x0 + 20, PANEL_TOP + (CLOCK_H - 12 * UNIT) / 2);
    this.date.setPosition(x0 + 96, PANEL_TOP + 14);
    this.time.setPosition(x0 + 96, PANEL_TOP + 38);
    this.gold.setPosition(x0 + 20, PANEL_TOP + CLOCK_H + 4 + 11);
    const top = this.barTop();
    this.energyTag.setPosition(this.energyX() + BAR_W / 2, top + BAR_H + 2);
    this.healthTag.setPosition(this.healthX() + BAR_W / 2, top + BAR_H + 2);
    this.energyHit.setPosition(this.energyX(), top);
    this.healthHit.setPosition(this.healthX(), top);
    this.energyBar.frame.setPosition(this.energyX(), top);
    this.healthBar.frame.setPosition(this.healthX(), top);
  }

  private panelX = (): number => this.uw - MARGIN - PANEL_W;
  private energyX = (): number => this.uw - MARGIN - this.inset - BAR_W;
  private healthX = (): number => this.energyX() - BAR_W - BAR_GAP;
  private barTop = (): number => this.uh - MARGIN - 20 - BAR_H;

  update(g: GameState, canBeHurt: boolean): void {
    const { clock, energy } = g.day;
    const lines = clockLines(clock.day, clock.format());
    this.date.setText(lines.date);
    this.time.setText(lines.time);
    this.gold.setText(goldText(g.money));
    const { health } = g.combat;
    const showHealth = healthBarShown(canBeHurt, health.current, health.max);
    this.healthTag.setVisible(showHealth);
    this.healthHit.setVisible(showHealth);
    this.healthBar.frame.setVisible(showHealth);
    if (!showHealth && this.hover === "health") this.hover = undefined;

    const x0 = this.panelX();
    const gx = this.gfx;
    gx.clear();
    this.drawHand(gx, clock.minutes, x0 + 20, PANEL_TOP + (CLOCK_H - 48) / 2);
    // The weather and event icons sit right of the date and time, inside the clock box.
    const cy = PANEL_TOP + CLOCK_H / 2;
    drawWeather(gx, weatherIcon(g.weather), x0 + PANEL_W - 62, cy);
    const ev = eventIcon(clock.day);
    if (ev) drawEvent(gx, ev, x0 + PANEL_W - 34, cy);

    const top = this.barTop();
    this.bar(this.energyBar, energy.current, energy.max, top, true);
    this.bar(this.healthBar, health.current, health.max, top, showHealth);

    const shown = this.hover;
    this.tip.setVisible(shown !== undefined);
    this.tipBg.setVisible(shown !== undefined);
    if (shown) {
      const [name, cur, max, x] =
        shown === "energy"
          ? (["Energy", energy.current, energy.max, this.energyX()] as const)
          : (["Health", health.current, health.max, this.healthX()] as const);
      this.tip.setText(barLabel(name, cur, max));
      const w = Math.ceil((this.tip.width + 28) / UNIT) * UNIT;
      const h = Math.ceil((this.tip.height + 20) / UNIT) * UNIT;
      resizeBox(this.tipBg, w, h);
      const bx = Math.round(x - 6 - w);
      const by = Math.round(top + BAR_H / 2 - h / 2);
      this.tipBg.setPosition(bx, by);
      this.tip.setPosition(bx + 14, by + 10);
    }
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
    for (let r = 1; r <= 6; r++)
      cells.push([
        Math.round(8 + r * Math.cos(a) - 0.5),
        Math.round(10 - r * Math.sin(a) - 0.5),
      ]);
    // A cream hand with an ink edge reads on both the day and the night half.
    const draw = (colour: number, near: [number, number][]): void => {
      g.fillStyle(colour, 1);
      for (const [px, py] of cells)
        for (const [ox, oy] of near)
          g.fillRect(dx + (px + ox) * UNIT, dy + (py + oy) * UNIT, UNIT, UNIT);
    };
    draw(COLOR.ink, [
      [-1, 0],
      [1, 0],
      [0, -1],
      [0, 1],
    ]);
    draw(COLOR.light, [[0, 0]]);
  }

  /** The fill is whole art pixels tall, from the well's floor up; low energy swaps the fill. */
  private bar(
    b: Bar,
    cur: number,
    max: number,
    top: number,
    on: boolean,
  ): void {
    const f = barFraction(cur, max);
    const wellPx = BAR_H / UNIT - 2 * WELL_Y;
    const px = Math.round(wellPx * f);
    b.fill.setVisible(on && px > 0);
    if (!on || px <= 0) return;
    b.fill.setTexture(f < 1 / 3 ? "ui-energy-low" : "ui-energy-fill");
    b.fill.setSize(BAR_W / UNIT - 2 * WELL_X, px);
    b.fill.setPosition(
      b.frame.x + WELL_X * UNIT,
      top + (BAR_H / UNIT - WELL_Y - px) * UNIT,
    );
  }
}

function cloud(g: Phaser.GameObjects.Graphics, x: number, y: number): void {
  g.fillStyle(ICON.cloud, 1);
  g.fillCircle(x - 6, y, 6);
  g.fillCircle(x + 2, y - 3, 7);
  g.fillCircle(x + 8, y, 5);
  g.fillRect(x - 6, y, 14, 5);
}

function drawWeather(
  g: Phaser.GameObjects.Graphics,
  w: WeatherIcon,
  x: number,
  y: number,
): void {
  if (w === "sun") {
    g.fillStyle(ICON.sun, 1).fillCircle(x, y, 8);
    return;
  }
  cloud(g, x, y - 4);
  if (w === "rain") {
    g.lineStyle(2, ICON.rain, 1);
    for (const dx of [-6, 0, 6])
      g.lineBetween(x + dx, y + 5, x + dx - 2, y + 11);
  } else if (w === "storm") {
    g.lineStyle(2, ICON.sun, 1);
    g.lineBetween(x + 2, y + 3, x - 2, y + 8);
    g.lineBetween(x - 2, y + 8, x + 3, y + 8);
    g.lineBetween(x + 3, y + 8, x - 1, y + 13);
  } else {
    g.fillStyle(ICON.white, 1);
    for (const dx of [-6, 0, 6]) g.fillCircle(x + dx, y + 8, 2);
  }
}

function drawEvent(
  g: Phaser.GameObjects.Graphics,
  e: EventIcon,
  x: number,
  y: number,
): void {
  if (e === "festival") {
    g.lineStyle(2, ICON.white, 1).lineBetween(x - 6, y - 9, x - 6, y + 9);
    g.fillStyle(ICON.flag, 1).fillTriangle(
      x - 6,
      y - 9,
      x + 8,
      y - 4,
      x - 6,
      y + 1,
    );
  } else {
    g.fillStyle(ICON.gift, 1).fillRect(x - 8, y - 4, 16, 12);
    g.fillStyle(ICON.white, 1).fillRect(x - 1, y - 4, 2, 12);
    g.fillStyle(ICON.white, 1).fillRect(x - 8, y, 16, 2);
  }
}
