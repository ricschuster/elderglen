import Phaser from "phaser";
import {
  animalRows,
  giftLogRows,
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
import { escTaken, takeEsc } from "./escape";
import { frame } from "./panel";
import { addPortrait } from "./portrait";
import { paintOther } from "./art";
import { tintForSlot } from "./remoteplayers";
import { STATE_KEY } from "./state";
import { Tooltip } from "./tooltip";
import { button, COLOR, icon, INK, inset, TEXT } from "./ui-kit";

const TITLE = { ...TEXT.title, color: INK.gold };
const BODY = { ...TEXT.body, lineSpacing: 8 };

const hearts = (n: number, max: number): string =>
  "♥".repeat(n) + "♡".repeat(Math.max(0, max - n));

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
    for (let h = 0; h < 10; h++) {
      const key =
        h < n ? "ui-heart-full" : h < cap ? "ui-heart-empty" : "ui-heart-grey";
      const at = x + h * (7 * unit + unit);
      add(icon(this, at, y, key, unit));
      // The next heart fills from the left, past its outline at once, so a first talk or gift shows.
      if (h === n && h < cap && part > 0) {
        const next = icon(this, at, y, "ui-heart-full", unit);
        const w = 1 + Math.ceil((next.frame.width - 2) * part);
        add(next.setCrop(0, 0, w, next.frame.height));
      }
    }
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
    const fig = this.add
      .image(
        LIST_X + 28,
        y + ROW_H - 8,
        paintOther(this, this.registry.get(STATE_KEY) as GameState, r.id),
        "down-0",
      )
      .setOrigin(0.5, 1);
    fig.setScale(Math.min(1, 44 / fig.height));
    add(fig);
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
    add(
      this.add.text(
        LIST_X + 160,
        LIST_TOP + 76,
        `${relationWord(r.relationship, r.hearts)}   Birthday: ${birthdayText(r.id)}`,
        BODY,
      ),
    );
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
    const entries = giftLogRows(g, r.id);
    add(
      this.add.text(
        LIST_X + 16,
        LIST_TOP + 184,
        entries.length === 0
          ? "No gift tastes learned yet."
          : "Gift log\n" +
              entries
                .map((e) => `${e.item}: ${TASTE_WORD[e.taste]}`)
                .join("\n"),
        { ...BODY, wordWrap: { width: 440 } },
      ),
    );
    this.drawEvents(r, add);
    this.detail.push(
      button(this, LIST_X + LIST_W - 136, LIST_TOP + 8, 120, 40, "< Back", () =>
        this.closeDetail(),
      ),
    );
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
        button(this, x + 330, y, 108, 32, `Replay (${i + 1})`, () =>
          this.replay(l.id),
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

/** The Animals tab (note 49): the horse and every farm animal, with hearts and petting. */
export class AnimalsScene extends Phaser.Scene {
  constructor() {
    super("animals");
  }

  create(): void {
    const g = this.registry.get(STATE_KEY) as GameState;
    frame(this, "Animals", () => undefined);
    this.add.text(48, 62, "Animals", TITLE);
    inset(this, 44, 106, 872, 352);
    animalRows(g).forEach((r, i) => {
      const y = 118 + (i % 10) * 32;
      const x = 60 + Math.floor(i / 10) * 440;
      this.add.text(x, y, `${r.name} (${r.kind})`, TEXT.body);
      if (r.hearts === undefined) return;
      this.add.text(
        x + 240,
        y,
        `${hearts(r.hearts, r.maxHearts ?? 5)}  ${r.petted ? "petted" : "not petted"}`,
        { ...TEXT.body, color: r.petted ? INK.good : INK.gold },
      );
    });
  }
}

/** The Special Items tab (note 49): keepsakes and keys held, and what each does. */
export class SpecialScene extends Phaser.Scene {
  constructor() {
    super("special");
  }

  create(): void {
    const g = this.registry.get(STATE_KEY) as GameState;
    frame(this, "Special Items", () => undefined);
    this.add.text(48, 62, "Special Items", TITLE);
    inset(this, 44, 106, 872, 390);
    specialItems(g).forEach((s, i) => {
      const y = 118 + i * 70;
      this.add.text(60, y, s.name, { ...TEXT.body, color: INK.gold });
      this.add.text(60, y + 28, s.text, {
        ...TEXT.body,
        wordWrap: { width: 840 },
      });
    });
  }
}
