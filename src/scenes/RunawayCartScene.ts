/**
 * The Runaway Cart (note 171) in the game: the title, the cards and the ride over the paused
 * farm, set up as the lantern box is. The rules are in `core/cartgame.ts`, what the box
 * remembers in `core/cartbox.ts`, the picture in `cart-art.ts`. Sounds come later (`hear`).
 */
import Phaser from "phaser";
import content from "../content/runaway-cart.json";
import { audio } from "../audio/engine";
import {
  CART_BOX,
  cartBoard,
  keepCartBox,
  keepCartGame,
  loadCartBox,
  type CartBox,
} from "../core/cartbox";
import {
  CART_RIDES,
  CartGame,
  ENDLESS_NAME,
  newCartSave,
  type CartGameEvent,
} from "../core/cartgame";
import { DEBUG_TOOLS } from "../core/debugtools";
import type { GameState } from "../core/save";
import { MENU_H, MENU_W } from "../core/view";
import { CELLAR_PLACE, type Cart, type Input } from "../core/runawaycart";
import {
  CartArt,
  loadCartSheets,
  PICTURE_H,
  PICTURE_W,
  type Word,
} from "./cart-art";
import { CartSound } from "./cart-sound";
import { currentSession, GuestSession } from "../net/session";
import { takeEsc } from "./escape";
import { drawCabinetFrame } from "./lantern-art";
import { boxFrameKey } from "./box-art";
import { bodyText, boxTimeWords, heldOnPads, onTouch } from "./LanternBoxScene";
import { cardZoom, pictureScale, type BoxCard } from "../core/boxscreen";
import { keepBlended } from "./box-picture";
import { centreView, WINDOW_FILL } from "./panel";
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

/**
 * Debug only: begin at a ride (a place in `CART_RIDES`) and a signal post. Such a run is
 * practice and nothing of it is kept. Without a ride the box opens on its title.
 */
export interface CartStart {
  ride?: number;
  post?: number;
  easy?: boolean;
}

type Page =
  | "title"
  | "confirm"
  | "howto"
  | "intro"
  | "game"
  | "paused"
  | "tally"
  | "over"
  | "won";

/** A card that comes up during play takes no press for this long, so a late jump chooses nothing. */
const CARD_GUARD = 600;

/** Picture rows the name sign takes at the top of the title. */
const SIGN_ROWS = 62;
/** Picture rows the top bar takes, and a little air. */
const BAR_ROWS = 19;
/** Picture rows the won card may take, under the top bar and over the goat in the hay. */
const WON_ROWS = 82;
/** The prize cabinet's screen in its picture: left, top, width, height. */
const SCREEN = [6, 21, 19, 14] as const;
/** The prize comes to life: dark until the first, flickering until the second (ms). */
const FLICKER_AT = 600;
const LIT_AT = 1500;
/** The wheel takes this long to get up to speed, then turns a frame at this pace (ms). */
const SPIN_UP = 1600;
const FRAME_MS = 140;

const HOW_TO: { text: string; icons: string[] }[] = [
  {
    text: "Get the goat down and win this box for your own house.",
    icons: ["mark-finish"],
  },
  {
    text: "Jump with a tap, a click or a key. Hold to jump higher.",
    icons: ["goat-rise"],
  },
  {
    text: "The faster you go, the further you jump. Downhill makes you fast.",
    icons: ["goat-fast-0"],
  },
  {
    text: `${rules.carrotsForLife} carrots give a life. So do both pies of a ride.`,
    icons: ["icon-carrot", "icon-pie"],
  },
  {
    text: `You have ${rules.lives} lives, filled up again after each ride. A crash goes back to the last signal post. Lose them all and you start from ride 1.`,
    icons: ["icon-life"],
  },
];

interface Choice {
  label: string;
  act: () => void;
}

export class RunawayCartScene extends Phaser.Scene {
  private from: CartStart = {};
  private state!: GameState;
  private box!: CartBox;
  private art!: CartArt;
  private noise!: CartSound;
  /** The run being played, or null at the title. */
  private game_: CartGame | null = null;
  /** The ride that drifts by behind the title. */
  private backdrop!: CartGame;
  private page: Page = "title";
  private since = 0;
  private practice = false;
  /** The best score on the endless line as the run began. */
  private bestBefore = 0;
  private newWin = false;
  /** Moves the prize on the card of a first win, by the time since the card came up. */
  private prize: ((ms: number) => void) | undefined;
  private firstVisit = false;
  private picture!: Phaser.GameObjects.Image;
  private cabinet!: Phaser.GameObjects.Graphics;
  private marker!: Phaser.GameObjects.Graphics;
  private labels: Phaser.GameObjects.Text[] = [];
  /** Screen pixels to a picture pixel. */
  private k = 1;
  /** The time of day, over the ride and on the title, while the clock runs. */
  private timeTag!: Phaser.GameObjects.Text;
  /** The time of day on the title, while it is up. */
  private timeLine: Phaser.GameObjects.Text | undefined;
  private things: { destroy(): void }[] = [];
  private cardSize: BoxCard | undefined;
  private zoom = 0;
  private buttons: { ui: UiButton; choice: Choice }[] = [];
  private focus = 0;
  private readonly held = new Set<string>();
  private pressed = false;
  private padWas = new Set<number>();
  /** Dev and playtests: a faster clock, and what a frame of the picture costs. */
  private clock = 1;
  private readonly cost = { frames: 0, ms: 0, worst: 0 };

  constructor() {
    super(CART_BOX);
  }

  init(data: CartStart): void {
    this.from = data ?? {};
  }

  preload(): void {
    loadCartSheets(this);
  }

  create(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.box = loadCartBox(this.state.cartBox);
    this.firstVisit = !this.box.seen;
    this.practice = this.from.ride !== undefined;
    this.game_ = null;
    this.newWin = false;
    this.things = [];
    this.buttons = [];
    this.labels = [];
    this.held.clear();
    this.pressed = false;
    // The scene is used again: nothing of the last visit stays chosen.
    this.page = "title";
    this.focus = 0;
    this.clock = 1;
    this.padWas = heldOnPads();
    this.input.addPointer(2);
    this.add
      .rectangle(MENU_W / 2, MENU_H / 2, WINDOW_FILL, WINDOW_FILL, 0x170f0b)
      .setDepth(-2);
    this.cabinet = this.add.graphics().setDepth(-1);
    this.art = new CartArt(this);
    this.noise = new CartSound().follow(this.events);
    this.backdrop = new CartGame(newCartSave(false));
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
      .setDepth(-0.4)
      .setVisible(false);
    this.listen();
    this.layout();
    if (this.practice) this.practise(this.from);
    else {
      this.box.seen = true;
      this.keep();
      this.toTitle();
    }
    if (DEBUG_TOOLS) this.hooks();
  }

  // ---- what is kept

  /** Put the run and the box into the player's record; a guest's go to the host. */
  private keep(): void {
    if (this.practice) return;
    const game = this.game_;
    if (game) {
      this.newWin ||= game.won && !this.box.won;
      keepCartGame(this.box, game);
    }
    keepCartBox(this.state, this.box);
    const net = currentSession();
    if (net instanceof GuestSession)
      net.sendIntent({ kind: "cart-box", box: this.state.cartBox });
  }

  /** The run left half way on the chosen setting. */
  private get kept() {
    return this.box[this.box.easy ? "easier" : "standard"];
  }

  // ---- playing

  /** From a ride card on: a run kept, a new one or the endless line. */
  private play(game: CartGame): void {
    this.game_ = game;
    this.newWin = false;
    this.bestBefore = this.art.best = this.box.best;
    // The brake lever is let go.
    audio.sfx("cart.track-swing");
    this.fresh();
    this.keep();
    this.show("intro");
  }

  private newRun(easy = this.box.easy): void {
    this.play(new CartGame(newCartSave(easy)));
  }

  private startEndless(): void {
    this.play(CartGame.endless(Math.floor(Math.random() * 1e9)));
  }

  /** Debug's practice run, from any ride and post. */
  private practise(from: CartStart): void {
    const save = newCartSave(from.easy ?? false);
    const which = from.ride ?? 0;
    // The hidden ride comes with the pies that open it.
    if (which === rules.rides) {
      save.ride = CELLAR_PLACE;
      save.taken = ["0:p:0", "0:p:1", "1:p:0", "1:p:1"];
    } else save.ride = which;
    save.post = from.post ?? -1;
    this.play(new CartGame(save));
  }

  /** A fresh picture for a cart that stands at the start or a post. */
  private fresh(): void {
    this.art.reset(this.game_!);
    this.held.clear();
    this.pressed = false;
  }

  /** Every event of the game. Sounds belong here. */
  private hear(e: CartGameEvent): void {
    const game = this.game_!;
    this.art.happened(e, game);
    this.noise.hear(e);
    if (e.type === "restart") {
      this.held.clear();
      this.pressed = false;
    } else if (e.type === "save") this.keep();
    else if (e.type === "ridedone") this.show("tally");
    else if (e.type === "over" || e.type === "won") this.show(e.type);
  }

  private pause(): void {
    if (this.page !== "game") return;
    this.held.clear();
    this.pressed = false;
    this.show("paused");
  }

  /**
   * The run is put down and kept. In the air, by choice, that is a fall; not when the night
   * or a lost host closes the box.
   */
  private putDown(byChoice = true): void {
    if (!this.game_) return;
    this.game_.leave(byChoice);
    this.keep();
    this.game_ = null;
  }

  private toTitle(): void {
    this.putDown();
    this.practice = false;
    this.art.reset(this.backdrop);
    this.art.drift(this.backdrop, 0);
    this.show("title");
  }

  /** Back to the farm. */
  private leave(): void {
    this.putDown();
    this.scene.stop();
    this.scene.resume("farm");
  }

  /** Esc and the tablet's back button: one step back. */
  private back(): void {
    takeEsc(this);
    if (this.page === "game") this.pause();
    else if (this.page === "paused") this.show("game");
    else if (this.page === "title") this.leave();
    else this.toTitle();
  }

  private showTime(): void {
    const playing = this.page === "game" || this.page === "paused";
    const words = boxTimeWords(this.state);
    this.timeTag.setVisible(!!words && playing);
    if (!words) return;
    if (this.timeLine && this.timeLine.text !== words)
      this.timeLine.setText(words);
    if (this.timeTag.text !== words) this.timeTag.setText(words);
    // Under the top bar on the left, across from the pause button.
    const h = this.picture.displayHeight;
    this.timeTag.setPosition(
      MENU_W / 2 - this.picture.displayWidth / 2 + 8,
      MENU_H / 2 - h / 2 + (h * 21) / PICTURE_H,
    );
  }

  override update(_time: number, delta: number): void {
    if (this.cameras.main.zoom !== this.zoom) this.layout();
    this.readPad();
    this.prize?.(this.time.now - this.since);
    this.showTime();
    this.noise.frame(this.game_, this.page, delta / 1000);
    // A finger lifted or lost without a word from the screen holds nothing.
    for (const p of this.input.manager.pointers)
      if (!p.isDown) this.held.delete(`pointer${p.id}`);
    const seconds = Math.min(delta, 50) / 1000;
    const game = this.game_;
    if (!game) {
      this.art.drift(this.backdrop, seconds, this.page === "title");
      this.letter([]);
      return;
    }
    const dt = seconds * this.clock;
    if (this.page === "game" && game.cart.x < game.stopAt) {
      const down = this.pressed;
      this.pressed = false;
      for (const e of game.tick(dt, this.held.size > 0, down)) this.hear(e);
      this.art.advance(game, dt);
    } else if (this.page === "won") this.art.advance(game, dt);
    // The cost of the picture alone: drawing it and its words.
    const began = performance.now();
    this.letter(this.art.render(game, this.page !== "game"));
    const ms = performance.now() - began;
    this.cost.frames++;
    this.cost.ms += ms;
    this.cost.worst = Math.max(this.cost.worst, ms);
  }

  // ---- input

  private listen(): void {
    this.input.on(
      "pointerdown",
      (p: Phaser.Input.Pointer, over: Phaser.GameObjects.GameObject[]) => {
        if (over.length > 0) return;
        // A press that closes the ride card does not jump as well.
        if (this.page === "intro") return this.show("game");
        if (this.page !== "game") return;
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
      "KeyX",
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
      } else if (e.code === "KeyP" && this.page === "paused") this.show("game");
      else if (prev.has(e.code)) this.moveFocus(-1);
      else if (next.has(e.code)) this.moveFocus(1);
      else if (choose.has(e.code)) this.choose(this.focus);
    };
    const release = (e: KeyboardEvent) => this.held.delete(e.code);
    kb?.on("keydown", down);
    kb?.on("keyup", release);
    // Kept here too, before the farm writes its record as the window is hidden or closed.
    const lost = () => {
      this.held.clear();
      this.keep();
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
      this.putDown(false);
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
      this.held.delete("pad");
      if (newly(12)) this.moveFocus(-1);
      if (newly(13)) this.moveFocus(1);
      // Left and right, for the buttons that stand side by side.
      if (newly(14)) this.moveFocus(-1);
      if (newly(15)) this.moveFocus(1);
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
    const guarded = ["tally", "over", "won"].includes(this.page);
    if (guarded && this.time.now - this.since < CARD_GUARD) return;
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

  /** The words on the picture, at the screen's own resolution. */
  private letter(words: Word[]): void {
    const zoom = this.cameras.main.zoom;
    const scale = this.k / zoom;
    const left = MENU_W / 2 - (PICTURE_W * scale) / 2;
    const top = MENU_H / 2 - (PICTURE_H * scale) / 2;
    for (let i = 0; i < words.length; i++) {
      const word = words[i]!;
      const label = (this.labels[i] ??= this.add
        .text(0, 0, "", { fontFamily: FONT })
        .setStroke("#0b0f1f", 4)
        .setDepth(-0.5));
      const size = `${Math.round(word.size * this.k)}px`;
      if (label.style.fontSize !== size) {
        label.setFontSize(size);
        label.setStroke("#0b0f1f", Math.max(2, 2.5 * this.k));
      }
      if (label.style.color !== word.colour) label.setColor(word.colour);
      if (label.text !== word.text) label.setText(word.text);
      label
        .setVisible(true)
        .setScale(1 / zoom)
        .setOrigin(word.align === "center" ? 0.5 : 0, 0)
        .setPosition(
          left + word.x * scale,
          top + word.y * scale - label.getTextMetrics().ascent / zoom,
        );
    }
    for (let i = words.length; i < this.labels.length; i++)
      this.labels[i]!.setVisible(false);
  }

  private show(page: Page): void {
    if (page !== this.page) this.since = this.time.now;
    const same = page === this.page;
    this.page = page;
    if (page === "game") this.game_!.go();
    for (const t of this.things) t.destroy();
    this.things = [];
    this.buttons = [];
    this.timeLine = undefined;
    this.prize = undefined;
    this.cardSize = undefined;
    if (!same) {
      this.focus = 0;
      this.held.clear();
      this.pressed = false;
    }
    this.marker.clear();
    if (page === "game") {
      this.layout();
      return this.gameButtons();
    }
    if (page === "title") this.titlePage();
    else if (page === "confirm") this.confirmCard();
    else if (page === "howto") this.howToPage();
    else if (page === "intro") this.introCard();
    else if (page === "paused") this.pausedCard();
    else if (page === "tally") this.tallyCard();
    else if (page === "over") this.overCard();
    else this.wonCard();
    this.layout();
  }

  /** The pause button, under the top bar on the right; the rest of the screen jumps. */
  private gameButtons(): void {
    const w = this.picture.displayWidth;
    const h = this.picture.displayHeight;
    const b = button(
      this,
      MENU_W / 2 + w / 2 - 112,
      MENU_H / 2 - h / 2 + (h * 21) / PICTURE_H,
      104,
      onTouch() ? 56 : 52,
      "Pause",
      () => this.pause(),
    );
    this.things.push(b);
  }

  /**
   * The top of a card that should stay within `rows` of the picture from `first` down: the
   * camera steps back if need be. Where that makes the buttons too small, the card runs on
   * below the picture, and moves up only as far as the window makes it.
   */
  private place(
    w: number,
    h: number,
    first: number,
    rows: number,
  ): { y: number; room: number } {
    this.cardSize = { w, h, share: rows / PICTURE_H };
    this.layout();
    const picture = this.picture.displayHeight;
    const room = (picture * rows) / PICTURE_H;
    const y = MENU_H / 2 - picture / 2 + (picture * first) / PICTURE_H;
    if (h <= room + 8) return { y, room };
    const half = this.scale.gameSize.height / this.zoom / 2;
    const low = MENU_H / 2 + half - h - 4;
    return { y: Math.max(MENU_H / 2 - half + 4, Math.min(y, low)), room: h };
  }

  private board(x: number, y: number, w: number, h: number): void {
    // No braid on the top edge: it would lie over the words.
    this.things.push(panel(this, x, y, w, h, "panel", false));
  }

  /** A card in the middle with a title, lines of text and buttons under them. */
  private card(title: string, lines: string[], choices: Choice[]): void {
    const w = 600;
    const h = 130 + lines.length * 36 + choices.length * 60;
    const y = (MENU_H - h) / 2;
    this.cardSize = { w, h };
    this.board((MENU_W - w) / 2, y, w, h);
    let row = this.words(title, y + 28, true) + 10;
    for (const line of lines) row = this.words(line, row) + 6;
    const below = y + h - choices.length * 60 - 14;
    choices.forEach((choice, i) =>
      this.choice(choice, (MENU_W - 400) / 2, below + i * 60, 400),
    );
    this.drawMarker(!onTouch());
  }

  private choice(
    choice: Choice,
    x: number,
    y: number,
    w: number,
    h = 48,
  ): void {
    const i = this.buttons.length;
    const ui = button(this, x, y, w, h, choice.label, () => {
      this.focus = i;
      this.choose(i);
    });
    this.things.push(ui);
    this.buttons.push({ ui, choice });
  }

  private words(
    text: string,
    y: number,
    title = false,
    wrap = 560,
    x = MENU_W / 2,
  ): number {
    const t = this.add
      .text(x, y, text, {
        ...(title ? (onTouch() ? fontPx(4) : TEXT.title) : bodyText()),
        color: INK.ink,
        align: "center",
        wordWrap: { width: wrap },
      })
      .setOrigin(0.5, 0);
    this.things.push(t);
    return y + t.height;
  }

  private readonly leaveChoice: Choice = {
    label: "Leave",
    act: () => this.leave(),
  };

  private readonly titleChoice: Choice = {
    label: "Back to the title",
    act: () => this.toTitle(),
  };

  /** The name sign over the drifting ride, and the buttons under it. */
  private titlePage(): void {
    const kept = this.kept;
    const time = boxTimeWords(this.state);
    // A win comes first: it may be from the first visit, still going on.
    const status = this.box.won
      ? "The goat has made it down."
      : this.firstVisit
        ? "Korvi built this box. A goat, a cart and no brake."
        : "Get the goat down the mountain.";
    const rows = (kept ? 2 : 1) + 1 + 2;
    const w = 600;
    // Touch's body text is a step larger, so its lines take more room.
    const h = (onTouch() ? 120 : 110) + rows * 54 + (time ? 30 : 0);
    const { y, room } = this.place(w, h, SIGN_ROWS, PICTURE_H - SIGN_ROWS - 4);
    let row = y + Math.max(0, (room - h) / 2);
    this.board((MENU_W - w) / 2, row, w, h);
    if (this.box.won) this.wonMark(MENU_W / 2 + 236, row + 32);
    row = this.words(status, row + 28) + 8;
    if (time) {
      row = this.words(time, row) + 6;
      this.timeLine = this.things.at(-1) as Phaser.GameObjects.Text;
    }
    const wide = 460;
    const x = (MENU_W - wide) / 2;
    const add = (choice: Choice) => {
      this.choice(choice, x, row, wide);
      row += 54;
    };
    if (kept)
      add({
        label: `Go on: ride ${Math.min(kept.ride, rules.rides - 1) + 1} of ${rules.rides}, lives ${kept.lives}`,
        act: () => this.play(new CartGame(this.kept!)),
      });
    add({
      label: "New run",
      act: () => (this.kept ? this.show("confirm") : this.newRun()),
    });
    add({ label: ENDLESS_NAME, act: () => this.startEndless() });
    add({
      label: `Easier setting: ${this.box.easy ? "on" : "off"}`,
      act: () => {
        this.box.easy = !this.box.easy;
        this.keep();
        this.show("title");
      },
    });
    row =
      this.words(
        `Easier: slower, wider landings, ${rules.easyLives} lives. Same prize.`,
        row - 2,
        false,
        580,
      ) + 8;
    const half = (wide - 12) / 2;
    this.choice(
      { label: "How to play", act: () => this.show("howto") },
      x,
      row,
      half,
    );
    this.choice(this.leaveChoice, x + half + 12, row, half);
    this.drawMarker(!onTouch());
  }

  private confirmCard(): void {
    const kept = this.kept!;
    this.card(
      "Start a new run?",
      [
        `Your run on ride ${Math.min(kept.ride, rules.rides - 1) + 1}, lives ${kept.lives}, will be lost.`,
      ],
      [
        { label: "Keep my run", act: () => this.toTitle() },
        { label: "Start a new run", act: () => this.newRun() },
      ],
    );
  }

  private howToPage(): void {
    const w = 780;
    const h = 520;
    const x = (MENU_W - w) / 2;
    const y = (MENU_H - h) / 2;
    this.cardSize = { w, h };
    this.board(x, y, w, h);
    this.words("How to play", y + 24, true);
    HOW_TO.forEach(({ text, icons }, i) => {
      const mid = y + 104 + i * 74;
      const cart = icons[0]!.startsWith("goat");
      icons.forEach((name, n) => {
        const key = this.art.icon(
          cart
            ? [
                ["cart-back", 0, 0],
                [name, 0, 0],
                ["cart-front", 0, 0],
                ["wheel-0", 19, 41],
                ["wheel-0", 35, 41],
              ]
            : [[name, 0, 0]],
        );
        const at = x + 96 + (n - (icons.length - 1) / 2) * 52;
        this.things.push(this.add.image(at, mid, key).setScale(cart ? 1.5 : 3));
      });
      const t = this.add
        .text(x + 176, mid, text, {
          ...bodyText(),
          color: INK.ink,
          wordWrap: { width: 560 },
        })
        .setOrigin(0, 0.5);
      this.things.push(t);
    });
    this.choice(
      { label: "Back", act: () => this.toTitle() },
      (MENU_W - 220) / 2,
      y + h - 68,
      220,
      onTouch() ? 56 : 48,
    );
    this.drawMarker(!onTouch());
  }

  private introCard(): void {
    const game = this.game_!;
    if (game.isEndless) return this.lineStartCard();
    this.card(
      game.rideName,
      [
        `Ride ${game.rideAt + 1} of ${rules.rides}`,
        ...(game.run.easy ? ["Easier setting"] : []),
        ...(game.isCellar
          ? ["All four pies! The cart turns off down a secret hatch."]
          : []),
        game.hint,
      ],
      [{ label: "Go", act: () => this.show("game") }, this.titleChoice],
    );
  }

  private pausedCard(): void {
    this.card(
      "Paused",
      !this.practice && this.game_!.leavingIsFall
        ? ["You are in the air. Leaving now counts as a crash."]
        : [],
      [
        { label: "Go on", act: () => this.show("game") },
        this.titleChoice,
        this.leaveChoice,
      ],
    );
  }

  private tallyCard(): void {
    const game = this.game_!;
    const { carrots, pies, piesThere, lost } = game.tally;
    this.card(
      `${game.rideName}: done`,
      [
        `Carrots: ${carrots}`,
        `Pies: ${pies} of ${piesThere}`,
        `Lives lost: ${lost}`,
      ],
      [
        {
          label: "Next ride",
          act: () => {
            game.next();
            this.fresh();
            this.keep();
            this.show("intro");
          },
        },
        this.titleChoice,
      ],
    );
  }

  /** Before a run on the endless line: what counts, and the scores to beat. */
  private lineStartCard(): void {
    const { carrotPoints, piePoints } = content.endless;
    this.lineCard(
      ENDLESS_NAME,
      `One life. A point a tile, ${carrotPoints} a carrot, ${piePoints} a pie.`,
      this.box.best,
      [{ label: "Go", act: () => this.show("game") }, this.titleChoice],
    );
  }

  /** A run on the endless line is over: the score, the best and the villagers' board. */
  private lineOverCard(): void {
    const { score } = this.game_!;
    this.lineCard(
      "End of the line",
      score > this.bestBefore
        ? `Score: ${score}. A new best!`
        : `Score: ${score}. Your best: ${this.box.best}.`,
      Math.max(this.box.best, score),
      [
        { label: "Run again", act: () => this.startEndless() },
        this.titleChoice,
      ],
    );
  }

  /** A card of the endless line: under the top bar, so its words are not cut through. */
  private lineCard(
    title: string,
    line: string,
    best: number,
    choices: [Choice, Choice],
  ): void {
    const rows = cartBoard(best);
    const half = Math.ceil(rows.length / 2);
    const step = onTouch() ? 32 : 28;
    const w = 640;
    const h = 196 + half * step;
    const place = this.place(w, h, BAR_ROWS, PICTURE_H - BAR_ROWS - 2);
    const y = place.y + Math.max(0, (place.room - h) / 2);
    this.board((MENU_W - w) / 2, y, w, h);
    let row = this.words(title, y + 24, true) + 6;
    row = this.words(line, row, false, 600) + 14;
    rows.forEach((r, i) => {
      const x = MENU_W / 2 + (i < half ? -260 : 40);
      const at = row + (i % half) * step;
      const style = { ...bodyText(), color: r.you ? INK.gold : INK.ink };
      this.things.push(
        this.add.text(x, at, r.name, style),
        this.add.text(x + 220, at, String(r.score), style).setOrigin(1, 0),
      );
    });
    const below = y + h - 66;
    this.choice(choices[0], MENU_W / 2 - 288, below, 280);
    this.choice(choices[1], MENU_W / 2 + 8, below, 280);
    this.drawMarker(!onTouch());
  }

  private overCard(): void {
    const game = this.game_!;
    if (game.isEndless) return this.lineOverCard();
    const easy = game.run.easy;
    this.card(
      "No lives left",
      ["The goat is fine. It wants another go."],
      [
        {
          label: "Start again from ride 1",
          act: () => this.newRun(easy),
        },
        this.titleChoice,
      ],
    );
  }

  /** The mark on the title of one who has won: the finish flag and the word. */
  private wonMark(x: number, y: number): void {
    const plate = this.add.graphics();
    plate.fillStyle(0x170f0b).fillRoundedRect(x - 48, y - 19, 96, 38, 8);
    plate.fillStyle(0x96c8ff).fillRoundedRect(x - 45, y - 16, 90, 32, 6);
    const flag = this.add
      .image(x - 24, y, this.art.icon([["mark-finish", 0, 0]]))
      .setScale(2);
    const word = this.add
      .text(x + 14, y, "Won", { ...TEXT.body, color: INK.ink })
      .setOrigin(0.5);
    this.things.push(plate, flag, word);
  }

  /**
   * High up and low in height, so the goat in the hay stays in view. The first win shows the
   * prize beside the words; later ones are shorter.
   */
  private wonCard(): void {
    const game = this.game_!;
    const seconds = Math.round(game.time);
    const time = `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
    const carrots = game.run.taken.filter(
      (k) => k.split(":")[1] === "c",
    ).length;
    const first = this.newWin;
    const w = 760;
    const h = first ? 252 : 212;
    const { y } = this.place(w, h, BAR_ROWS, WON_ROWS);
    const left = (MENU_W - w) / 2;
    this.board(left, y, w, h);
    // The words keep clear of the prize.
    const side = first ? 140 : 0;
    const wrap = w - side - 60;
    const mid = MENU_W / 2 + side / 2;
    let row = this.words("The goat made it down!", y + 22, true, wrap, mid) + 6;
    row =
      this.words(
        `Time: ${time}   Carrots: ${carrots}   Pies: ${game.pies} of ${rules.rides * rules.piesForLife}`,
        row,
        false,
        wrap,
        mid,
      ) + 4;
    this.words(
      first
        ? "This cart box is yours. Korvi sends it with tomorrow's mail."
        : "The goat would do it all again.",
      row,
      false,
      wrap,
      mid,
    );
    if (first) this.showPrize(left + 40, y + 20);
    const bh = onTouch() ? 56 : 48;
    [
      {
        label: ENDLESS_NAME,
        act: () => {
          this.putDown();
          this.startEndless();
        },
      },
      this.titleChoice,
      this.leaveChoice,
    ].forEach((choice, i) =>
      this.choice(choice, MENU_W / 2 - 346 + i * 234, y + h - bh - 18, 224, bh),
    );
    this.drawMarker(!onTouch());
  }

  /** The player's own cart box comes to life: its screen flickers on, then its wheel turns. */
  private showPrize(x: number, y: number): void {
    const scale = 3;
    const [sx, sy, sw, sh] = SCREEN;
    const glow = this.add.graphics();
    const cab = this.add
      .image(x, y, boxFrameKey(CART_BOX, 0))
      .setOrigin(0)
      .setScale(scale);
    const dark = this.add
      .rectangle(
        x + sx * scale,
        y + sy * scale,
        sw * scale,
        sh * scale,
        0x0b0f1f,
      )
      .setOrigin(0);
    this.things.push(glow, cab, dark);
    this.prize = (ms) => {
      const lit = ms >= LIT_AT;
      // Short, uneven blinks that grow longer.
      const blink =
        ms >= FLICKER_AT && [1, 0, 0, 1, 0, 1, 1, 0, 1][(ms / 100 - 6) | 0];
      dark.setAlpha(lit ? 0 : blink ? 0.15 : 0.96);
      const t = Math.max(0, ms - LIT_AT);
      const turned = t < SPIN_UP ? (t * t) / (2 * SPIN_UP) : t - SPIN_UP / 2;
      cab.setTexture(boxFrameKey(CART_BOX, Math.floor(turned / FRAME_MS) % 6));
      glow.clear();
      const shine = lit ? Math.min(1, t / 500) : blink ? 0.5 : 0;
      for (const r of [60, 48, 36])
        glow
          .fillStyle(0x96c8ff, 0.22 * shine)
          .fillCircle(x + 16 * scale, y + 28 * scale, r);
    };
    this.prize(this.time.now - this.since);
  }

  /** Dev builds: what is on the screen, and the short cuts of the playtest. */
  private hooks(): void {
    Object.assign(window, {
      cartState: () => {
        const game = this.game_;
        const easy = this.box.easy;
        const { focus } = this;
        if (!game) return { page: this.page, easy, focus };
        const { cart, ride } = game;
        return {
          easy,
          focus,
          page: this.page,
          phase: game.phase,
          ride: CART_RIDES.findIndex((r) => r.name === game.rideName),
          x: cart.x,
          y: cart.y,
          speed: cart.vx,
          grounded: cart.grounded,
          finish: ride.finish,
          lives: game.lives,
          post: game.post,
          message: game.message,
          distance: game.distance,
          score: game.score,
          scenery: game.scenery,
          best: this.box.best,
          cost: { ...this.cost },
        };
      },
      /** A rider in place of the player, a faster clock and a place to stop at. */
      cartDrive: (o: {
        pilot?: ((cart: Cart) => Input) | null;
        clock?: number;
        stopAt?: number;
        go?: boolean;
        cannotLose?: boolean;
      }) => {
        const game = this.game_!;
        if (o.pilot !== undefined) game.pilot = o.pilot;
        if (o.clock !== undefined) this.clock = o.clock;
        game.stopAt = o.stopAt ?? Infinity;
        if (o.cannotLose !== undefined) game.cannotLose = o.cannotLose;
        if (o.go) this.show("game");
        return { ride: game.ride, post: game.post };
      },
    });
  }
}

/** The rides by name, for Debug. */
export const cartRideNames = (): string[] => CART_RIDES.map((r) => r.name);
