import Phaser from "phaser";
import { dateOf } from "../core/calendar";
import { dayLuck } from "../core/dayluck";
import {
  airingFor,
  GLASS_VOICE,
  glassTeaches,
  luckWords,
  tipFor,
} from "../core/glass";
import { weatherIcon } from "../core/hudpanel";
import { itemLabel } from "../core/items";
import { hasLuck } from "../core/marketpier";
import { forecastLine } from "../core/roadnews";
import type { GameState } from "../core/save";
import type { FarmScene } from "./FarmScene";
import { dispatch, followGuest } from "./guestlive";
import { frame, hintLine } from "./panel";
import { STATE_KEY } from "./state";
import { button, INK, inset, TEXT, type UiButton } from "./ui-kit";
import { itemIcon } from "./ui-items";

type Page = "weather" | "luck" | "tip" | "recipe";
const PAGES: readonly Page[] = ["weather", "luck", "tip", "recipe"];
const ROW = { x: 48, y: 88, w: 280, h: 72, step: 84 };
const VIEW = { x: 344, y: 88, w: 572, h: 340 };
const MID = VIEW.x + VIEW.w / 2;

/**
 * The weather glass (note 135, note 146 G25): four rows (tomorrow, luck, tip, recipe) and the page of
 * the chosen one beside them. Reading the recipe page teaches the dish. The farm is paused behind it.
 */
export class GlassScene extends Phaser.Scene {
  private rows: UiButton[] = [];
  private cursor = 0;
  private parts: { destroy(): void }[] = [];
  private mark!: Phaser.GameObjects.Rectangle;
  /** Set once today's recipe was learned in this viewing, so the page says so. */
  private learned = false;

  constructor() {
    super("glass");
  }

  private get state(): GameState {
    return this.registry.get(STATE_KEY) as GameState;
  }

  create(): void {
    this.parts = [];
    this.cursor = 0;
    this.learned = false;
    frame(this, "Weather glass", () => this.close());
    const day = this.state.day.clock.day;
    const tip = tipFor(day) !== undefined;
    const names = ["Tomorrow", "Luck", tip ? "Tip" : "Nothing today", "Recipe"];
    this.rows = PAGES.map((_, i) => {
      const y = ROW.y + i * ROW.step;
      const row = button(
        this,
        ROW.x,
        y,
        ROW.w,
        ROW.h,
        names[i]!,
        () => this.show(i),
        { disabled: i === 2 && !tip },
      );
      this.rowPicture(i, ROW.x + 40, y + ROW.h / 2 - 2)?.setAlpha(
        i === 2 && !tip ? 0.35 : 1,
      );
      return row;
    });
    this.mark = this.add
      .rectangle(0, 0, ROW.w + 8, ROW.h + 8)
      .setOrigin(0)
      .setStrokeStyle(4, 0xd9a441);
    inset(this, VIEW.x, VIEW.y, VIEW.w, VIEW.h);
    hintLine(this, "Arrows or 1-4: choose   Esc: close");
    const keys = this.input.keyboard;
    keys?.on("keydown-UP", () => this.move(-1));
    keys?.on("keydown-DOWN", () => this.move(1));
    ["ONE", "TWO", "THREE", "FOUR"].forEach((k, i) =>
      keys?.on(`keydown-${k}`, () => this.show(i)),
    );
    followGuest(
      this,
      () => this.show(this.cursor),
      (text) => this.farm.tell(text),
    );
    this.show(0);
  }

  private get farm(): FarmScene {
    return this.scene.get("farm") as FarmScene;
  }

  private rowPicture(
    i: number,
    x: number,
    y: number,
  ): (Phaser.GameObjects.Image | Phaser.GameObjects.Rectangle) | undefined {
    const g = this.state;
    const day = g.day.clock.day;
    if (i === 0)
      return this.add
        .image(x, y, `ui-weather-${weatherIcon(g.tomorrow)}`)
        .setScale(3);
    if (i === 2)
      return this.add
        .image(x, y, `ui-season-${dateOf(day).season}`)
        .setScale(3);
    if (i === 1) return this.pip(x, y, true);
    const item = airingFor(day)?.dish.id ?? "fried-egg";
    return itemIcon(this, x, y, item, 48);
  }

  /** One diamond of the luck needle. */
  private pip(
    x: number,
    y: number,
    full: boolean,
  ): Phaser.GameObjects.Rectangle {
    return this.add
      .rectangle(x, y, 28, 28)
      .setAngle(45)
      .setFillStyle(0xd9a441, full ? 1 : 0)
      .setStrokeStyle(4, 0x4a3524);
  }

  /** Step the cursor, over the faded tip row. */
  private move(by: number): void {
    let i = this.cursor;
    do i = (i + by + PAGES.length) % PAGES.length;
    while (i === 2 && tipFor(this.state.day.clock.day) === undefined);
    this.show(i);
  }

  private text(
    y: number,
    text: string,
    color: string = INK.ink,
    style: Phaser.Types.GameObjects.Text.TextStyle = TEXT.body,
  ): void {
    this.parts.push(
      this.add
        .text(MID, y, text, {
          ...style,
          color,
          align: "center",
          wordWrap: { width: VIEW.w - 48 },
        })
        .setOrigin(0.5, 0),
    );
  }

  private show(i: number): void {
    const g = this.state;
    const day = g.day.clock.day;
    const page = PAGES[i]!;
    if (page === "tip" && tipFor(day) === undefined) return;
    this.cursor = i;
    this.mark.setPosition(ROW.x - 4, ROW.y + i * ROW.step - 4);
    for (const p of this.parts) p.destroy();
    this.parts = [];
    const top = VIEW.y + 18;
    if (page === "weather") {
      this.text(top, GLASS_VOICE.weather, INK.inkSoft);
      this.parts.push(
        this.add
          .image(MID, top + 130, `ui-weather-${weatherIcon(g.tomorrow)}`)
          .setScale(9),
      );
      this.text(top + 225, forecastLine(day, g.tomorrow));
    } else if (page === "luck") {
      const words = luckWords(day);
      this.text(top, GLASS_VOICE.luck, INK.inkSoft);
      for (let n = 0; n < 5; n++)
        this.parts.push(
          this.pip(MID + (n - 2) * 56, top + 100, n <= dayLuck(day) + 2),
        );
      this.text(top + 155, words.word, INK.ink, TEXT.title);
      this.text(top + 205, words.line);
      if (hasLuck(g)) this.text(top + 270, GLASS_VOICE.lantern, INK.good);
    } else if (page === "tip") {
      this.text(top, GLASS_VOICE.tip, INK.inkSoft);
      this.text(top + 110, tipFor(day)!);
    } else this.recipePage(top);
  }

  private recipePage(top: number): void {
    const g = this.state;
    const airing = airingFor(g.day.clock.day);
    if (!airing) {
      this.text(top + 100, GLASS_VOICE.noRecipe);
      return;
    }
    const { dish, teller, repeat } = airing;
    if (!this.learned && glassTeaches(g)) this.learn(dish.name);
    const voice = repeat ? GLASS_VOICE.repeat : GLASS_VOICE.recipe;
    this.text(top, voice.replace("{teller}", teller), INK.inkSoft);
    const icon = itemIcon(this, MID, top + 90, dish.id, 80);
    if (icon) this.parts.push(icon);
    this.text(top + 140, dish.name, INK.ink, TEXT.title);
    this.text(
      top + 190,
      dish.ingredients.map((n) => `${n.count} ${itemLabel(n.item)}`).join(", "),
    );
    this.text(
      top + 265,
      this.learned ? GLASS_VOICE.learned : GLASS_VOICE.known,
      this.learned ? INK.good : INK.inkSoft,
    );
  }

  private learn(name: string): void {
    const why = dispatch(this.state, { kind: "glass-read" });
    if (why !== undefined && why !== "sent") return;
    this.learned = true;
    this.farm.message = `You learned ${name} from the weather glass.`;
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
