import Phaser from "phaser";
import {
  giftLogRows,
  type GiftLogRow,
  birthdayText,
  CHILD_MAX_HEARTS,
  childRows,
  playerRows,
  relationWord,
  socialRows,
  socialTip,
  specialItems,
  type ChildRow,
  type PlayerRow,
  type SocialRow,
} from "../core/menupages";
import { replayList, type ReplayLine } from "../core/heartevents";
import type { Taste } from "../core/friendship";
import type { GameState } from "../core/save";
import { currentSession, HostSession, sendWorldIntent } from "../net/session";
import { buildRuleLabel, buildRuleOf, nextBuildRule } from "../core/buildrule";
import { type Animal, mealOf } from "../core/animals";
import { hasHorse } from "../core/horse";
import { ANIMAL_CARD_SMALL, animalWords, drawAnimalCard } from "./animal-card";
import { escTaken, takeEsc } from "./escape";
import { keyboardLast, onInputMode } from "./input-mode";
import { CellGrid, detailPanel } from "./item-grid";
import { frame } from "./panel";
import { hearts as heartRow, mark, tipOn, type Tip } from "./marks";
import { itemCell } from "./ui-items";
import { addPortrait } from "./portrait";
import { iconKey, otherHat, paintOther } from "./art";
import { goodKey } from "./art-goods";
import { tintForSlot } from "./remoteplayers";
import { STATE_KEY } from "./state";
import { Tooltip } from "./tooltip";
import { button, COLOR, icon, INK, inset, portraitWell, TEXT } from "./ui-kit";

const TITLE = { ...TEXT.title, color: INK.gold };
const BODY = { ...TEXT.body, lineSpacing: 8 };

const TASTE_WORD: Record<Taste, string> = {
  love: "loves it",
  like: "likes it",
  neutral: "finds it all right",
  dislike: "does not like it",
  hate: "hates it",
};

const DIGITS = [
  "ONE",
  "TWO",
  "THREE",
  "FOUR",
  "FIVE",
  "SIX",
  "SEVEN",
  "EIGHT",
  "NINE",
];

// Inside the panel's 40 unit border (x 40 to 920, bottom at 500).
const LIST_TOP = 92;
const LIST_H = 404;
const ROW_H = 64;
const LIST_X = 44;
const LIST_W = 872;
const BAR_X = 910;

/**
 * The Social tab (note 49, 102): everyone in the roster in fixed order, with
 * portrait, relationship line, hearts, two gift boxes and a talk box. Unmet
 * people show as "???". Children follow the roster, hearts only. Scrolls by
 * wheel, drag and arrow keys with a thin bar; tap a met row for the detail page.
 */
export class SocialScene extends Phaser.Scene {
  private top = 0;
  private items: Phaser.GameObjects.GameObject[] = [];
  private detail: { destroy(): void }[] = [];
  /** The open person's gift cells, for left and right. */
  private giftTips: Tip[] = [];
  private giftAt = -1;
  /** The open person's event lines, for the number keys. */
  private detailEvents: ReplayLine[] = [];
  private bar!: Phaser.GameObjects.Rectangle;
  private rows: SocialRow[] = [];
  /** Other players in a session, listed above the roster. */
  private players: PlayerRow[] = [];
  private kids: ChildRow[] = [];
  private dragY = 0;
  private dragTop = 0;
  private moved = false;
  private tooltip!: Tooltip;
  private tipShown = false;
  private pressTimer: Phaser.Time.TimerEvent | undefined;
  /** True when the current press began on the list (not on the detail page). */
  private pressed = false;

  constructor() {
    super("social");
  }

  init(): void {
    this.top = 0;
    this.items = [];
    this.detail = [];
    this.detailEvents = [];
    this.tipShown = false;
    this.pressTimer = undefined;
    this.pressed = false;
  }

  /** The menu asks before Esc or a tab switch: an open detail page owns Esc. */
  menuBusy(): boolean {
    return this.detail.length > 0;
  }

  private get total(): number {
    return (
      (this.players.length + this.rows.length) * ROW_H +
      (this.kids.length > 0 ? 40 + this.kids.length * 36 : 0)
    );
  }

  private get maxTop(): number {
    return Math.max(0, this.total - LIST_H);
  }

  create(): void {
    const g = this.registry.get(STATE_KEY) as GameState;
    frame(this, "Social", () => undefined);
    this.add.text(48, 56, "Social", TITLE);
    this.rows = socialRows(g);
    const net = currentSession();
    this.players = net
      ? playerRows(net.remotes(), net.localId, {
          book: g.playerMarriage,
        })
      : [];
    this.kids = childRows(g);
    // The host's setting for guests moving and taking down buildings (note 108 rule 9), on the players list.
    if (net instanceof HostSession) {
      const rule = button(
        this,
        908 - 400,
        56,
        400,
        32,
        buildRuleLabel(buildRuleOf(g)),
        () => {
          const next = nextBuildRule(buildRuleOf(g));
          if (
            sendWorldIntent(net, { kind: "build-rule", rule: next }) ===
            undefined
          )
            rule.setLabel(buildRuleLabel(next));
        },
      );
    }
    this.bar = this.add
      .rectangle(BAR_X, LIST_TOP, 6, 40, COLOR.gold, 0.8)
      .setOrigin(0);
    const zone = this.add
      .zone(LIST_X, LIST_TOP, LIST_W, LIST_H)
      .setOrigin(0)
      .setInteractive();
    this.tooltip = new Tooltip(this);
    zone.on("pointerdown", (p: Phaser.Input.Pointer) => {
      this.pressed = this.detail.length === 0;
      this.dragY = p.y;
      this.dragTop = this.top;
      this.moved = false;
      this.tipShown = false;
      if (p.wasTouch) {
        this.pressTimer?.remove();
        this.pressTimer = this.time.delayedCall(450, () => {
          if (this.moved) return;
          this.tipShown = this.showTip(g, p);
        });
      }
    });
    zone.on("pointerout", () => this.hideTip());
    zone.on("pointermove", (p: Phaser.Input.Pointer) => {
      if (this.detail.length > 0) return;
      if (!p.isDown) {
        if (!p.wasTouch) this.showTip(g, p);
        return;
      }
      const dy = (this.dragY - p.y) / (this.cameras.main.zoom || 1);
      if (Math.abs(dy) > 6) {
        this.moved = true;
        this.hideTip();
      }
      if (this.moved) this.scrollTo(this.dragTop + dy);
    });
    zone.on("pointerup", (p: Phaser.Input.Pointer) => {
      const held = this.tipShown;
      this.hideTip();
      const pressed = this.pressed;
      this.pressed = false;
      if (!pressed || this.moved || held || this.detail.length > 0) return;
      const row = this.rowAt(p);
      if (row && row.met) this.openDetail(g, row);
    });
    this.input.on("wheel", (_p: unknown, _o: unknown, _x: number, dy: number) =>
      this.scrollTo(this.top + (dy > 0 ? ROW_H : -ROW_H)),
    );
    const kb = this.input.keyboard;
    const gift = (by: number) => () => {
      const n = this.giftTips.length;
      if (this.detail.length === 0 || n === 0) return;
      this.giftTips[this.giftAt]?.focus(false);
      this.giftAt = (this.giftAt + by + n) % n;
      this.giftTips[this.giftAt]?.focus(true);
    };
    kb?.on("keydown-LEFT", gift(-1));
    kb?.on("keydown-RIGHT", gift(1));
    kb?.on("keydown-UP", () => this.scrollTo(this.top - ROW_H));
    kb?.on("keydown-DOWN", () => this.scrollTo(this.top + ROW_H));
    kb?.on("keydown-ESC", () => {
      if (this.detail.length === 0 || escTaken(this)) return;
      takeEsc(this);
      this.closeDetail();
    });
    // Number keys replay the numbered seen events of the open person (the Replay buttons' keys).
    for (let n = 1; n <= 9; n++)
      kb?.on(`keydown-${DIGITS[n - 1]}`, () => {
        const line = this.detailEvents[n - 1];
        if (this.detail.length > 0 && line?.seen) this.replay(line.id);
      });
    this.draw();
  }

  /**
   * Replay a seen event in the sandbox (note 62, decision 8). The farm stays paused beneath, so the
   * player, map, facing and clock are untouched; this tab pauses (the menu reads that as busy, so
   * Esc, E and the tab keys wait) and resumes when the scene ends, still on the person's page.
   */
  private replay(id: string): void {
    this.hideTip();
    this.scene.launch("heart-event", { id, replay: true, returnTo: "social" });
    // The menu puts its tab above every scene.
    this.scene.bringToTop("heart-event");
    this.scene.pause();
  }

  /** Show the hover or long-press tip for the person under the pointer; true if one showed. */
  private showTip(g: GameState, p: Phaser.Input.Pointer): boolean {
    const row = this.rowAt(p);
    const i = row ? this.rows.indexOf(row) + this.players.length : -1;
    if (!row || i < 0) {
      this.tooltip.hide();
      return false;
    }
    const y = LIST_TOP + i * ROW_H - this.top;
    this.tooltip.show(
      socialTip(g, row),
      { x: LIST_X, y, w: LIST_W - 10, h: ROW_H - 6 },
      { w: 960, h: 540 },
    );
    return true;
  }

  private hideTip(): void {
    this.pressTimer?.remove();
    this.pressTimer = undefined;
    this.tooltip.hide();
  }

  private rowAt(p: Phaser.Input.Pointer): SocialRow | undefined {
    const local = this.cameras.main.getWorldPoint(p.x, p.y);
    const i = Math.floor((local.y - LIST_TOP + this.top) / ROW_H);
    return this.rows[i - this.players.length];
  }

  private scrollTo(v: number): void {
    const next = Math.max(0, Math.min(this.maxTop, Math.round(v)));
    if (next === this.top) return;
    this.top = next;
    this.hideTip();
    this.draw();
  }

  private draw(): void {
    for (const o of this.items) o.destroy();
    this.items = [];
    const add = <T extends Phaser.GameObjects.GameObject>(o: T): T => {
      this.items.push(o);
      return o;
    };
    // Only rows that fit entirely inside the list window are made, so a row
    // that starts inside but is taller than the room left never spills over
    // the frame. At the end of the scroll the last row fits (see maxTop).
    const np = this.players.length;
    const first = Math.floor(this.top / ROW_H);
    for (let i = first; i < np + this.rows.length; i++) {
      const y = LIST_TOP + i * ROW_H - this.top;
      if (y + (ROW_H - 6) > LIST_TOP + LIST_H) break;
      if (y < LIST_TOP) continue;
      if (i < np) this.drawPlayerRow(this.players[i]!, y, add);
      else this.drawRow(this.rows[i - np]!, y, add);
    }
    let y = LIST_TOP + (np + this.rows.length) * ROW_H - this.top;
    if (this.kids.length > 0) {
      if (y >= LIST_TOP && y + 20 <= LIST_TOP + LIST_H)
        add(
          this.add.text(LIST_X, y + 8, "Children", {
            ...TEXT.body,
            color: INK.gold,
          }),
        );
      y += 40;
      for (const k of this.kids) {
        if (y >= LIST_TOP && y + 30 <= LIST_TOP + LIST_H) {
          add(this.add.text(LIST_X + 8, y + 4, k.name, TEXT.body));
          this.drawHearts(k.hearts, CHILD_MAX_HEARTS, 280, y + 4, add);
        }
        y += 36;
      }
    }
    const frac = this.total <= LIST_H ? 1 : LIST_H / this.total;
    const h = Math.max(24, LIST_H * frac);
    this.bar.setVisible(this.maxTop > 0);
    this.bar.setSize(6, h);
    this.bar.y =
      LIST_TOP +
      (this.maxTop > 0 ? (this.top / this.maxTop) * (LIST_H - h) : 0);
  }

  /** Ten hearts from the kit: full, empty up to the cap, grey beyond. `unit` is 3 in rows, 4 on the detail page. */
  private drawHearts(
    n: number,
    cap: number,
    x: number,
    y: number,
    add: <T extends Phaser.GameObjects.GameObject>(o: T) => T,
    unit = 3,
    part = 0,
  ): void {
    for (const o of heartRow(this, x, y, n, cap, { unit, part, slots: 10 })
      .objects)
      add(o);
  }

  private box(
    x: number,
    y: number,
    filled: boolean,
    add: <T extends Phaser.GameObjects.GameObject>(o: T) => T,
  ): void {
    add(icon(this, x, y, filled ? "ui-box-ticked" : "ui-box-open", 3));
  }

  private drawPlayerRow(
    r: PlayerRow,
    y: number,
    add: <T extends Phaser.GameObjects.GameObject>(o: T) => T,
  ): void {
    add(inset(this, LIST_X, y + 2, LIST_W - 10, ROW_H - 6));
    const g = this.registry.get(STATE_KEY) as GameState;
    const figure = (key: string, frame: string) => {
      const fig = this.add
        .image(LIST_X + 28, y + ROW_H - 8, key, frame)
        .setOrigin(0.5, 1);
      add(fig.setScale(Math.min(1, 44 / fig.height)));
      return fig;
    };
    figure(paintOther(this, g, r.id), "down-0");
    const hat = otherHat(this, g, r.id);
    if (hat) figure(hat.key, "__BASE").setTint(hat.tint);
    add(
      this.add
        .text(LIST_X + 72, y + 8, r.name, TEXT.body)
        .setTint(tintForSlot(r.slot)),
    );
    add(
      this.add.text(LIST_X + 72, y + 31, r.tag ?? "Player", {
        ...TEXT.body,
        color: INK.gold,
      }),
    );
  }

  private drawRow(
    r: SocialRow,
    y: number,
    add: <T extends Phaser.GameObjects.GameObject>(o: T) => T,
  ): void {
    const well = add(inset(this, LIST_X, y + 2, LIST_W - 10, ROW_H - 6));
    if (!r.met) well.setAlpha(0.6);
    for (const o of addPortrait(this, r.id, LIST_X + 4, y + 3, 56, r.met))
      add(o);
    add(
      this.add.text(LIST_X + 72, y + 8, r.name, r.met ? TEXT.body : TEXT.small),
    );
    if (!r.met) return;
    add(
      this.add.text(
        LIST_X + 72,
        y + 31,
        relationWord(r.relationship, r.hearts),
        {
          ...TEXT.body,
          color: INK.gold,
        },
      ),
    );
    this.drawHearts(r.hearts, r.maxHearts, 270, y + 16, add, 3, r.part);
    // Two gift boxes (none for a spouse) and one talk box.
    if (!r.spouse)
      for (let n = 0; n < r.weekGiftLimit; n++)
        this.box(560 + n * 28, y + 11, n < r.weekGifts, add);
    add(this.add.text(560, y + 32, r.spouse ? "" : "gifts", TEXT.small));
    this.box(700, y + 11, r.talkedToday, add);
    add(this.add.text(700, y + 32, "talk", TEXT.small));
  }

  private openDetail(g: GameState, r: SocialRow): void {
    const add = <T extends Phaser.GameObjects.GameObject>(o: T): T => {
      this.detail.push(o);
      return o;
    };
    this.hideTip();
    this.setListVisible(false);
    add(inset(this, LIST_X, LIST_TOP, LIST_W, LIST_H).setInteractive());
    for (const o of addPortrait(
      this,
      r.id,
      LIST_X + 16,
      LIST_TOP + 40,
      120,
      true,
    ))
      add(o);
    add(this.add.text(LIST_X + 160, LIST_TOP + 36, r.name, TITLE));
    const word = add(
      this.add.text(
        LIST_X + 160,
        LIST_TOP + 76,
        relationWord(r.relationship, r.hearts),
        BODY,
      ),
    );
    this.drawBirthday(r.id, word.x + word.width + 28, LIST_TOP + 72, add);
    this.drawHearts(
      r.hearts,
      r.maxHearts,
      LIST_X + 160,
      LIST_TOP + 116,
      add,
      4,
      r.part,
    );
    const next = g.friendship.nextHeart(r.id);
    if (next !== undefined)
      add(
        this.add.text(
          LIST_X + 160,
          LIST_TOP + 162,
          `Next heart: ${next}% full`,
          TEXT.small,
        ),
      );
    if (r.maxHearts < 10)
      add(
        this.add.text(
          LIST_X + 160,
          LIST_TOP + 146,
          "The gray hearts open when you court.",
          TEXT.small,
        ),
      );
    this.giftTips = [];
    this.giftAt = -1;
    this.drawGiftLog(giftLogRows(g, r.id), add);
    this.drawEvents(r, add);
    this.detail.push(
      button(this, LIST_X + LIST_W - 136, LIST_TOP + 8, 120, 40, "< Back", () =>
        this.closeDetail(),
      ),
    );
  }

  /** The birthday as its season's picture and the day. */
  private drawBirthday(
    id: string,
    x: number,
    y: number,
    add: <T extends Phaser.GameObjects.GameObject>(o: T) => T,
  ): void {
    const date = birthdayText(id);
    const [season = "", day = ""] = date.split(" ");
    const pic = add(
      this.add
        .image(x, y + 13, `ui-season-${season.toLowerCase()}`)
        .setOrigin(0, 0.5)
        .setScale(3),
    );
    add(this.add.text(x + pic.displayWidth + 8, y + 4, day, BODY));
    const over = add(
      this.add.rectangle(x, y, pic.displayWidth + 36, 28, 0, 0).setOrigin(0),
    );
    tipOn(over, `Birthday: ${date}`);
  }

  /** The gifts whose taste is known, as cells with a face; the words on hover. */
  private drawGiftLog(
    entries: GiftLogRow[],
    add: <T extends Phaser.GameObjects.GameObject>(o: T) => T,
  ): void {
    const top = LIST_TOP + 184;
    add(
      this.add.text(
        LIST_X + 16,
        top,
        entries.length === 0 ? "No gift tastes learned yet." : "Gift log",
        BODY,
      ),
    );
    // Smaller cells once the big ones no longer fit beside the events.
    const unit = entries.length > 24 ? 2 : 3;
    const pitch = 16 * unit + 8;
    const cols = Math.floor(464 / pitch);
    const room = cols * Math.floor((LIST_TOP + LIST_H - top - 32) / pitch);
    entries.slice(0, room).forEach((e, i) => {
      const x = LIST_X + 16 + (i % cols) * pitch;
      const y = top + 28 + Math.floor(i / cols) * pitch;
      const short = iconKey(e.id) ? {} : { short: e.item.slice(0, 4) };
      const cell = itemCell(this, x, y, { item: e.id, ...short }, unit);
      this.detail.push(cell);
      const face = x + 16 * unit - 6;
      const low = e.taste === "dislike" || e.taste === "hate";
      const drawn =
        e.taste === "love"
          ? heartRow(this, face - 10, y + 16 * unit - 16, 1, 1, { unit: 2 })
          : mark(
              this,
              face - 10,
              y + 16 * unit - 18,
              low ? "mood-low" : e.taste === "like" ? "mood-good" : "mood-fine",
              "",
              24,
            );
      for (const o of drawn.objects) add(o);
      this.giftTips.push(tipOn(cell.hit, `${e.item}: ${TASTE_WORD[e.taste]}`));
    });
  }

  /**
   * The person's events by heart level (note 62, decision 9). A seen one has a Replay button (tap,
   * or its number key); an unseen one is a dim line with its heart level only.
   */
  private drawEvents(
    r: SocialRow,
    add: <T extends Phaser.GameObjects.GameObject>(o: T) => T,
  ): void {
    const lines = replayList(this.registry.get(STATE_KEY) as GameState, r.id);
    this.detailEvents = lines;
    if (lines.length === 0) return;
    const x = LIST_X + 500;
    add(
      this.add.text(x, LIST_TOP + 150, "Events", {
        ...TEXT.body,
        color: INK.gold,
      }),
    );
    lines.slice(0, 9).forEach((l, i) => {
      const y = LIST_TOP + 184 + i * 34;
      const heartsText = `${l.hearts} ${l.hearts === 1 ? "heart" : "hearts"}`;
      if (!l.seen) {
        add(this.add.text(x, y + 4, `${heartsText}: not seen yet`, TEXT.small));
        return;
      }
      add(this.add.text(x, y + 4, `${heartsText}: ${l.place}`, TEXT.body));
      this.detail.push(
        button(
          this,
          LIST_X + LIST_W - 124,
          y,
          108,
          32,
          `Replay (${i + 1})`,
          () => this.replay(l.id),
        ),
      );
    });
  }

  /** The roster rows and bar stay out of sight while a detail page is open. */
  private setListVisible(on: boolean): void {
    for (const o of this.items)
      (
        o as Phaser.GameObjects.Components.Visible &
          Phaser.GameObjects.GameObject
      ).setVisible(on);
    this.bar.setVisible(on && this.maxTop > 0);
  }

  private closeDetail(): void {
    for (const o of this.detail) o.destroy();
    this.detail = [];
    this.detailEvents = [];
    this.setListVisible(true);
  }
}

const PER_PAGE = 6;
const CARD_X = [60, 500];
const CARD_Y = 104;
const CARD_STEP = 130;

/**
 * The Animals tab (note 49, 167): a card for the horse and every farm animal, six a page. Arrows
 * move a cursor that shows the card's words, and turn the page past its end.
 */
export class AnimalsScene extends Phaser.Scene {
  private cursor = 0;
  private drawn: { destroy(): void }[] = [];
  private tip!: Tooltip;

  constructor() {
    super("animals");
  }

  init(): void {
    this.cursor = 0;
    this.drawn = [];
  }

  create(): void {
    const g = this.registry.get(STATE_KEY) as GameState;
    frame(this, "Animals", () => undefined);
    this.add.text(48, 62, "Animals", TITLE);
    this.tip = new Tooltip(this);
    const horse = hasHorse(g)
      ? { name: g.animals.horse.name || "Not named yet" }
      : undefined;
    const cards: (Animal | { name: string })[] = [
      ...(horse ? [horse] : []),
      ...g.animals.animals,
    ];
    const kb = this.input.keyboard;
    const move = (step: number) => {
      const shown = this.drawn.length > 0 && keyboardLast();
      // The first press only shows where the cursor stands.
      const next = shown ? this.cursor + step : this.cursor;
      if (next < 0 || next >= cards.length) return;
      this.cursor = next;
      this.draw(cards, true);
    };
    kb?.on("keydown-LEFT", () => move(-1));
    kb?.on("keydown-RIGHT", () => move(1));
    kb?.on("keydown-UP", () => move(-2));
    kb?.on("keydown-DOWN", () => move(2));
    const unhook = onInputMode(() => {
      if (!keyboardLast()) this.draw(cards, false);
    });
    this.events.once("shutdown", unhook);
    this.draw(cards, false);
  }

  private draw(
    cards: (Animal | { name: string })[],
    withCursor: boolean,
  ): void {
    for (const o of this.drawn.splice(0)) o.destroy();
    this.tip.hide();
    const page = Math.floor(this.cursor / PER_PAGE);
    const pages = Math.ceil(cards.length / PER_PAGE);
    const turn = (step: number) => {
      this.cursor = (page + step) * PER_PAGE;
      // The button that sent this is destroyed by the redraw.
      this.time.delayedCall(0, () => this.draw(cards, false));
    };
    if (pages > 1)
      this.drawn.push(
        button(this, 640, 56, 96, 36, "Back", () => turn(-1), {
          disabled: page === 0,
        }),
        this.add
          .text(780, 74, `${page + 1} of ${pages}`, TEXT.body)
          .setOrigin(0.5),
        button(this, 820, 56, 96, 36, "More", () => turn(1), {
          disabled: page === pages - 1,
        }),
      );
    cards.slice(page * PER_PAGE, (page + 1) * PER_PAGE).forEach((card, i) => {
      const x = CARD_X[i % 2]!;
      const y = CARD_Y + Math.floor(i / 2) * CARD_STEP;
      const animal = "species" in card ? card : undefined;
      if (animal)
        this.drawn.push(
          ...drawAnimalCard(
            this,
            x,
            y,
            animal,
            mealOf(this.registry.get(STATE_KEY) as GameState, animal),
            undefined,
            ANIMAL_CARD_SMALL,
          ),
        );
      else this.drawHorse(x, y, card.name);
      if (!withCursor || page * PER_PAGE + i !== this.cursor) return;
      this.drawn.push(
        this.add
          .rectangle(x - 8, y - 8, 412, ANIMAL_CARD_SMALL + 16)
          .setOrigin(0)
          .setStrokeStyle(4, COLOR.gold),
      );
      this.tip.words(
        animal
          ? animalWords(
              animal,
              mealOf(this.registry.get(STATE_KEY) as GameState, animal),
            )
          : `${card.name}, your horse`,
        { x, y, w: 400, h: ANIMAL_CARD_SMALL },
        { w: 960, h: 540 },
      );
    });
    // The box of words stands over the cards just made.
    for (const o of this.tip.objects) this.children.bringToTop(o);
  }

  private drawHorse(x: number, y: number, name: string): void {
    const size = ANIMAL_CARD_SMALL;
    const { well, inner } = portraitWell(this, x, y, size);
    const picture = this.add.image(x + size / 2, y + size / 2, "steed");
    // Whole multiples only, so the pixels stay square.
    picture.setScale(
      Math.max(1, Math.floor(inner / Math.max(picture.width, picture.height))),
    );
    tipOn(picture, "Your horse");
    this.drawn.push(
      well,
      picture,
      this.add.text(x + size + 20, y - 6, name, TEXT.title),
    );
  }
}

/** The Special Items tab (note 49, 167): keepsakes and keys held, as a grid with a panel. */
export class SpecialScene extends Phaser.Scene {
  constructor() {
    super("special");
  }

  create(): void {
    const g = this.registry.get(STATE_KEY) as GameState;
    frame(this, "Special Items", () => undefined);
    this.add.text(48, 62, "Special Items", TITLE);
    const items = specialItems(g);
    let parts: { destroy(): void }[] = [];
    // The catalogue is no item, so it has no item icon: its picture is named here.
    const own = (id: string, x: number, y: number, scale: number) =>
      this.add.image(x, y, goodKey(id)).setScale(scale);
    const grid = new CellGrid(this, {
      y: 106,
      cols: 8,
      bottom: 496,
      cells: () =>
        items.map((s) =>
          iconKey(s.id)
            ? { item: s.id }
            : { art: (x: number, y: number) => own(s.id, x, y, 3) },
        ),
      onShow: () => {
        for (const o of parts) o.destroy();
        const s = items[grid.shown];
        parts = s
          ? detailPanel(this, 106, 496, {
              ...(iconKey(s.id)
                ? { item: s.id }
                : {
                    art: (x: number, y: number) => [
                      own(s.id, x + 32, y + 32, 4),
                    ],
                  }),
              title: s.name,
              about: s.text,
            })
          : [];
      },
    });
    const kb = this.input.keyboard;
    kb?.on("keydown-LEFT", () => grid.move(-1, 0));
    kb?.on("keydown-RIGHT", () => grid.move(1, 0));
    kb?.on("keydown-UP", () => grid.move(0, -1));
    kb?.on("keydown-DOWN", () => grid.move(0, 1));
    grid.draw();
  }
}
