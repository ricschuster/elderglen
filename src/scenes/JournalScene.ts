import Phaser from "phaser";
import { audio } from "../audio/engine";
import { currentGoal, openGoals, pinGoal } from "../core/goals";
import {
  cancelQuest,
  EMPTY,
  firstCard,
  goalCards,
  JOURNAL_SECTIONS,
  mailCards,
  MORE_ROW,
  projectCards,
  questCards,
  type CardNeed,
  type JournalCard,
  type JournalSection,
} from "../core/journal";
import type { MarkName } from "../core/marks";
import { QUALITY_TINT } from "../core/quality";
import type { GameState } from "../core/save";
import { MAP_SIZE, VALLEY_AREAS } from "../core/valleymap";
import { cardPicture } from "./card-picture";
import type { KeyHelp } from "./keyhelp";
import { markImage } from "./keyhelp";
import { dayPips, itemNeed, mark, progressBar, tipOn, type Tip } from "./marks";
import { closeWindow, frame, hintLine, Menu, type Row } from "./panel";
import { picture } from "./pixel-marks";
import { coinNumber } from "./row-bits";
import { STATE_KEY } from "./state";
import { loadDeviceSettings } from "./storage";
import { button, COLOR, INK, inset, slot, TEXT } from "./ui-kit";
import { paintValleyMap, valleySights } from "./valley-map-draw";

const LIST_X = 44;
const LIST_W = 296;
const ROW_H = 46;
/** The card at the right, and the edges of what stands in it. */
const CARD = { x: 352, y: 88, w: 564, h: 352 };
const LEFT = CARD.x + 16;
const RIGHT = CARD.x + CARD.w - 16;
const PIC = 64;
/** The card's lower half: the things it takes at the left, the map at the right. */
const LOWER = 222;
const FOOT = CARD.y + CARD.h - 12;
const CELL = 48;
const NEED_X = 60;
const NEED_Y = 70;
const MAP_W = 284;
/** The map beside a long list of goods. */
const MAP_SMALL = 164;
/** More goods than this take the wide side: six to a row, not four. */
const MANY = 8;

const LIST_TITLE: Record<JournalSection, string> = {
  goals: "What to do",
  quests: "Requests",
  projects: "The village hall",
  mail: "Letters",
};

type Obj = { destroy(): void };

/**
 * The journal (notes 49 and 167): its own window, on J or the HUD button. Four sections,
 * switched with Left and Right or a tap: Goals (note 148), Quests, Projects and Mail. At the left
 * a list with a picture each, at the right the card of the picked one: what it takes, what it pays,
 * the place on the valley map and a line of words. Enter or K keeps a goal on the goal line, X gives
 * a request up, and Tab goes round the card's pictures for their words. The farm and the clock
 * stay paused.
 */
export class JournalScene extends Phaser.Scene {
  private section: JournalSection = "goals";
  private cards: JournalCard[] = [];
  private list!: Menu;
  private selected: string | undefined;
  private tabs: {
    ring: Phaser.GameObjects.Rectangle;
    key: JournalSection;
  }[] = [];
  /** The card's pieces, made again for each pick. */
  private drawn: Obj[] = [];
  /** The card's things with words, for Tab, and which one it is on. */
  private tips: Tip[] = [];
  private tipAt = -1;
  /** A request waiting on the yes or no after Cancel. */
  private confirming: string | undefined;
  private help!: KeyHelp;
  private map = "";

  constructor() {
    super("journal");
  }

  init(data?: { section?: JournalSection }): void {
    this.section = JOURNAL_SECTIONS.some((s) => s.key === data?.section)
      ? data!.section!
      : "goals";
    this.cards = [];
    this.tabs = [];
    this.selected = undefined;
    this.drawn = [];
    this.tips = [];
    this.tipAt = -1;
    this.confirming = undefined;
  }

  create(): void {
    frame(this, "Journal", () => this.close());
    JOURNAL_SECTIONS.forEach((s, i) => {
      const x = 236 + i * 132;
      button(this, x, 44, 120, 36, s.label, () => this.show(s.key));
      // The open section wears a gold ring.
      const ring = this.add
        .rectangle(x, 44, 120, 36, 0, 0)
        .setOrigin(0)
        .setStrokeStyle(4, COLOR.gold);
      this.tabs.push({ ring, key: s.key });
    });
    inset(this, CARD.x, CARD.y, CARD.w, CARD.h);
    this.map = paintValleyMap(this, valleySights(this.state));
    this.help = hintLine(this, "", { y: 456, maxWidth: 750 });
    this.list = new Menu(this, {
      x: LIST_X,
      y: 94,
      w: LIST_W,
      title: "",
      rowH: ROW_H,
      onCursor: (i) => this.pick(this.cards[i]?.id),
      // A press on a row picks it; the card's own button acts.
      onRowClick: () => {},
    });
    this.list.setFocus(true);
    const kb = this.input.keyboard;
    kb?.addCapture("TAB");
    kb?.on("keydown-J", () => this.close());
    kb?.on("keydown-LEFT", () => this.step(-1));
    kb?.on("keydown-RIGHT", () => this.step(1));
    kb?.on("keydown-UP", () => this.list.move(-1));
    kb?.on("keydown-DOWN", () => this.list.move(1));
    kb?.on("keydown-TAB", (e: KeyboardEvent) => this.look(e.shiftKey ? -1 : 1));
    kb?.on("keydown-ENTER", () => this.enter());
    kb?.on("keydown-K", () => this.keep());
    kb?.on("keydown-X", () => this.askCancel());
    kb?.on("keydown-Y", () => this.answer(true));
    kb?.on("keydown-N", () => this.answer(false));
    this.show(this.section);
  }

  private get state(): GameState {
    return this.registry.get(STATE_KEY) as GameState;
  }

  private get card(): JournalCard | undefined {
    return this.cards.find((c) => c.id === this.selected);
  }

  private show(section: JournalSection): void {
    this.section = section;
    this.confirming = undefined;
    this.build();
    this.selected =
      section === "goals"
        ? (currentGoal(this.state)?.id ?? this.cards[0]?.id)
        : firstCard(section, this.cards);
    this.tabs.forEach((t) => t.ring.setVisible(t.key === section));
    this.list.setTitle(LIST_TITLE[section]);
    this.refresh();
  }

  private step(by: number): void {
    const i = JOURNAL_SECTIONS.findIndex((s) => s.key === this.section);
    const n = JOURNAL_SECTIONS.length;
    audio.sfx("ui.move");
    this.show(JOURNAL_SECTIONS[(i + by + n) % n]!.key);
  }

  /** The section's cards from the state. */
  private build(): void {
    const g = this.state;
    if (this.section === "goals") {
      const settings = loadDeviceSettings();
      const shown = currentGoal(g)?.id;
      const lead = (id: string): number =>
        id === shown ? 2 : id === `hall:${g.goals.gave}` ? 1 : 0;
      // The one on screen leads, also when it was kept from further down. Next the bundle just given to: it fell
      // far down the list, as if it was gone (note 148, player m5).
      const goals = openGoals(g, settings).sort(
        (a, b) => lead(b.id) - lead(a.id),
      );
      this.cards = goalCards(g, goals, settings);
    } else if (this.section === "quests") this.cards = questCards(g);
    else if (this.section === "projects") this.cards = projectCards(g);
    else this.cards = mailCards(g);
  }

  /** Build again and draw, with the picked card in sight. */
  private refresh(): void {
    this.build();
    if (!this.card) this.selected = firstCard(this.section, this.cards);
    this.list.cursor = Math.max(
      0,
      this.cards.findIndex((c) => c.id === this.selected),
    );
    this.list.setRows(this.cards.map((c) => this.row(c)));
    // Bring the picked row into sight; the move of nothing draws and scrolls.
    this.list.move(0);
    if (this.cards.length === 0) this.drawCard();
  }

  private pick(id: string | undefined): void {
    if (id !== this.selected) this.confirming = undefined;
    this.selected = id;
    this.drawCard();
  }

  // ---- the list ----------------------------------------------------------------

  private row(c: JournalCard): Row {
    return {
      label: "",
      draw: (x, y, w, h) => this.drawRow(c, x, y, w, h),
      buttons: [],
    };
  }

  private drawRow(
    c: JournalCard,
    x: number,
    y: number,
    w: number,
    h: number,
  ): Obj[] {
    const mid = y + h / 2;
    const pic = cardPicture(this, this.state, c.picture, x + 8, mid - 16, 32);
    const out: Phaser.GameObjects.GameObject[] = [...pic];
    const badge: MarkName | undefined = c.done
      ? "tick"
      : c.kept
        ? "pin"
        : c.letter?.unread
          ? "letter"
          : undefined;
    if (badge)
      out.push(
        markImage(this, x + w - 24, mid, badge, badge === "tick" ? 16 : 32),
      );
    const room = w - 48 - (badge ? 44 : 12);
    const text = this.add
      .text(x + 48, mid - 1, c.title, {
        ...TEXT.body,
        wordWrap: { width: room },
        lineSpacing: -5,
        maxLines: 2,
      })
      .setOrigin(0, 0.5);
    out.push(text);
    const p = c.progress;
    if (p && !c.done && text.height < 30) {
      text.setY(y + 13);
      out.push(
        ...(progressBar(this, x + 48, y + 24, 132, p.have, p.need, {
          h: 12,
        }).objects as Phaser.GameObjects.GameObject[]),
      );
    }
    if (c.done)
      for (const o of out.slice(0, pic.length).concat(text))
        (o as Phaser.GameObjects.Image).setAlpha(0.5);
    return out;
  }

  // ---- the card ----------------------------------------------------------------

  private drawCard(): void {
    for (const o of this.drawn.splice(0)) o.destroy();
    this.tips = [];
    this.tipAt = -1;
    const c = this.card;
    if (c) this.drawPicked(c);
    else
      this.drawn.push(
        this.add.text(LEFT, 108, EMPTY[this.section], {
          ...TEXT.body,
          wordWrap: { width: RIGHT - LEFT },
        }),
      );
    this.help.setText(this.keys(c));
  }

  private drawPicked(c: JournalCard): void {
    this.drawHead(c);
    if (c.letter?.body) return;
    const small = c.needs.length > MANY;
    const mapW = small ? MAP_SMALL : MAP_W;
    if (c.place) this.drawMap(c.place, RIGHT - mapW, mapW);
    const w = RIGHT - LEFT - (c.place ? mapW + 16 : 0);
    let y = LOWER;
    // A request's one slot says it already.
    if (c.progress && !c.done && c.act !== "cancel")
      y = this.drawProgress(c.progress, w, y);
    else if (c.done && c.needs.length === 0)
      this.drawn.push(...mark(this, LEFT, y, "tick", "Done", 48).objects);
    this.drawNeeds(c.needs, w, y);
    this.drawActs(c);
  }

  private drawHead(c: JournalCard): void {
    const top = CARD.y + 16;
    const well = slot(this, LEFT, top, "empty");
    well.hit.removeInteractive();
    const face = c.picture.startsWith("face:");
    const inside = face ? PIC : PIC - 16;
    this.drawn.push(
      well,
      ...cardPicture(
        this,
        this.state,
        c.picture,
        LEFT + (PIC - inside) / 2,
        top + (PIC - inside) / 2,
        inside,
      ),
    );
    const left = this.drawRewards(c, top);
    const x = LEFT + PIC + 16;
    const title = this.add.text(x, top - 2, c.title, {
      ...TEXT.title,
      wordWrap: { width: left - x - 12 },
      lineSpacing: -4,
      maxLines: 2,
    });
    this.drawn.push(title);
    let under = top + title.height;
    if (c.warning && title.height < 40) {
      this.drawn.push(
        this.add.text(x, under, c.warning, {
          ...TEXT.body,
          color: INK.danger,
          wordWrap: { width: left - x - 12 },
          lineSpacing: -4,
        }),
      );
      under += 24;
    }
    if (c.days) {
      const pips = dayPips(this, x, top + 32, c.days.left, c.days.total);
      this.drawn.push(...pips.objects);
      this.tips.push(pips.tip);
    }
    const read = c.letter?.body;
    const words = this.add.text(LEFT, top + PIC + (read ? 20 : 8), c.words, {
      ...TEXT.body,
      wordWrap: { width: RIGHT - LEFT },
      lineSpacing: read ? 4 : -2,
      ...(read ? {} : { maxLines: 2 }),
    });
    this.drawn.push(words);
    if (!c.more) return;
    if (read) {
      // Who it is from stands under the title.
      this.drawn.push(this.add.text(x, under, c.more, TEXT.small));
      return;
    }
    // The rest of the words stand behind one word, at the end of the title's side.
    const more = this.add
      .text(x, top + PIC - 20, "More", { ...TEXT.body, color: INK.gold })
      .setVisible(!c.days && under < top + PIC - 18);
    this.drawn.push(more);
    const tip = tipOn(more.visible ? more : words, c.more);
    this.tips.push(tip);
  }

  /** What it pays, at the right top. Returns the left edge of it. */
  private drawRewards(c: JournalCard, top: number): number {
    let x = RIGHT;
    for (const r of [...c.rewards].reverse()) {
      if (r.picture === "coin:") {
        const number = String(r.count ?? 0);
        x -= 32 + number.length * 11;
        this.drawn.push(...coinNumber(this, x, top + 24, r.count ?? 0));
        x -= 12;
        continue;
      }
      x -= CELL;
      const cell = slot(this, x, top, "empty", 3);
      cell.hit.removeInteractive();
      this.drawn.push(
        cell,
        ...cardPicture(this, this.state, r.picture, x + 8, top + 8, 32),
      );
      if (r.count)
        this.drawn.push(
          this.add
            .text(x + CELL - 3, top + CELL, String(r.count), {
              ...TEXT.number,
              stroke: INK.light,
              strokeThickness: 4,
            })
            .setOrigin(1, 1),
        );
      this.tips.push(tipOn(cell.hit, `Reward: ${r.words}`));
      x -= 8;
    }
    return x;
  }

  private drawProgress(
    p: NonNullable<JournalCard["progress"]>,
    w: number,
    y: number,
  ): number {
    const bar = progressBar(this, LEFT, y, w - 64, p.have, p.need, {
      label: true,
    });
    this.drawn.push(...bar.objects);
    this.tips.push(tipOn(bar.objects[0]!, p.words));
    return y + 26;
  }

  private drawNeeds(needs: readonly CardNeed[], w: number, y: number): void {
    const columns = Math.max(1, Math.floor((w + NEED_X - CELL) / NEED_X));
    needs.forEach((n, i) => {
      const at = LEFT + (i % columns) * NEED_X;
      const top = y + Math.floor(i / columns) * NEED_Y;
      const tip =
        n.item === "coin"
          ? this.coinNeed(n, at, top)
          : this.goodNeed(n, at, top);
      this.tips.push(tip);
    });
  }

  private goodNeed(n: CardNeed, x: number, y: number): Tip {
    const cell = itemNeed(this, x, y, n.item, n.have, n.need, CELL, n.words);
    this.drawn.push(...(cell.objects as unknown as Obj[]));
    if (n.quality)
      this.drawn.push(
        this.add
          .image(x + 4, y + CELL - 4, picture(this, "mark-star"))
          .setOrigin(0, 1)
          .setScale(2)
          .setTint(QUALITY_TINT[n.quality]),
      );
    if (n.given)
      this.drawn.push(
        this.add
          .image(x + CELL - 2, y + 2, picture(this, "mark-tick"))
          .setOrigin(1, 0)
          .setScale(2),
      );
    return cell.tip;
  }

  /** Money: the coin in a slot, and only the price under it, for both numbers are long. */
  private coinNeed(n: CardNeed, x: number, y: number): Tip {
    const short = n.have < n.need;
    const cell = slot(this, x, y, "empty", 3);
    cell.hit.removeInteractive();
    this.drawn.push(
      cell,
      this.add
        .image(x + CELL / 2, y + CELL / 2, picture(this, "mark-coin"))
        .setScale(3)
        .setAlpha(short ? 0.35 : 1),
      this.add
        .text(x + CELL / 2, y + CELL, String(n.need), {
          ...TEXT.number,
          color: short ? INK.danger : INK.ink,
        })
        .setOrigin(0.5, 0),
    );
    return tipOn(
      cell.hit,
      short ? `${n.words}. You have ${n.have}g.` : n.words,
    );
  }

  /** The valley round the place, with a pin on it. */
  private drawMap(
    place: NonNullable<JournalCard["place"]>,
    x: number,
    w: number,
  ): void {
    const a = VALLEY_AREAS.find((v) => v.id === place.area);
    if (!a) return;
    const h = FOOT - LOWER;
    // The drawing at one unit a pixel, turned so that the place is near the middle.
    const cx = Phaser.Math.Clamp(a.x - w / 2, 0, MAP_SIZE.w - w);
    const cy = Phaser.Math.Clamp(a.y - h / 2, 0, MAP_SIZE.h - h);
    const image = this.add
      .image(x - cx, LOWER - cy, this.map)
      .setOrigin(0)
      .setCrop(cx, cy, w, h);
    const edge = this.add
      .rectangle(x, LOWER, w, h, 0, 0)
      .setOrigin(0)
      .setStrokeStyle(4, COLOR.ink);
    const pin = mark(
      this,
      x + a.x - cx - 16,
      Math.max(LOWER + 2, LOWER + a.y - cy - 30),
      "pin",
      place.words,
    );
    const over = this.add.zone(x, LOWER, w, h).setOrigin(0);
    const tip = tipOn(over, place.words);
    this.drawn.push(image, edge, ...pin.objects, over);
    this.tips.push(tip);
  }

  /** The card's own button: keep a goal on screen, give a request up, or go to the hall's list. */
  private drawActs(c: JournalCard): void {
    const y = FOOT - 40;
    // The button's own press ends before the card under it is made again.
    const later = (run: () => void) => () => {
      this.time.delayedCall(0, run);
    };
    if (c.act === "projects")
      this.drawn.push(
        button(
          this,
          LEFT,
          y,
          200,
          40,
          "See Projects",
          later(() => this.show("projects")),
        ),
      );
    else if (c.act === "keep")
      this.drawn.push(
        button(
          this,
          LEFT,
          y,
          200,
          40,
          c.kept ? "    Stop keeping" : "    Keep on screen",
          later(() => this.keep(c.id)),
        ),
        markImage(this, LEFT + 26, y + 20, "pin", 32),
      );
    else if (c.act === "cancel" && this.confirming === c.id)
      this.drawn.push(
        this.add.text(LEFT, y - 74, "Cancel this request?", TEXT.body),
        button(
          this,
          LEFT,
          y - 46,
          200,
          40,
          "Yes, cancel it",
          later(() => this.answer(true)),
          { danger: true },
        ),
        button(
          this,
          LEFT,
          y,
          200,
          40,
          "No, keep it",
          later(() => this.answer(false)),
        ),
      );
    else if (c.act === "cancel")
      this.drawn.push(
        button(
          this,
          LEFT,
          y,
          200,
          40,
          "Cancel request",
          later(() => this.askCancel(c.id)),
        ),
      );
  }

  // ---- the keys ----------------------------------------------------------------

  private keys(c: JournalCard | undefined): string {
    const act =
      c && this.confirming === c.id
        ? "Y: yes   N: no"
        : c?.act === "keep"
          ? c.kept
            ? "Enter: stop keeping"
            : "Enter: keep on screen"
          : c?.act === "projects"
            ? "Enter: see Projects"
            : c?.act === "cancel"
              ? "X: cancel request"
              : "";
    return [
      this.cards.length > 1 ? "Up and Down: pick" : "",
      "Left and Right: page",
      act,
      this.tips.length > 0 ? "Tab: look closer" : "",
      "Esc: close",
    ]
      .filter(Boolean)
      .join("   ");
  }

  /** Go round the card's pictures, showing the words of each. */
  private look(by: number): void {
    const n = this.tips.length;
    if (n === 0) return;
    this.tips[this.tipAt]?.focus(false);
    this.tipAt = this.tipAt < 0 && by < 0 ? n - 1 : (this.tipAt + by + n) % n;
    this.tips[this.tipAt]!.focus(true);
  }

  private enter(): void {
    const act = this.card?.act;
    if (act === "keep") this.keep();
    else if (act === "projects") this.show("projects");
  }

  /** Keep a goal on the goal line, or let it go. */
  private keep(id = this.selected): void {
    const c = this.cards.find((x) => x.id === id);
    if (!id || c?.act !== "keep" || id === MORE_ROW) return;
    pinGoal(this.state, id);
    audio.sfx("ui.toggle");
    this.selected = id;
    this.refresh();
  }

  /** Ask before giving up a request. */
  private askCancel(id = this.selected): void {
    if (this.cards.find((c) => c.id === id)?.act !== "cancel") return;
    this.confirming = id;
    this.drawCard();
  }

  private answer(yes: boolean): void {
    const id = this.confirming;
    if (!id) return;
    this.confirming = undefined;
    // Giving one up costs nothing.
    if (yes && cancelQuest(this.state, id)) this.selected = undefined;
    this.refresh();
  }

  private close(): void {
    closeWindow(this);
  }
}
