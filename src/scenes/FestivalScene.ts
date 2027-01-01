import { HAT_HOW } from "../core/hats";
import Phaser from "phaser";
import { dateOf } from "../core/calendar";
import {
  enterFestival,
  festivalMapFor,
  type Festival,
  enterProblem,
  festivalDayToday,
  leaveFestival,
} from "../core/festivals";
import { itemById } from "../core/items";
import type { GameState } from "../core/save";
import { homeDoor, type HomeDoor } from "../core/homes";
import { LOCAL_PLAYER } from "../core/players";
import {
  GROUP_POINTS,
  MAX_GROUP_POINTS,
  SHOW_GROUPS,
  TABLE_SIZE,
  groupOf,
  judge,
  judgeProblem,
  judgedThisYear,
  scoreTable,
  valuePoints,
  type ShowGroup,
} from "../core/showing";
import { QUALITY_TINT } from "../core/quality";
import { BackpackGrid, PACK_COLS } from "./backpack-grid";
import { itemCell, itemIcon } from "./ui-items";
import { onTap, tipOn } from "./marks";
import { picture } from "./pixel-marks";
import { SlotCursor, type Target } from "./slot-cursor";
import { clockText } from "../core/clock";
import { frame, fullPanel, Menu, hintLine } from "./panel";
import { STATE_KEY } from "./state";
import { currentSession } from "../net/session";
import type { ScreenRef } from "../core/screens";
import { closeWhenDone, openShared } from "./guestlive";
import { festivalAsk, festivalView } from "./farm-festival-net";
import { button, TEXT, INK } from "./ui-kit";

/**
 * Today's festival, drawn over the farm. As in Stardew, time stands still
 * while the player is here, and leaving puts them back outside at 10 pm. It first asks, since
 * leaving cannot be undone. The prize counter and the festival game are hooks:
 * a festival lists them in its data and they show here once it has any.
 */
/**
 * How the scene is used. "ask" is the invitation on the farm (a festival with a
 * map sends the player there, one without shows its screen). "leave" asks
 * before going home from a festival map. "panel" is one counter or the display
 * table, opened from a service on the festival map, and closing it stays there.
 */
export interface FestivalData {
  mode?: "ask" | "leave" | "panel";
  panel?: "showing" | "counter";
  /** The display table's service, to take its lock in a session (one table for the farm, note 111). */
  ref?: ScreenRef;
}

const TABLE_Y = 148;
const PACK_Y = 266;
/** A good that stands for each kind the judge counts. */
const GROUP_ITEM: Record<ShowGroup, string> = {
  artisan: "cheese",
  dish: "fried-egg",
  forage: "wild-garlic",
  fruit: "apple",
  vegetable: "parsnip",
  mineral: "copper-bar",
  fish: "carp",
  animal: "egg",
};
const GROUP_WORDS: Record<ShowGroup, string> = {
  artisan: "Artisan goods",
  dish: "Cooking",
  forage: "Forage",
  fruit: "Fruit",
  vegetable: "Vegetables",
  mineral: "Minerals",
  fish: "Fish",
  animal: "Animal goods",
};

export class FestivalScene extends Phaser.Scene {
  private state!: GameState;
  private inside = false;
  private mode: NonNullable<FestivalData["mode"]> = "ask";
  private only: FestivalData["panel"];
  private ref: ScreenRef | undefined;
  private message!: Phaser.GameObjects.Text;

  constructor() {
    super("festival");
  }

  init(data?: FestivalData): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.inside = false;
    this.cursor = undefined;
    this.mode = data?.mode ?? "ask";
    this.only = data?.panel;
    this.ref = data?.ref;
  }

  create(): void {
    const f = festivalDayToday(this.state.day.clock.day);
    if (!f || (this.mode === "ask" && enterProblem(this.state)))
      return this.close(false);
    // A counter has the shop screen of its own (note 153).
    if (this.mode === "panel" && this.only === "counter")
      return void this.scene.start("fair");
    const { message } = frame(this, f.name, () =>
      this.close(this.inside && this.mode === "ask"),
    );
    if (this.mode === "panel") {
      // The shared display is used by one player at a time: the host's book gives the lock (note 111).
      if (this.only === "showing" && this.ref && currentSession()) {
        closeWhenDone(this);
        return openShared(
          this.ref,
          () => this.enter(),
          (why) => message.setText(why),
        );
      }
      return this.enter();
    }
    const leaving = this.mode === "leave";
    this.add
      .text(
        480,
        200,
        leaving
          ? `Leave the ${f.name}?\nIt will be ${clockText(f.ends)} when you are home, and you cannot come back.`
          : `Go to the ${f.name}?\nTime stops while you are there, and it is ${clockText(f.ends)} when you leave.`,
        { ...TEXT.body, color: INK.ink, align: "center" },
      )
      .setOrigin(0.5);
    const go = () => (leaving ? this.goHome() : this.enter());
    const yes = this.button(320, 330, leaving ? "Leave" : "Go", false, go);
    const no = this.button(640, 330, leaving ? "Stay" : "Not now", true, () =>
      this.close(false),
    );
    this.input.keyboard?.on("keydown-ENTER", () => {
      if (!this.inside) go();
    });
    hintLine(this, "Enter: yes   Esc: no", { y: 472, centre: true });
    this.asking = [yes, no].flat();
  }

  private asking: { destroy(): void }[] = [];

  private say(text: string): void {
    this.message?.setText(text);
  }

  /** Show what the host said about this player's last festival action, a moment after it answers. */
  private hostSaid(): void {
    this.time.delayedCall(350, () => {
      const lines = currentSession()?.takeFestivalLines() ?? [];
      if (lines.length > 0) this.say(lines.join(" "));
    });
  }

  /**
   * Leave a festival: the clock moves on and the player is back at their own door on the farm (note 14, owner
   * 2026-11-29, Stardew), from a festival map or one held in place alike.
   */
  private goHome(): void {
    // With other players the festival ends when every player has chosen to leave; the host sends everyone home.
    const net = currentSession();
    if (net)
      return festivalAsk(net, { kind: "festival-leave" }, (why) => {
        if (why !== undefined) return this.say(why);
        this.close(false, homeDoor(this.state, net.localId));
      });
    this.close(true, homeDoor(this.state, LOCAL_PLAYER));
  }

  private enter(): void {
    if (this.inside) return;
    const f =
      this.mode === "panel"
        ? festivalDayToday(this.state.day.clock.day)
        : enterFestival(this.state);
    if (!f) return this.close(false);
    // A festival with a map is played there, not on this screen.
    const built = festivalMapFor(f, dateOf(this.state.day.clock.day).year);
    if (built && this.mode === "ask")
      return this.close(false, { map: built, entry: "door" });
    this.inside = true;
    this.asking.forEach((o) => o.destroy());
    fullPanel(this);
    this.add.text(48, 48, f.name, { ...TEXT.title, color: INK.ink });
    this.add.text(48, 88, f.blurb, {
      ...TEXT.body,
      color: INK.ink,
      wordWrap: { width: 824 },
    });
    this.message = this.add.text(48, 424, "", {
      ...TEXT.body,
      color: INK.gold,
      wordWrap: { width: 640 },
    });
    const kb = this.input.keyboard;
    kb?.on("keydown-UP", () => this.arrow(0, -1));
    kb?.on("keydown-DOWN", () => this.arrow(0, 1));
    kb?.on("keydown-LEFT", () => this.arrow(-1, 0));
    kb?.on("keydown-RIGHT", () => this.arrow(1, 0));
    const act = () => (this.cursor ? this.cursor.press() : this.menu?.press(0));
    kb?.on("keydown-SPACE", act);
    kb?.on("keydown-ENTER", () => this.cursor?.press());

    const tabs: { text: string; show: () => void }[] = [];
    const want = (p: FestivalData["panel"]) =>
      this.mode !== "panel" || this.only === p;
    if (f.activity === "showing" && want("showing"))
      tabs.push({ text: "The table", show: () => this.showingPanel() });
    if (f.activity === "sights")
      tabs.push({ text: "Look around", show: () => this.sightsPanel(f) });
    if (f.counter.length > 0 && want("counter"))
      tabs.push({ text: "Counter", show: () => this.openCounter() });
    // One tab alone needs no button: the Showing table stands where it would be.
    (tabs.length > 1 ? tabs : []).forEach((t, i) =>
      this.button(
        140 + i * 190,
        150,
        t.text,
        false,
        () => this.switchTo(t.show),
        170,
        36,
      ),
    );
    const panel = this.mode === "panel";
    this.button(
      800,
      470,
      panel ? "Done" : "Leave",
      true,
      () => this.close(!panel),
      200,
      50,
    );
    const first = tabs[0];
    if (first) this.switchTo(first.show);
  }

  private panel: { destroy(): void }[] = [];
  private menu?: Menu;
  private cursor?: SlotCursor;
  private onArrow?: (dx: number, dy: number) => void;

  private arrow(dx: number, dy: number): void {
    if (this.onArrow) this.onArrow(dx, dy);
    else if (dy !== 0) this.menu?.move(dy);
  }

  /** Clear the current panel and build another. */
  private switchTo(show: () => void): void {
    this.menu?.destroy();
    this.menu = undefined;
    this.cursor?.destroy();
    this.cursor = undefined;
    this.onArrow = undefined;
    this.panel.forEach((o) => o.destroy());
    this.panel = [];
    this.message.setText("");
    show();
  }

  /** The counter's screen, over this one, which waits. */
  private openCounter(): void {
    this.scene.launch("fair", { back: true });
    this.scene.pause();
  }

  private showingPanel(): void {
    hintLine(this, "Arrows: move   Enter: put or take back   Esc: close");
    const net = currentSession();
    const day = this.state.day.clock.day;
    // In a session the table is the farm's one: it starts as the host has it, and each change is sent.
    const shared = () => festivalView(net, day)?.showing;
    const table: string[] = net ? [...(shared()?.table ?? [])] : [];
    const send = () => {
      if (net)
        festivalAsk(net, { kind: "showing-set", ids: [...table] }, (why) => {
          if (why !== undefined) this.say(why);
        });
    };
    const inv = this.state.inventory;
    const name = (id: string) => itemById(id)?.name ?? id;
    const on = (id: string) => table.filter((t) => t === id).length;
    let drawn: Phaser.GameObjects.GameObject[] = [];

    const describe = (id: string): string => {
      const group = groupOf(id);
      return group
        ? `${name(id)}: ${group}, value ${valuePoints(id)}`
        : `${name(id)} cannot be shown.`;
    };
    const put = (i: number) => {
      const id = inv.slot(i)?.id;
      if (!id) return;
      this.say(describe(id));
      if (!groupOf(id)) return;
      if (table.length >= TABLE_SIZE)
        return this.say("The table holds nine goods.");
      if (on(id) >= inv.count(id)) return;
      table.push(id);
      send();
      redraw();
    };
    const take = (at: number) => {
      if (table[at] === undefined) return;
      table.splice(at, 1);
      send();
      redraw();
    };

    const grid = new BackpackGrid(this, this.state, {
      x: 48,
      y: PACK_Y,
      look: (id) => ({ dim: !groupOf(id) || on(id) >= inv.count(id) }),
      onClick: (i) => put(i),
      onHover: (i) => {
        const id = i === undefined ? undefined : inv.slot(i)?.id;
        if (id) this.say(describe(id));
      },
    });
    const cursor = new SlotCursor(this);
    this.cursor = cursor;

    const judgeTable = () => {
      if (net)
        return festivalAsk(net, { kind: "showing-judge" }, (why) => {
          if (why !== undefined) return this.say(why);
          this.hostSaid();
          this.time.delayedCall(400, () => redraw());
        });
      const why = judgeProblem(this.state, table);
      if (why !== undefined) return this.say(why);
      const r = judge(this.state, table)!;
      this.say(
        `${r.score.total} points: place ${r.place.place}. You win ${r.place.tokens} show tokens.${r.place.place === 1 ? ` The judge pins a rosette hat on you. ${HAT_HOW}` : ""}`,
      );
      redraw();
    };
    // Each player collects the prize from the judge themselves (note 111 decision 6).
    const collect = () =>
      festivalAsk(net!, { kind: "showing-collect" }, (why) => {
        if (why !== undefined) return this.say(why);
        this.hostSaid();
      });
    const actions: Target[] = [];
    const action = (y: number, text: string, run: () => void) => {
      this.panel.push(...this.button(800, y, text, false, run, 200, 50));
      actions.push({ x: 700, y: y - 25, w: 200, h: 50, run });
    };
    action(180, "Judge", judgeTable);
    if (net) action(250, "Collect prize", collect);

    const redraw = () => {
      for (const o of drawn) o.destroy();
      const from = this.children.length;
      // The table, its nine places in a row.
      this.add.rectangle(42, TABLE_Y - 6, 606, 76, 0x8a5a34).setOrigin(0);
      const places: Target[] = [];
      for (let i = 0; i < TABLE_SIZE; i++) {
        const x = 48 + i * 66;
        const id = table[i];
        const cell = itemCell(this, x, TABLE_Y, id ? { item: id } : {});
        const words = id ? describe(id) : "An empty place on the table.";
        onTap(cell.hit, () => take(i));
        tipOn(cell.hit, words);
        places.push({
          x,
          y: TABLE_Y,
          w: 64,
          h: 64,
          run: () => take(i),
          seen: () => this.say(words),
        });
      }
      this.scoreLine(table, net ? shared()?.result : undefined);
      drawn = this.children.list.slice(from);
      grid.draw(undefined);
      const pack: Target[][] = [];
      for (let i = 0; i < grid.size; i++)
        (pack[Math.floor(i / PACK_COLS)] ??= []).push({
          ...grid.at(i),
          w: 48,
          h: 48,
          run: () => put(i),
          seen: () => {
            const id = inv.slot(i)?.id;
            if (id) this.say(describe(id));
          },
        });
      cursor.set([actions, places, ...pack]);
    };
    redraw();
    cursor.move(0, 1);
    this.onArrow = (dx, dy) => cursor.move(dx, dy);
  }

  /** The judge's marks under the table: how many kinds, what they are worth, and the points. */
  private scoreLine(
    table: string[],
    placed: { place: number; points: number } | undefined,
  ): void {
    const y = 232;
    const note = placed
      ? `The judge scored the farm's table: place ${placed.place}, ${placed.points} points.`
      : !currentSession() && judgedThisYear(this.state)
        ? "The judge has scored your table this year."
        : "";
    if (note) {
      this.add.text(48, y - 6, note, { ...TEXT.body, color: INK.gold });
      return;
    }
    const score = scoreTable(table);
    const groups = new Set(table.map(groupOf));
    SHOW_GROUPS.forEach((group, i) => {
      const x = 48 + i * 34;
      const has = groups.has(group);
      const icon = itemIcon(this, x + 16, y + 12, GROUP_ITEM[group], 32);
      icon?.setAlpha(has ? 1 : 0.25);
      if (icon) {
        icon.setInteractive();
        tipOn(
          icon,
          `${GROUP_WORDS[group]}: ${has ? "on the table" : "not shown"}. Each kind adds ${GROUP_POINTS}, up to ${MAX_GROUP_POINTS}.`,
        );
      }
    });
    const star = this.add
      .image(344, y + 12, picture(this, "mark-star"))
      .setScale(3)
      .setTint(QUALITY_TINT.gold)
      .setInteractive();
    tipOn(star, "Price and quality of the goods add these points.");
    this.add.text(360, y, `${score.value}`, TEXT.number);
    this.add.text(408, y, `${table.length}/${TABLE_SIZE}`, TEXT.number);
    this.add.text(480, y, `Points: ${score.total}`, {
      ...TEXT.body,
      color: INK.gold,
    });
  }

  private sightsPanel(f: Festival): void {
    const menu = new Menu(this, {
      x: 48,
      y: 196,
      w: 640,
      title: "Look around",
      visible: 4,
    });
    this.menu = menu;
    menu.setFocus(true);
    menu.setRows(
      (f.sights ?? []).map((s) => ({
        label: s.name,
        buttons: [{ text: "Look", run: () => this.message.setText(s.line) }],
      })),
    );
  }

  /** A kit button centred on (cx, cy); `danger` is the rust one for leaving. */
  private button(
    cx: number,
    cy: number,
    text: string,
    danger: boolean,
    run: () => void,
    w = 300,
    h = 60,
  ): { destroy(): void }[] {
    return [button(this, cx - w / 2, cy - h / 2, w, h, text, run, { danger })];
  }

  /** Close the screen. Leaving a festival you went to moves the clock on. */
  private close(
    left: boolean,
    goto?: HomeDoor | { map: string; entry: string },
  ): void {
    if (left) leaveFestival(this.state);
    this.scene.stop();
    this.scene.resume("farm", goto ? { goto } : undefined);
  }
}
