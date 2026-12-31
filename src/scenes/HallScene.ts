import { currentGoal } from "../core/goals";
import { itemWords } from "../core/itemwords";
import { audio } from "../audio/engine";
import { isToolId } from "../core/toolitems";
import Phaser from "phaser";
import {
  rewardText,
  HALL_ROOMS,
  slotFor,
  type BundleDef,
  type BundleItem,
} from "../core/bundles";
import { splitQuality } from "../core/quality";
import { hatById, HAT_HOW } from "../core/hats";
import { allItems, itemById } from "../core/items";
import {
  CATEGORY_NAMES,
  categoryOf,
  type ArtisanCategory,
} from "../core/artisan";
import { howFromSlot } from "../core/goods";
import { packStep } from "../core/packview";
import { QUALITY_TINT } from "../core/quality";
import { iconKey } from "./art";
import { BackpackGrid, PACK_COLS, PACK_PITCH } from "./backpack-grid";
import { hallParty } from "./hall-party";
import { fitIcon } from "./icon-fit";
import { picture } from "./pixel-marks";
import { Purse } from "./purse";
import type { GameState } from "../core/save";
import { GUESTS_PAID } from "../core/roomrewards";
import { hasFlag } from "../core/worldflags";
import { closeWhenDone, dispatch, followGuest } from "./guestlive";
import { endDue } from "../core/sleep";
import { resumeSave } from "./storage";
import { lastSeatDue, noteRooms, STORY_VISIT } from "../core/storyscenes";
import { currentSession, GuestSession } from "../net/session";
import { frame, Menu, hintLine } from "./panel";
import { STATE_KEY } from "./state";
import { INK, slot, TEXT, tipBox } from "./ui-kit";

const name = (id: string) =>
  itemById(id)?.name ?? CATEGORY_NAMES[id as ArtisanCategory] ?? id;

const PACK_X = 316;
const PACK_Y = 324;
const RIGHT_X = 320;
const RIGHT_W = 916 - RIGHT_X;
const GOOD_PITCH = 72;
const GOODS_PER_ROW = 8;
const GOODS_Y = 160;

/** The picture of a bundle's slot: its own good, else the first good that fills it. */
function slotIcon(item: BundleItem): string | undefined {
  const first = item.anyOf?.[0] ?? item.id;
  return (
    iconKey(item.id) ??
    iconKey(first) ??
    iconKey(allItems().find((i) => categoryOf(i.id) === first)?.id ?? first)
  );
}

/** The mark a bundle wears in the hall's list: its reward, a coin, or else its first good. */
export function bundleIcon(scene: Phaser.Scene, b: BundleDef): string {
  const prize = b.reward.item;
  return (
    (prize && iconKey(prize.id)) ??
    (b.reward.money
      ? picture(scene, "mark-coin")
      : (slotIcon(b.items[0]!) ?? ""))
  );
}

/**
 * One hall room's hand-in page, drawn over the hall map and opened from the room's scroll
 * (note 150). The bundles stand on the left, the picked one's goods as icon slots on the right,
 * and the whole backpack below: a click on a good the bundle takes hands it in. A room that is
 * not ready (locked, or with no bundles yet) shows why instead.
 */
export class HallScene extends Phaser.Scene {
  private state!: GameState;
  private bundleMenu!: Menu;
  /** The hats to take from a finished bundle that gives them; it stands where the pack does. */
  private hatMenu: Menu | undefined;
  private pack!: BackpackGrid;
  private purse!: Purse;
  private title!: Phaser.GameObjects.Text;
  private need!: Phaser.GameObjects.Text;
  private detail!: Phaser.GameObjects.Text;
  private message!: Phaser.GameObjects.Text;
  /** 0 the bundles, 1 the backpack (or hats), 2 the bundle's goods. */
  private column: 0 | 1 | 2 = 0;
  private slotAt = 0;
  private goodAt = 0;
  private drawn: { destroy(): void }[] = [];
  private tip: { destroy(): void }[] = [];
  /** Ends the celebration that is on screen. */
  private party: (() => void) | undefined;
  private room: string = HALL_ROOMS[0]!.id;
  /** A guest's hand-in on its way to the host: the bundle, to say when it finishes. */
  private watch?: { bundle: string; paid: boolean };

  constructor() {
    super("hall");
  }

  init(data: { room?: string }): void {
    this.room = data.room ?? HALL_ROOMS[0]!.id;
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.column = 0;
    this.slotAt = 0;
    this.goodAt = 0;
    this.drawn = [];
    this.tip = [];
    this.party = undefined;
    this.hatMenu = undefined;
    this.watch = undefined;
  }

  create(): void {
    const { message, close } = frame(
      this,
      HALL_ROOMS.find((r) => r.id === this.room)?.name ?? "Village hall",
      () => this.close(),
    );
    this.message = message.setY(470);
    // The backpack takes the foot of the page, so Close stands at the top.
    close?.move(820, 34);
    hintLine(
      this,
      "Arrows: move   Enter: hand in   Tab: switch   Esc: close",
    ).setY(489);
    this.bundleMenu = new Menu(this, {
      x: 44,
      y: 82,
      w: 264,
      title: "Bundles",
      // The Larder has six.
      visible: 6,
      rowH: 46,
      onCursor: () => {
        this.goodAt = 0;
        this.refresh();
      },
    });
    this.title = this.add.text(RIGHT_X, 74, "", TEXT.title);
    this.need = this.add
      .text(916, 80, "", { ...TEXT.body, color: INK.gold })
      .setOrigin(1, 0);
    this.detail = this.add.text(RIGHT_X, 108, "", {
      ...TEXT.body,
      color: INK.inkSoft,
      wordWrap: { width: RIGHT_W },
      lineSpacing: -2,
    });
    this.purse = new Purse(this, 44, 406, 256);
    this.pack = new BackpackGrid(this, this.state, {
      x: PACK_X,
      y: PACK_Y,
      look: (id) => {
        const takes = this.takes(id);
        return { dim: !takes, wanted: takes };
      },
      onClick: (i) => this.clickSlot(i),
      onHover: (i) => this.packTip(i),
    });
    const kb = this.input.keyboard;
    kb?.addCapture("TAB");
    kb?.on("keydown-UP", () => this.step(0, -1));
    kb?.on("keydown-DOWN", () => this.step(0, 1));
    kb?.on("keydown-LEFT", () => this.step(-1, 0));
    kb?.on("keydown-RIGHT", () => this.step(1, 0));
    kb?.on("keydown-TAB", () => this.focus(this.column === 0 ? 1 : 0));
    // Enter on a bundle goes over to the backpack: it did nothing, and a player left thinking the good was given.
    kb?.on("keydown-ENTER", () => this.enter());
    kb?.on("keydown", () => this.party?.());
    // A guest's hand-ins go to the host; the panel redraws when its answer arrives (note 108 group 4).
    followGuest(
      this,
      () => this.refresh(),
      (text) => {
        this.watch = undefined;
        this.message.setText(text);
      },
    );
    closeWhenDone(this);
    this.focus(0);
    // Open on a bundle the pack can add to, else on one still wanting: the list shows five and the sixth, the one
    // the goal meant, stood below the fold (note 148).
    const { hall, inventory } = this.state;
    const held = inventory.save().flatMap((s) => (s ? [s.id] : []));
    const list = hall.bundlesIn(this.room);
    const wants = (b: BundleDef) =>
      held.some((id) => !hall.problem(inventory, b.id, id));
    const goal = currentGoal(this.state)?.bundle;
    const meant = list.findIndex((b) => b.id === goal && wants(b));
    const first = meant >= 0 ? meant : list.findIndex(wants);
    const open =
      first >= 0 ? first : list.findIndex((b) => !hall.complete(b.id));
    if (hall.roomStatus(this.room) === "ready" && open > 0)
      this.bundleMenu.move(open);
    // With something to give, Enter gives it at once (note 148, player n17).
    if (hall.roomStatus(this.room) === "ready" && first >= 0) {
      this.slotAt = Math.max(
        0,
        inventory.save().findIndex((s) => !!s && this.takes(s.id)),
      );
      this.focus(1);
    }
  }

  private bundles(): BundleDef[] {
    const status = this.state.hall.roomStatus(this.room);
    return status === "ready" || status === "done"
      ? this.state.hall.bundlesIn(this.room)
      : [];
  }

  private get bundle(): BundleDef | undefined {
    return this.bundles()[this.bundleMenu.cursor];
  }

  private takes(itemId: string): boolean {
    const b = this.bundle;
    return !!b && !this.state.hall.problem(this.state.inventory, b.id, itemId);
  }

  private focus(column: 0 | 1 | 2): void {
    if (this.party) return;
    this.column = column;
    this.bundleMenu.setFocus(column === 0);
    this.hatMenu?.setFocus(column === 1);
    this.refresh();
  }

  private step(dx: number, dy: number): void {
    if (this.party) return;
    const goods = this.bundle?.items.length ?? 0;
    if (this.column === 0) {
      if (dy !== 0) this.bundleMenu.move(dy);
      else if (goods > 0) this.focus(1);
      return;
    }
    if (this.column === 2) {
      const next = packStep(this.goodAt, dx, dy, GOODS_PER_ROW, goods);
      // Down from the last row goes back to the pack; so does up past the first.
      if (dy > 0 && next === this.goodAt) return this.focus(1);
      if (next === "out") return this.focus(dx < 0 ? 0 : 2);
      this.goodAt = next;
      return this.refresh();
    }
    if (this.hatMenu) {
      if (dy !== 0) this.hatMenu.move(dy);
      else this.focus(0);
      return;
    }
    const next = packStep(this.slotAt, dx, dy, PACK_COLS, this.pack.size);
    if (next === "out") return this.focus(dx < 0 ? 0 : 2);
    if (next !== this.slotAt) audio.sfx("ui.move");
    this.slotAt = next;
    this.refresh();
  }

  private enter(): void {
    if (this.party) return;
    if (this.column === 0) return this.focus(1);
    if (this.column !== 1) return;
    if (this.hatMenu) this.hatMenu.press(0);
    else this.clickSlot(this.slotAt);
  }

  private clickSlot(i: number): void {
    this.slotAt = i;
    this.column = 1;
    this.bundleMenu.setFocus(false);
    const stack = this.state.inventory.slot(i);
    const bundle = this.bundle;
    if (!stack || !bundle) return this.refresh();
    const why = this.state.hall.problem(
      this.state.inventory,
      bundle.id,
      stack.id,
    );
    if (isToolId(stack.id) || why) {
      audio.sfx("ui.error");
      // A good of the right kind says what is missing: its quality, or room for the reward.
      const tell = why && slotFor(bundle, splitQuality(stack.id).base);
      return this.say(`Not for this one.${tell ? ` ${why}` : ""}`);
    }
    this.give(bundle.id, stack.id);
  }

  private say(text: string): void {
    this.message.setText(text);
    this.refresh();
  }

  private hideTip(): void {
    for (const o of this.tip.splice(0)) o.destroy();
  }

  /** A small box of words by a slot, kept inside the page. */
  private showTip(text: string, x: number, y: number, above: boolean): void {
    this.hideTip();
    const words = this.add
      .text(0, 0, text, {
        ...TEXT.body,
        wordWrap: { width: 360 },
        lineSpacing: -2,
      })
      .setDepth(51);
    const w = Math.ceil((words.width + 28) / 4) * 4;
    const h = Math.ceil((words.height + 20) / 4) * 4;
    const bx = Phaser.Math.Clamp(x - w / 2, 24, 936 - w);
    const by = Math.min(above ? y - h : y, 540 - h);
    const box = tipBox(this, bx, by, w, h).setDepth(50);
    words.setPosition(bx + 14, by + 9);
    this.tip = [box, words];
  }

  private packTip(i: number | undefined): void {
    const stack = i === undefined ? undefined : this.state.inventory.slot(i);
    if (i === undefined || !stack || this.party) return this.hideTip();
    const { x, y } = this.pack.at(i);
    const { base, quality } = splitQuality(stack.id);
    const tool = base.startsWith("tool:") ? base.slice(5) : undefined;
    // Under the slot: above it the box would cover the reward line.
    this.showTip(
      `${tool ? tool.replace(/^./, (c) => c.toUpperCase()) : name(base)}${quality === "normal" ? "" : ` (${quality})`}${this.takes(stack.id) ? ": click to hand in" : ""}`,
      x + 24,
      y + PACK_PITCH,
      false,
    );
  }

  private goodTip(bundle: BundleDef, i: number): void {
    const item = bundle.items[i]!;
    const quality =
      item.minQuality === "normal" ? "" : ` (${item.minQuality} or better)`;
    // Over the good: under it the box would cover the reward line.
    this.showTip(
      `${item.name ?? name(item.id)}${quality}\n${howFromSlot(this.state, item)}`,
      RIGHT_X + (i % GOODS_PER_ROW) * GOOD_PITCH + 32,
      GOODS_Y + Math.floor(i / GOODS_PER_ROW) * GOOD_PITCH - 2,
      true,
    );
  }

  private refresh(): void {
    const g = this.state;
    const { hall } = g;
    const w = this.watch;
    if (w && hall.complete(w.bundle)) {
      this.watch = undefined;
      return this.finished(w.bundle, w.paid);
    }
    this.purse.set(g.money);
    this.hideTip();
    for (const o of this.drawn.splice(0)) o.destroy();

    const bundles = this.bundles();
    if (bundles.length === 0) return this.notReady(hall.roomStatus(this.room));
    this.bundleMenu.setRows(
      bundles.map((b) => ({
        label: b.name,
        icon: bundleIcon(this, b),
        detail: hall.complete(b.id)
          ? "Done"
          : `${hall.handedIn(b.id).length} of ${b.required}`,
        buttons: [],
      })),
    );
    const bundle = bundles[this.bundleMenu.cursor];
    if (!bundle) return;

    this.title.setText(bundle.name);
    this.need.setText(
      hall.complete(bundle.id)
        ? "Done"
        : bundle.required < bundle.items.length
          ? `Bring any ${bundle.required} of these`
          : "Bring all of these",
    );
    this.detail.setText(bundle.hint).setMaxLines(2);
    this.drawGoods(bundle);
    this.drawReward(bundle);

    const hats = bundle.reward.hats;
    if (hats && hall.complete(bundle.id)) return this.drawHats(bundle);
    this.dropHats();
    this.pack.setVisible(true);
    this.pack.draw(this.column === 1 ? this.slotAt : undefined);
  }

  private drawGoods(bundle: BundleDef): void {
    const { hall } = this.state;
    const given = hall.handedIn(bundle.id);
    bundle.items.forEach((item, i) => {
      const x = RIGHT_X + (i % GOODS_PER_ROW) * GOOD_PITCH;
      const y = GOODS_Y + Math.floor(i / GOODS_PER_ROW) * GOOD_PITCH;
      const done = given.includes(item.id);
      const picked = this.column === 2 && this.goodAt === i;
      const box = slot(this, x, y, picked ? "selected" : "empty");
      this.drawn.push(box);
      box.hit.on("pointerover", (p: Phaser.Input.Pointer) => {
        if (!p.wasTouch && !this.party) this.goodTip(bundle, i);
      });
      box.hit.on("pointerout", (p: Phaser.Input.Pointer) => {
        if (!p.wasTouch) this.hideTip();
      });
      box.hit.on("pointerdown", () => {
        this.goodAt = i;
        this.focus(2);
      });
      const key = slotIcon(item);
      if (key)
        this.drawn.push(
          fitIcon(this.add.image(x + 32, y + 30, key), key, 46).setAlpha(
            done ? 1 : 0.35,
          ),
        );
      else
        this.drawn.push(
          this.add
            .text(x + 32, y + 30, (item.name ?? name(item.id)).slice(0, 6), {
              ...TEXT.body,
            })
            .setOrigin(0.5)
            .setAlpha(done ? 1 : 0.5),
        );
      if (item.count > 1)
        this.drawn.push(
          this.add
            .text(
              x + 60,
              y + 64,
              `${hall.have(bundle.id, item.id)}/${item.count}`,
              { ...TEXT.number, stroke: INK.light, strokeThickness: 4 },
            )
            .setOrigin(1, 1),
        );
      if (item.minQuality !== "normal")
        this.drawn.push(
          this.add
            .image(x + 4, y + 60, picture(this, "mark-star"))
            .setOrigin(0, 1)
            .setScale(2)
            .setTint(QUALITY_TINT[item.minQuality]),
        );
      if (done)
        this.drawn.push(
          this.add
            .image(x + 62, y + 2, picture(this, "mark-tick"))
            .setOrigin(1, 0)
            .setScale(2),
        );
    });
    if (this.column === 2) this.goodTip(bundle, this.goodAt);
  }

  private drawReward(bundle: BundleDef): void {
    const y = 308;
    const label = this.add
      .text(RIGHT_X, y, "Reward:", { ...TEXT.body, color: INK.gold })
      .setOrigin(0, 0.5);
    let x = RIGHT_X + label.width + 8;
    const prize = bundle.reward.item;
    const key = prize
      ? iconKey(prize.id)
      : bundle.reward.money
        ? picture(this, "mark-coin")
        : undefined;
    if (key) {
      this.drawn.push(fitIcon(this.add.image(x + 12, y, key), key, 24));
      x += 32;
    }
    const extra = bundle.reward.keepsake;
    const extraKey = extra ? iconKey(extra) : undefined;
    if (extraKey) {
      this.drawn.push(
        fitIcon(this.add.image(x + 12, y, extraKey), extraKey, 24),
      );
      x += 32;
    }
    const words = this.add
      .text(x, y, rewardText(bundle), TEXT.body)
      .setOrigin(0, 0.5);
    if (words.width > 916 - x) words.setScale((916 - x) / words.width, 1);
    this.drawn.push(label, words);
  }

  private drawHats(bundle: BundleDef): void {
    const g = this.state;
    const hats = bundle.reward.hats!;
    const left = g.hall.hatPicksLeft(bundle.id, g.wardrobe);
    this.pack.setVisible(false);
    if (!this.hatMenu) {
      this.hatMenu = new Menu(this, {
        x: PACK_X,
        y: 290,
        w: 600,
        title: "",
        visible: 3,
        rowH: 48,
      });
      this.hatMenu.focused = this.column === 1;
    }
    this.hatMenu.setRows(
      hats.from.map((id) => ({
        label: hatById(id)?.name ?? id,
        detail: g.wardrobe.has(id) ? "Yours" : `${left} to take`,
        dim: g.wardrobe.has(id) || left === 0,
        buttons:
          g.wardrobe.has(id) || left === 0
            ? []
            : [{ text: "Take", run: () => this.takeHat(bundle.id, id) }],
      })),
    );
  }

  private dropHats(): void {
    this.hatMenu?.destroy();
    this.hatMenu = undefined;
  }

  /** Say why a room cannot take hand-ins yet. */
  private notReady(status: string): void {
    const left = this.state.hall.gateRemaining(this.room);
    this.bundleMenu.setRows([]);
    this.dropHats();
    this.pack.setVisible(false);
    this.title.setText("");
    this.need.setText("");
    this.detail.setText(
      status === "locked"
        ? `Not ready yet. Finish ${left} more ${left === 1 ? "bundle" : "bundles"} in the other rooms first.`
        : "Not ready yet. This room has nothing to hand in for now.",
    );
  }

  private give(bundleId: string, itemId: string): void {
    const g = this.state;
    const why = g.hall.problem(g.inventory, bundleId, itemId);
    if (why) {
      audio.sfx("ui.error");
      return this.say(why);
    }
    const was = g.hall.complete(bundleId);
    const def = g.hall.bundles.find((b) => b.id === bundleId)!;
    const slot = slotFor(def, splitQuality(itemId).base)!;
    const before = g.hall.have(bundleId, slot.id);
    const paid = hasFlag(g, GUESTS_PAID);
    const refused = dispatch(g, {
      kind: "bundle-give",
      room: this.room,
      bundle: bundleId,
      item: itemId,
    });
    if (refused === "sent") {
      this.watch = { bundle: bundleId, paid };
      return;
    }
    if (refused) {
      audio.sfx("ui.error");
      return this.say(refused);
    }
    g.goals.gave = bundleId;
    if (g.hall.complete(bundleId) && !was) this.finished(bundleId, paid);
    else {
      audio.sfx("bundle.item");
      const now = g.hall.have(bundleId, slot.id);
      const many = slot.count > 1 ? ` (${now - before})` : "";
      const more = slot.count - now;
      const left = def.required - g.hall.handedIn(bundleId).length;
      this.say(
        `Handed in: ${itemWords(itemId)}${many}. ${more > 0 ? `${more} more to go.` : `${left} more to finish ${def.name}.`}`,
      );
    }
  }

  /** A finished bundle: its reward went to the one who handed in the last good (note 108 rule 3). */
  private finished(bundleId: string, paidBefore: boolean): void {
    const g = this.state;
    audio.sfx("bundle.complete");
    const bundle = g.hall.bundles.find((b) => b.id === bundleId)!;
    const paid = !paidBefore && hasFlag(g, GUESTS_PAID);
    // How far the room has come: a finished bundle alone changes nothing to be seen, and felt flat (note 148).
    const here = g.hall.bundles.filter((b) => b.room === bundle.room);
    const left = here.filter((b) => !g.hall.complete(b.id)).length;
    const room =
      left > 0
        ? `${left} more ${left === 1 ? "bundle mends" : "bundles mend"} this room.`
        : "The room is mended!";
    this.say(
      `${bundle.name} is complete! You receive ${rewardText(bundle)}.${left > 0 ? ` ${room}` : ""}${paid ? " The people you have met think the better of you." : ""}`,
    );
    const prize = bundle.reward.item;
    this.party?.();
    this.hideTip();
    this.party = hallParty(
      this,
      {
        title: `${bundle.name} complete!`,
        goods: bundle.items
          .filter((i) => g.hall.have(bundle.id, i.id) > 0)
          .flatMap((i) => slotIcon(i) ?? []),
        reward: {
          icon: prize
            ? iconKey(prize.id)
            : bundle.reward.money
              ? picture(this, "mark-coin")
              : undefined,
          words: `You get ${rewardText(bundle)}`,
        },
        room,
      },
      () => (this.party = undefined),
    );
  }

  private takeHat(bundleId: string, hatId: string): void {
    const g = this.state;
    const r = dispatch(g, {
      kind: "bundle-hat",
      room: this.room,
      bundle: bundleId,
      hat: hatId,
    });
    if (r === "sent") return;
    if (r) return this.say(r);
    this.say(`You take the ${hatById(hatId)?.name ?? hatId}. ${HAT_HOW}`);
  }

  private close(): void {
    // Esc during the celebration ends that first.
    if (this.party) return this.party();
    this.scene.stop();
    // The last good in: still counted as the end being reached (the shrine reads it).
    if (endDue(this.state)) this.state.endSeen = true;
    // The Last Seat plays at once, before anything else opens (note 144). The farm stays paused.
    // A room finished now has its scene on the next visit, not this one.
    if (noteRooms(this.state)) this.registry.set(STORY_VISIT, true);
    const last =
      currentSession() instanceof GuestSession
        ? undefined
        : lastSeatDue(this.state);
    if (last) this.scene.launch("heart-event", { id: last.id });
    else this.scene.resume("farm");
    resumeSave(this.state);
  }
}
