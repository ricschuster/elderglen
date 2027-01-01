/**
 * The Runaway Cart (note 171) in the game: the cards and the ride over the paused farm, set
 * up as the lantern box is. The rules are in `core/cartgame.ts`, the picture in
 * `cart-art.ts`. Sounds, saving, the box's own menu and the endless line come later: see
 * `hear`, `keep`, `leave` and `init`.
 */
import Phaser from "phaser";
import content from "../content/runaway-cart.json";
import { audio } from "../audio/engine";
import {
  CART_RIDES,
  CartGame,
  newCartSave,
  type CartGameEvent,
} from "../core/cartgame";
import { DEBUG_TOOLS } from "../core/debugtools";
import { MENU_H, MENU_W } from "../core/view";
import { CELLAR_PLACE, type Cart, type Input } from "../core/runawaycart";
import {
  CartArt,
  loadCartSheets,
  PICTURE_H,
  PICTURE_W,
  RUNAWAY_CART,
  type Word,
} from "./cart-art";
import { CartSound } from "./cart-sound";
import { takeEsc } from "./escape";
import { drawCabinetFrame } from "./lantern-art";
import { bodyText, heldOnPads, onTouch } from "./LanternBoxScene";
import { centreView, WINDOW_FILL } from "./panel";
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

/** Where to begin, for Debug: a ride (a place in `CART_RIDES`) and a signal post. */
export interface CartStart {
  ride?: number;
  post?: number;
  easy?: boolean;
}

type Page = "intro" | "game" | "paused" | "tally" | "over" | "won";

/** A card that comes up during play takes no press for this long, so a late jump chooses nothing. */
const CARD_GUARD = 600;

interface Choice {
  label: string;
  act: () => void;
}

export class RunawayCartScene extends Phaser.Scene {
  private from: CartStart = {};
  private art!: CartArt;
  private noise!: CartSound;
  private game_!: CartGame;
  private page: Page = "intro";
  private since = 0;
  private picture!: Phaser.GameObjects.Image;
  private cabinet!: Phaser.GameObjects.Graphics;
  private marker!: Phaser.GameObjects.Graphics;
  private labels: Phaser.GameObjects.Text[] = [];
  /** Screen pixels to a picture pixel. */
  private k = 1;
  private things: { destroy(): void }[] = [];
  private cardSize: { w: number; h: number } | undefined;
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
    super(RUNAWAY_CART);
  }

  init(data: CartStart): void {
    this.from = data ?? {};
  }

  preload(): void {
    loadCartSheets(this);
  }

  create(): void {
    this.things = [];
    this.buttons = [];
    this.labels = [];
    this.held.clear();
    this.pressed = false;
    this.page = "intro";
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
    this.picture = this.add
      .image(MENU_W / 2, MENU_H / 2, this.art.key)
      .setDepth(-0.8);
    this.marker = this.add.graphics().setDepth(10);
    this.listen();
    this.layout();
    this.start(this.from);
    if (DEBUG_TOOLS) this.hooks();
  }

  // ---- playing

  /** A new run, from the ride card of the ride asked for. */
  private start(from: CartStart): void {
    const save = newCartSave(from.easy ?? false);
    const which = from.ride ?? 0;
    // The hidden ride comes with the pies that open it.
    if (which === rules.rides) {
      save.ride = CELLAR_PLACE;
      save.taken = ["0:p:0", "0:p:1", "1:p:0", "1:p:1"];
    } else save.ride = which;
    save.post = from.post ?? -1;
    this.game_ = new CartGame(save);
    this.fresh();
    this.show("intro");
  }

  /** A fresh picture for a cart that stands at the start or a post. */
  private fresh(): void {
    this.art.reset(this.game_);
    this.held.clear();
    this.pressed = false;
  }

  /** Every event of the game. Sounds belong here. */
  private hear(e: CartGameEvent): void {
    this.art.happened(e, this.game_);
    this.noise.hear(e);
    if (e.type === "restart") {
      this.held.clear();
      this.pressed = false;
    } else if (e.type === "save") this.keep();
    else if (e.type === "ridedone") this.show("tally");
    else if (e.type === "over" || e.type === "won") this.show(e.type);
  }

  /**
   * The run is to be kept. Nothing is kept yet: `keepCartGame` of `core/cartbox.ts` on the
   * player's box goes here, as the lantern box's `keep` does.
   */
  private keep(): void {}

  private pause(): void {
    if (this.page !== "game") return;
    this.held.clear();
    this.pressed = false;
    this.show("paused");
  }

  /** Back to the farm. */
  private leave(): void {
    for (const e of this.game_.leave()) if (e.type === "save") this.keep();
    this.scene.stop();
    this.scene.resume("farm");
  }

  /** Esc and the tablet's back button: pause and go on; from a card, leave. */
  private back(): void {
    takeEsc(this);
    if (this.page === "game") this.pause();
    else if (this.page === "paused") this.show("game");
    else this.leave();
  }

  override update(_time: number, delta: number): void {
    if (this.cameras.main.zoom !== this.zoom) this.layout();
    this.readPad();
    this.noise.frame(this.game_, this.page, delta / 1000);
    const game = this.game_;
    const dt = (Math.min(delta, 50) / 1000) * this.clock;
    if (this.page === "game" && game.cart.x < game.stopAt) {
      const down = this.pressed;
      this.pressed = false;
      for (const e of game.tick(dt, this.held.size > 0, down)) this.hear(e);
      this.art.advance(game, dt);
    } else if (this.page === "won") this.art.advance(game, dt);
    // The cost of the picture alone: drawing it and its words.
    const began = performance.now();
    this.letter(this.art.render(game));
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

  /** The picture at a whole number of screen pixels, in its cabinet. */
  private layout(): void {
    centreView(this);
    const { width, height } = this.scale.gameSize;
    let zoom = this.cameras.main.zoom;
    const room = Math.min((width - 16) / PICTURE_W, (height - 16) / PICTURE_H);
    const k = room >= 1 ? Math.floor(room) : room;
    this.k = k;
    const card = this.cardSize;
    const fit = card
      ? Math.min(
          1,
          (PICTURE_W * k - 8) / (card.w * zoom),
          (PICTURE_H * k - 8) / (card.h * zoom),
        )
      : 1;
    zoom *= fit;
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
    if (page === "game") this.game_.go();
    for (const t of this.things) t.destroy();
    this.things = [];
    this.buttons = [];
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
    if (page === "intro") this.introCard();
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
      52,
      "Pause",
      () => this.pause(),
    );
    this.things.push(b);
  }

  /** A plain card with lines of text and buttons under them, its top at `at`. */
  private card(
    title: string,
    lines: string[],
    choices: Choice[],
    at?: number,
  ): void {
    const w = 560;
    // A card placed by hand is kept low: its buttons stand side by side.
    const beside = at !== undefined;
    const rows = beside ? 1 : choices.length;
    const h = 100 + lines.length * 34 + rows * 60;
    const y = at ?? (MENU_H - h) / 2;
    this.cardSize = { w, h };
    this.things.push(panel(this, (MENU_W - w) / 2, y, w, h));
    let row = this.words(title, y + 24, true) + 8;
    for (const line of lines) row = this.words(line, row, false) + 6;
    const below = y + h - rows * 60 - 12;
    const wide = beside ? 250 : 380;
    choices.forEach((choice, i) => {
      const ui = button(
        this,
        beside
          ? MENU_W / 2 + (i - choices.length / 2) * (wide + 16) + 8
          : (MENU_W - wide) / 2,
        beside ? below : below + i * 60,
        wide,
        48,
        choice.label,
        () => {
          this.focus = i;
          this.choose(i);
        },
      );
      this.things.push(ui);
      this.buttons.push({ ui, choice });
    });
    this.drawMarker(!onTouch());
  }

  private words(text: string, y: number, title: boolean): number {
    const t = this.add
      .text(MENU_W / 2, y, text, {
        ...(title ? (onTouch() ? fontPx(4) : TEXT.title) : bodyText()),
        color: INK.ink,
        align: "center",
        wordWrap: { width: 520 },
      })
      .setOrigin(0.5, 0);
    this.things.push(t);
    return y + t.height;
  }

  private readonly leaveChoice: Choice = {
    label: "Leave",
    act: () => this.leave(),
  };

  private introCard(): void {
    const game = this.game_;
    this.card(
      game.rideName,
      [
        `Ride ${game.rideAt + 1} of ${rules.rides}`,
        ...(game.isCellar
          ? ["All four pies! The cart turns off down a secret hatch."]
          : []),
        game.hint,
      ],
      [{ label: "Go", act: () => this.show("game") }, this.leaveChoice],
    );
  }

  private pausedCard(): void {
    this.card(
      "Paused",
      [],
      [
        { label: "Go on", act: () => this.show("game") },
        { label: "Start over", act: () => this.start(this.from) },
        this.leaveChoice,
      ],
    );
  }

  private tallyCard(): void {
    const game = this.game_;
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
        this.leaveChoice,
      ],
    );
  }

  private overCard(): void {
    this.card(
      "No lives left",
      ["The goat is fine. It wants another go."],
      [
        {
          label: "Start over from ride 1",
          act: () => this.start({ easy: this.game_.run.easy }),
        },
        this.leaveChoice,
      ],
    );
  }

  /** At the top, so the goat in the hay stays in view. */
  private wonCard(): void {
    this.card(
      "The goat made it down!",
      [`Pies: ${this.game_.pies} of ${rules.rides * rules.piesForLife}`],
      [
        {
          label: "Play again",
          act: () => this.start({ easy: this.game_.run.easy }),
        },
        this.leaveChoice,
      ],
      8,
    );
  }

  /** Dev builds: what is on the screen, and the short cuts of the playtest. */
  private hooks(): void {
    Object.assign(window, {
      cartState: () => {
        const game = this.game_;
        const { cart, ride } = game;
        return {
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
        if (o.pilot !== undefined) this.game_.pilot = o.pilot;
        if (o.clock !== undefined) this.clock = o.clock;
        this.game_.stopAt = o.stopAt ?? Infinity;
        if (o.cannotLose !== undefined) this.game_.cannotLose = o.cannotLose;
        if (o.go) this.show("game");
        return { ride: this.game_.ride, post: this.game_.post };
      },
    });
  }
}

/** The rides by name, for Debug. */
export const cartRideNames = (): string[] => CART_RIDES.map((r) => r.name);
