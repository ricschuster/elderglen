/**
 * The lantern box (note 157): the menu, The Lamplighter and its cards, over the paused
 * farm, as the fishing screen is. The rules are in `core/lanterngame.ts`, what the box
 * remembers in `core/lanternbox.ts`, the pictures in `lantern-art.ts`.
 */
import Phaser from "phaser";
import content from "../content/lamplighter.json";
import { audio } from "../audio/engine";
import { clockText } from "../core/clock";
import { DEBUG_TOOLS } from "../core/debugtools";
import { newRun, type Run } from "../core/lamplighter";
import {
  LAMPS,
  LANTERN_BOX,
  LANTERN_FIRST_LINE,
  keepLanternBox,
  lanternBoard,
  loadLanternBox,
  type LanternBox,
} from "../core/lanternbox";
import { LanternGame, type LanternEvent } from "../core/lanterngame";
import type { GameState } from "../core/save";
import { MENU_H, MENU_W } from "../core/view";
import { currentSession, GuestSession } from "../net/session";
import { takeEsc } from "./escape";
import {
  drawCabinetFrame,
  LanternArt,
  cabinetKey,
  PICTURE_H,
  PICTURE_W,
  TEXT_COLOUR,
  TEXT_SIZE,
  type Word,
} from "./lantern-art";
import { centreView, WINDOW_FILL } from "./panel";
import { cardZoom, pictureScale, type BoxCard } from "../core/boxscreen";
import { keepBlended } from "./box-picture";
import { STATE_KEY } from "./state";
import { loadDeviceSettings } from "./storage";
import {
  button,
  FONT,
  fontPx,
  INK,
  panel,
  TEXT,
  type UiButton,
} from "./ui-kit";

const { rules } = content;
/** Midnight, in the clock's minutes. */
const MIDNIGHT = 24 * 60;

type Page = "menu" | "howto" | "board" | "game" | "paused" | "over" | "won";

const SOUNDS: Partial<Record<LanternEvent, string>> = {
  jump: "lantern.jump",
  land: "lantern.land",
  oil: "lantern.oil",
  moth: "lantern.moth",
  life: "lantern.life",
  splash: "fish.splash",
  out: "lantern.flame-out",
  lamp: "lantern.lamp",
  over: "lantern.out-of-lives",
  won: "lantern.all-lamps",
  wind: "lantern.wind",
  crack: "lantern.crack",
};
/** The moth's chime is a little bright, so it plays softer. */
const SOFTER: Partial<Record<LanternEvent, number>> = { moth: 0.75 };

/** A card that comes up during play takes no press for this long, so a late jump chooses nothing. */
const CARD_GUARD = 600;

const HOW_TO = [
  "Jump: tap, click or press. Hold to jump further.",
  "Lamps: light all twelve. A lost life goes back to the last lamp.",
  `Oil: every ${rules.oilForLife} drops is one more life.`,
  `Moths: ${rules.partMoths} fly in every ${rules.partSize} lamps. Catch all ${rules.partMoths} for one more life.`,
  `Lives: lamps 3, 6 and 9 fill them up. Lose them all and you start again.`,
  `Endless road: one life. A point a pace, ${rules.oilPoints} for oil, ${rules.mothPoints} for a moth.`,
  "Prize: light all twelve and win a lantern box for your own house.",
  "Easier setting: slower, less wind and more lives. Same prize.",
];

interface Choice {
  label: string;
  act: () => void;
}

export class LanternBoxScene extends Phaser.Scene {
  private state!: GameState;
  private box!: LanternBox;
  private art!: LanternArt;
  private game_: LanternGame | null = null;
  private page: Page = "menu";
  /** The last change to the page, so a card is not answered by the press that was a jump. */
  private since = 0;
  private firstVisit = false;
  private newWin = false;
  private newBest = false;
  private picture!: Phaser.GameObjects.Image;
  private cabinet!: Phaser.GameObjects.Graphics;
  private marker!: Phaser.GameObjects.Graphics;
  /** The words over the picture, one text each, reused from frame to frame. */
  private labels: Phaser.GameObjects.Text[] = [];
  /** Screen pixels to a picture pixel. */
  private k = 1;
  /** The time of day, over the picture in play and on the menu's card, while the clock runs. */
  private timeTag!: Phaser.GameObjects.Text;
  private timeLine: Phaser.GameObjects.Text | undefined;
  private things: { destroy(): void }[] = [];
  private cardSize: BoxCard | undefined;
  private zoom = 0;
  /** What moves on the card that is up, given the milliseconds it has been up. */
  private flourish: ((ms: number) => void) | undefined;
  private buttons: { ui: UiButton; choice: Choice }[] = [];
  private focus = 0;
  private readonly held = new Set<string>();
  private pressed = false;
  private padWas = new Set<number>();

  constructor() {
    super(LANTERN_BOX);
  }

  create(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.box = loadLanternBox(this.state.lanternBox);
    this.firstVisit = !this.box.seen;
    this.box.seen = true;
    this.keep();
    this.game_ = null;
    this.things = [];
    this.buttons = [];
    this.labels = [];
    this.held.clear();
    this.pressed = false;
    // The scene is used again: nothing of the last visit stays chosen.
    this.page = "menu";
    this.focus = 0;
    this.padWas = heldOnPads();
    this.input.addPointer(2);
    // Over everything the farm shows, and it takes no press meant for the game.
    this.add
      .rectangle(MENU_W / 2, MENU_H / 2, WINDOW_FILL, WINDOW_FILL, 0x170f0b)
      .setDepth(-2);
    this.cabinet = this.add.graphics().setDepth(-1);
    this.art = new LanternArt(this);
    if (onTouch()) this.art.press = "Tap";
    this.picture = this.add
      .image(MENU_W / 2, MENU_H / 2, this.art.key)
      .setDepth(-0.8);
    keepBlended(this, this.picture);
    this.marker = this.add.graphics().setDepth(10);
    this.timeTag = this.add
      .text(0, 0, "", {
        ...TEXT.body,
        color: INK.ink,
        backgroundColor: "#f6e3ae",
        padding: { x: 8, y: 4 },
      })
      .setOrigin(0.5, 0)
      .setDepth(-0.4)
      .setVisible(false);
    this.listen();
    this.layout();
    this.show("menu");
    if (DEBUG_TOOLS) this.hooks();
  }

  // ---- what is kept

  /** Put the box into the player's record; a guest's goes to the host, who keeps it. */
  private keep(): void {
    keepLanternBox(this.state, this.box);
    const net = currentSession();
    if (net instanceof GuestSession)
      net.sendIntent({ kind: "lantern-box", box: this.state.lanternBox });
  }

  private get slot(): "standard" | "easier" {
    return this.box.easy ? "easier" : "standard";
  }

  /** Keep the run being played (or the endless score) as it stands. */
  private keepGame(): void {
    const game = this.game_;
    if (!game) return;
    const run = game.run;
    if (!run) {
      if (game.score > this.box.best) {
        this.box.best = game.score;
        this.newBest = true;
      }
      return this.keep();
    }
    const slot = run.easy ? "easier" : "standard";
    if (run.lamps >= LAMPS) {
      // The win counts at the twelfth lamp, also if the box is left at once.
      this.newWin ||= !this.box.won;
      this.box.won = true;
      this.box.clean ||= !run.easy && run.lost.length === 0;
      this.box[slot] = null;
    } else this.box[slot] = run.lives > 0 ? copy(run) : null;
    this.keep();
  }

  // ---- playing

  private startLamps(fresh = false): void {
    const kept = fresh ? null : this.box[this.slot];
    const run = kept ? copy(kept) : newRun(rules, this.box.easy);
    this.newWin = false;
    this.game_ = LanternGame.lamps(run);
    audio.sfx("lantern.lever");
    this.keepGame();
    this.show("game");
  }

  private startEndless(): void {
    this.newBest = false;
    this.game_ = LanternGame.endlessRoad(Math.floor(Math.random() * 1e9));
    audio.sfx("lantern.lever");
    this.show("game");
  }

  private pause(): void {
    if (this.page !== "game") return;
    this.held.clear();
    this.pressed = false;
    this.show("paused");
  }

  private toMenu(): void {
    this.game_?.leave();
    this.keepGame();
    this.game_ = null;
    this.show("menu");
  }

  private leave(): void {
    this.game_?.leave();
    this.keepGame();
    this.game_ = null;
    this.scene.stop();
    this.scene.resume("farm");
  }

  /** Esc and the tablet's back button: pause, go back a page, then leave. */
  private back(): void {
    takeEsc(this);
    if (this.page === "game") this.pause();
    else if (this.page === "paused") this.show("game");
    else if (this.page === "menu") this.leave();
    else this.toMenu();
  }

  private showTime(): void {
    const words = boxTimeWords(this.state);
    const playing = this.page === "game" || this.page === "paused";
    this.timeTag.setVisible(!!words && playing);
    if (!words) return;
    if (this.timeTag.text !== words) this.timeTag.setText(words);
    if (this.timeLine && this.timeLine.text !== words)
      this.timeLine.setText(words);
    // Between the counters, top left, and the pause button, top right.
    const w = this.picture.displayWidth;
    this.timeTag.setPosition(
      MENU_W / 2 + w * 0.12,
      MENU_H / 2 - this.picture.displayHeight / 2 + 8,
    );
  }

  override update(_time: number, delta: number): void {
    // Every menu scene is centred again after `create` and on a resize, which undoes the card's fit.
    if (this.cameras.main.zoom !== this.zoom) this.layout();
    this.readPad();
    this.showTime();
    this.flourish?.(this.time.now - this.since);
    const playing = this.page === "game" && this.game_;
    const dt = Math.min(delta, 50) / 1000;
    if (playing) {
      const events = playing.tick(
        dt,
        this.held.size > 0 || this.pressed,
        this.pressed,
      );
      this.pressed = false;
      for (const e of events) {
        const sound = SOUNDS[e];
        if (sound) audio.sfx(sound, SOFTER[e]);
        this.art.happened(e, playing);
        if (e === "save" || e === "over") this.keepGame();
        if (e === "over") this.show("over");
        if (e === "won") this.show("won");
      }
    }
    const still = this.page === "paused";
    const quiet = this.page !== "game";
    this.letter(this.art.draw(this.game_, still ? 0 : dt, quiet));
  }

  // ---- input

  private listen(): void {
    this.input.on(
      "pointerdown",
      (p: Phaser.Input.Pointer, over: Phaser.GameObjects.GameObject[]) => {
        if (this.page !== "game" || over.length > 0) return;
        this.held.add(`pointer${p.id}`);
        this.pressed = true;
      },
    );
    const up = (p: Phaser.Input.Pointer) => this.held.delete(`pointer${p.id}`);
    this.input.on("pointerup", up);
    this.input.on("pointerupoutside", up);
    const keys = loadDeviceSettings().bindings;
    const jump = new Set([
      "Space",
      "ArrowUp",
      "KeyW",
      keys.moveUp,
      keys.use,
      keys.action,
    ]);
    const choose = new Set(["Enter", "Space", keys.use, keys.action]);
    const prev = new Set(["ArrowUp", "ArrowLeft", keys.moveUp, keys.moveLeft]);
    const next = new Set([
      "ArrowDown",
      "ArrowRight",
      keys.moveDown,
      keys.moveRight,
    ]);
    const kb = this.input.keyboard;
    const down = (e: KeyboardEvent) => {
      if (e.repeat) return;
      if (e.code === "Escape") return this.back();
      if (this.page === "game") {
        if (e.code === "KeyP") return this.pause();
        if (!jump.has(e.code)) return;
        e.preventDefault();
        this.held.add(e.code);
        this.pressed = true;
      } else if (prev.has(e.code)) this.moveFocus(-1);
      else if (next.has(e.code)) this.moveFocus(1);
      else if (choose.has(e.code)) this.choose(this.focus);
    };
    const release = (e: KeyboardEvent) => this.held.delete(e.code);
    kb?.on("keydown", down);
    kb?.on("keyup", release);
    const lost = () => {
      this.held.clear();
      this.pause();
    };
    this.game.events.on(Phaser.Core.Events.BLUR, lost);
    this.game.events.on(Phaser.Core.Events.HIDDEN, lost);
    const resized = () => {
      centreView(this);
      this.layout();
      this.show(this.page);
    };
    this.scale.on(Phaser.Scale.Events.RESIZE, resized);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      // Closed from outside (the night, the host gone): keep what there is.
      this.game_?.leave(false);
      this.keepGame();
      this.game_ = null;
      kb?.off("keydown", down);
      kb?.off("keyup", release);
      this.input.off("pointerdown");
      this.input.off("pointerup", up);
      this.input.off("pointerupoutside", up);
      this.game.events.off(Phaser.Core.Events.BLUR, lost);
      this.game.events.off(Phaser.Core.Events.HIDDEN, lost);
      this.scale.off(Phaser.Scale.Events.RESIZE, resized);
    });
  }

  /** A, X or Y jumps on a gamepad too; B goes back and Start pauses. */
  private readPad(): void {
    const down = heldOnPads();
    const was = this.padWas;
    const newly = (i: number) => down.has(i) && !was.has(i);
    this.padWas = down;
    if (newly(1) || newly(9)) return this.back();
    if (this.page === "game") {
      if ([0, 2, 3, 12].some(newly)) this.pressed = true;
      if ([0, 2, 3, 12].some((i) => down.has(i))) this.held.add("pad");
      else this.held.delete("pad");
    } else {
      if (newly(12)) this.moveFocus(-1);
      if (newly(13)) this.moveFocus(1);
      if (newly(0)) this.choose(this.focus);
    }
  }

  private moveFocus(step: number): void {
    const n = this.buttons.length;
    if (n === 0) return;
    this.focus = (this.focus + step + n) % n;
    audio.sfx("ui.move");
    this.drawMarker(true);
  }

  private choose(i: number): void {
    const b = this.buttons[i];
    if (!b) return;
    if (
      (this.page === "over" || this.page === "won") &&
      this.time.now - this.since < CARD_GUARD
    )
      return;
    audio.sfx("ui.click");
    b.choice.act();
  }

  private drawMarker(keys: boolean): void {
    this.marker.clear();
    const b = this.buttons[this.focus];
    if (!b || !keys) return;
    const { x, y, width, height } = b.ui.hit;
    this.marker
      .lineStyle(4, 0x946221)
      .strokeRect(x - 4, y - 4, width + 8, height + 8);
  }

  // ---- the screen

  /** The picture as large as the window takes cleanly, in its cabinet. */
  private layout(): void {
    centreView(this);
    const { width, height } = this.scale.gameSize;
    let zoom = this.cameras.main.zoom;
    const { k, smooth } = pictureScale(width, height, PICTURE_W, PICTURE_H);
    this.k = k;
    const { texture } = this.picture;
    texture.setSmoothPixelArt(smooth);
    if (!smooth) texture.setFilter(Phaser.Textures.FilterMode.NEAREST);
    // A card may need another zoom. The picture is sized from the zoom, so it stays as it is on
    // the screen.
    if (this.cardSize)
      zoom = cardZoom(
        this.cardSize,
        zoom,
        onTouch(),
        { w: width, h: height },
        { w: PICTURE_W * k, h: PICTURE_H * k },
      );
    this.cameras.main.setZoom(zoom);
    this.zoom = zoom;
    const scale = k / zoom;
    this.picture.setScale(scale);
    const w = PICTURE_W * scale;
    const h = PICTURE_H * scale;
    const margin = Math.min(
      (width - PICTURE_W * k) / 2,
      (height - PICTURE_H * k) / 2,
    );
    drawCabinetFrame(
      this.cabinet,
      MENU_W / 2 - w / 2,
      MENU_H / 2 - h / 2,
      w,
      h,
      Math.min(28, Math.max(4, margin)) / zoom,
    );
  }

  /**
   * The words on the picture, at the screen's own resolution like the menu: each is set at its
   * size in screen pixels and shrunk by the camera's zoom. Under the cards, over the picture.
   */
  private letter(words: Word[]): void {
    const zoom = this.cameras.main.zoom;
    const scale = this.k / zoom;
    const left = MENU_W / 2 - (PICTURE_W * scale) / 2;
    const top = MENU_H / 2 - (PICTURE_H * scale) / 2;
    const size = `${TEXT_SIZE * this.k}px`;
    words.forEach((word, i) => {
      const label = (this.labels[i] ??= this.add
        .text(0, 0, "", { fontFamily: FONT, color: TEXT_COLOUR })
        .setDepth(-0.5));
      if (label.style.fontSize !== size) label.setFontSize(size);
      if (label.text !== word.text) label.setText(word.text);
      label
        .setVisible(true)
        .setScale(1 / zoom)
        .setOrigin(word.align === "center" ? 0.5 : 0, 0)
        .setPosition(
          left + word.x * scale,
          top + word.y * scale - label.getTextMetrics().ascent / zoom,
        );
    });
    for (const label of this.labels.slice(words.length))
      label.setVisible(false);
  }

  private show(page: Page): void {
    if (page !== this.page) this.since = this.time.now;
    const same = page === this.page;
    this.page = page;
    for (const t of this.things) t.destroy();
    this.things = [];
    this.buttons = [];
    this.timeLine = undefined;
    this.cardSize = undefined;
    this.flourish = undefined;
    if (!same) this.focus = 0;
    this.marker.clear();
    if (page === "game") {
      this.layout();
      return this.gameButtons();
    }
    if (page === "menu") this.menuPage();
    else if (page === "howto") this.howToPage();
    else if (page === "board") this.boardPage();
    else if (page === "paused") this.pausedCard();
    else if (page === "over") this.overCard();
    else this.wonCard();
    this.layout();
  }

  /** The pause button, in the picture's corner; the rest of the screen jumps. */
  private gameButtons(): void {
    const w = this.picture.displayWidth;
    const h = this.picture.displayHeight;
    const b = button(
      this,
      MENU_W / 2 + w / 2 - 112,
      MENU_H / 2 - h / 2 + 8,
      104,
      onTouch() ? 56 : 52,
      "Pause",
      () => this.pause(),
    );
    this.things.push(b);
  }

  private card(w: number, h: number, title: string): number {
    const x = (MENU_W - w) / 2;
    const y = (MENU_H - h) / 2;
    this.cardSize = { w, h };
    this.things.push(panel(this, x, y, w, h));
    this.words(title, y + 36, true);
    return y;
  }

  private words(text: string, y: number, title = false, wrap = 520): number {
    const t = this.add
      .text(MENU_W / 2, y, text, {
        ...(title ? (onTouch() ? fontPx(4) : TEXT.title) : bodyText()),
        color: INK.ink,
        align: "center",
        wordWrap: { width: wrap },
      })
      .setOrigin(0.5, 0);
    this.things.push(t);
    return y + t.height;
  }

  private choices(list: Choice[], y: number, w = 380, step = 54): void {
    list.forEach((choice, i) => {
      const ui = button(
        this,
        (MENU_W - w) / 2,
        y + i * step,
        w,
        // Taller by touch, where a large card has a zoom under 1.
        onTouch() ? 56 : 48,
        choice.label,
        () => {
          this.focus = i;
          this.choose(i);
        },
      );
      this.things.push(ui);
      this.buttons.push({ ui, choice });
    });
    // The marker shows where the keys are; by touch there are none to show.
    this.drawMarker(!onTouch());
  }

  private menuPage(): void {
    const top = this.card(640, 520, "The Lamplighter");
    const run = this.box[this.slot];
    const line = this.firstVisit
      ? LANTERN_FIRST_LINE
      : run
        ? `Lamps lit: ${run.lamps} of ${LAMPS}. Lives: ${run.lives}.`
        : "Carry the flame and light twelve lamps.";
    let y = this.words(line, top + 72, false, 580);
    if (this.box.won) this.wonMark(MENU_W / 2 + 230, top + 30);
    const time = boxTimeWords(this.state);
    if (time) {
      y = this.words(time, y);
      this.timeLine = this.things.at(-1) as Phaser.GameObjects.Text;
    }
    this.choices(
      [
        {
          label: run ? "The twelve lamps: go on" : "The twelve lamps: start",
          act: () => this.startLamps(),
        },
        {
          label: `Easier setting: ${this.box.easy ? "on" : "off"}`,
          act: () => {
            this.box.easy = !this.box.easy;
            this.firstVisit = false;
            this.keep();
            this.show("menu");
          },
        },
        { label: "The endless road", act: () => this.show("board") },
        { label: "How to play", act: () => this.show("howto") },
        { label: "Leave", act: () => this.leave() },
      ],
      Math.max(top + 134, y + 10),
      380,
      64,
    );
  }

  /** The mark on the menu of one who has lit all twelve. */
  private wonMark(x: number, y: number): void {
    this.things.push(
      this.add
        .text(x, y, "Won", {
          ...TEXT.body,
          color: INK.ink,
          backgroundColor: "#f0d040",
          padding: { x: 8, y: 2 },
        })
        .setOrigin(0.5, 0),
    );
  }

  private howToPage(): void {
    const top = this.card(780, 520, "How to play");
    let y = top + 82;
    const gap = onTouch() ? 6 : 14;
    for (const line of HOW_TO) y = this.words(line, y, false, 700) + gap;
    this.choices([{ label: "Back", act: () => this.toMenu() }], top + 448, 220);
  }

  private table(y: number): void {
    const rows = lanternBoard(this.box.best);
    const half = Math.ceil(rows.length / 2);
    const step = onTouch() ? 29 : 24;
    rows.forEach((r, i) => {
      const x = i < half ? 250 : 530;
      const at = y + (i % half) * step;
      const style = { ...bodyText(), color: r.you ? INK.gold : INK.ink };
      this.things.push(
        this.add.text(x, at, r.name, style),
        this.add.text(x + 180, at, String(r.score), style).setOrigin(1, 0),
      );
    });
  }

  private boardPage(): void {
    const top = this.card(640, 520, "The endless road");
    this.words("One flame. The villagers have tried it.", top + 78);
    this.table(top + 118);
    this.choices(
      [
        { label: "Start", act: () => this.startEndless() },
        { label: "Back", act: () => this.toMenu() },
      ],
      top + 340,
      300,
      60,
    );
  }

  private pausedCard(): void {
    const top = this.card(440, 290, "Paused");
    this.choices(
      [
        { label: "Go on", act: () => this.show("game") },
        { label: "Back to the box", act: () => this.toMenu() },
        { label: "Leave", act: () => this.leave() },
      ],
      top + 96,
      300,
      60,
    );
  }

  private overCard(): void {
    const game = this.game_!;
    const run = game.run;
    if (run) {
      const top = this.card(560, 300, "The flame is out");
      this.words(
        `All lives are gone. You lit ${run.lamps} of ${LAMPS} lamps.`,
        top + 90,
      );
      this.choices(
        [
          {
            label: "Start again from the first lamp",
            act: () => this.startLamps(true),
          },
          { label: "Back to the box", act: () => this.toMenu() },
        ],
        top + 160,
        400,
        60,
      );
      return;
    }
    const top = this.card(640, 530, `Score ${game.score}`);
    this.words(
      `${game.distance} paces, ${game.endlessOil} oil, ${game.endlessMoths} moths.${this.newBest ? " Your best yet." : ""}`,
      top + 76,
    );
    this.table(top + 116);
    this.choices(
      [
        { label: "Again", act: () => this.startEndless() },
        { label: "Back to the box", act: () => this.toMenu() },
      ],
      top + 344,
      300,
      60,
    );
  }

  private wonCard(): void {
    const top = this.card(600, 500, "All twelve lamps are lit");
    this.words(
      this.newWin
        ? "Korvi will hear of this. Look in your mailbox tomorrow."
        : "The whole road is bright again.",
      top + 82,
    );
    this.flourishWin(top + 168);
    this.choices(
      [
        { label: "Back to the box", act: () => this.toMenu() },
        { label: "The endless road", act: () => this.startEndless() },
      ],
      top + 366,
      300,
      60,
    );
  }

  /** The prize under its twelve lamps: they light one by one and glow, and moths rise past the box. */
  private flourishWin(y: number): void {
    const lamps = this.add.graphics();
    const box = this.add
      .image(MENU_W / 2, y + 16, cabinetKey(0))
      .setOrigin(0.5, 0)
      .setScale(3.5);
    const moths = [-150, -100, 105, 155, -70, 70].map((x, i) => {
      const image = this.add.image(MENU_W / 2 + x, y, "lb-moth-0").setScale(3);
      return { image, x: MENU_W / 2 + x, phase: i / 6 };
    });
    this.things.push(lamps, box, ...moths.map((m) => m.image));
    this.flourish = (ms) => {
      box.setTexture(cabinetKey(Math.floor(ms / 180) % 6));
      lamps.clear();
      for (let i = 0; i < LAMPS; i++) {
        const x = MENU_W / 2 - 198 + i * 36;
        const lit = ms > i * 110;
        if (lit)
          lamps
            .fillStyle(0xff9a14, 0.3 + 0.2 * Math.sin(ms / 260 - i / 2))
            .fillCircle(x, y - 8, 17);
        lamps.fillStyle(0x170f0b);
        lamps.fillRect(x - 3, y - 26, 6, 4).fillRect(x - 9, y - 22, 18, 24);
        lamps.fillRect(x - 3, y + 2, 6, 8);
        lamps.fillStyle(lit ? 0xffd23c : 0x5a3a30);
        lamps.fillRect(x - 5, y - 18, 10, 16);
      }
      for (const m of moths) {
        const up = (ms / 2600 + m.phase) % 1;
        m.image
          .setTexture(`lb-moth-${[0, 1, 2, 1][Math.floor(ms / 90) % 4]}`)
          .setPosition(
            m.x + Math.sin(ms / 300 + m.phase * 9) * 8,
            y + 165 - up * 130,
          )
          .setAlpha(Math.min(1, up * 6, (1 - up) * 4));
      }
    };
    this.flourish(0);
  }

  /** Dev builds: what is on the screen, and a short cut to the lamp, for the playtest. */
  private hooks(): void {
    Object.assign(window, {
      lanternState: () => ({
        page: this.page,
        phase: this.game_?.phase,
        x: this.game_?.hero.x,
        y: this.game_?.hero.y,
        lamps: this.game_?.run?.lamps,
        lives: this.game_?.run?.lives,
        easy: this.box.easy,
      }),
      lanternSkip: () => this.game_?.skipToLamp(),
    });
  }
}

/**
 * Alone, the clock stands still at a box. A guest's runs on with the host's (note 157), and
 * nothing else on the box's screen would tell them: undefined when it stands still.
 */
export function boxTimeWords(state: GameState): string | undefined {
  const net = currentSession();
  if (!(net instanceof GuestSession)) return undefined;
  // The farm under the box is paused, so the host's time is read from the session itself.
  const minutes = net.client.minutes ?? state.day.clock.minutes;
  const late = minutes >= MIDNIGHT ? " It is late: time for bed." : "";
  return late ? `${clockText(minutes)}.${late}` : clockText(minutes);
}

export const onTouch = (): boolean => loadDeviceSettings().profile === "touch";

/** The cards' body text: a step larger on touch, where the screen is small in the hand. */
export const bodyText = () =>
  onTouch() ? { ...TEXT.body, ...fontPx(3) } : TEXT.body;

/** The buttons down on any gamepad, by their standard numbers. */
export function heldOnPads(): Set<number> {
  const down = new Set<number>();
  for (const pad of navigator.getGamepads?.() ?? [])
    pad?.buttons.forEach((b, i) => b.pressed && down.add(i));
  return down;
}

const copy = (run: Run): Run => ({
  ...run,
  taken: [...run.taken],
  moths: [...run.moths],
  lost: [...run.lost],
});
