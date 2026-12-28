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
} from "../core/bundles";
import { splitQuality } from "../core/quality";
import { hatById } from "../core/hats";
import { itemById } from "../core/items";
import { CATEGORY_NAMES, type ArtisanCategory } from "../core/artisan";
import type { GameState } from "../core/save";
import { GUESTS_PAID } from "../core/roomrewards";
import { hasFlag } from "../core/worldflags";
import { closeWhenDone, dispatch, followGuest } from "./guestlive";
import { endDue } from "../core/sleep";
import { resumeSave } from "./storage";
import { lastSeatDue, noteRooms, STORY_VISIT } from "../core/storyscenes";
import { currentSession, GuestSession } from "../net/session";
import { frame, Menu, TOUCH_ROW_H, type Row, hintLine } from "./panel";
import { STATE_KEY } from "./state";
import { TEXT, INK } from "./ui-kit";

const name = (id: string) =>
  itemById(id)?.name ?? CATEGORY_NAMES[id as ArtisanCategory] ?? id;

/**
 * One hall room's hand-in panel, drawn over the hall map and opened from the
 * room's scroll. Pick a bundle on the left to see what it needs, then give it
 * things from the backpack, one at a time. A room that is not ready (locked,
 * or with no bundles yet) shows why instead.
 */
export class HallScene extends Phaser.Scene {
  private state!: GameState;
  private bundleMenu!: Menu;
  private packMenu!: Menu;
  private detail!: Phaser.GameObjects.Text;
  /** A long bundle's items stand in two columns, so the text ends above the backpack list. */
  private goods!: [Phaser.GameObjects.Text, Phaser.GameObjects.Text];
  private reward!: Phaser.GameObjects.Text;
  private money!: Phaser.GameObjects.Text;
  private message!: Phaser.GameObjects.Text;
  private column: 0 | 1 = 0;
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
  }

  create(): void {
    const { money, message } = frame(
      this,
      HALL_ROOMS.find((r) => r.id === this.room)?.name ?? "Village hall",
      () => this.close(),
    );
    // The bundle's text takes the right half, so the money stands over the left one.
    this.money = money.setPosition(424, 48).setOrigin(1, 0);
    this.message = message;
    hintLine(
      this,
      "Arrows: move   Enter: hand in   Left/Right: switch list   Esc: close",
    );
    this.bundleMenu = new Menu(this, {
      x: 24,
      y: 64,
      w: 400,
      title: "Bundles",
      // The Larder has six.
      visible: 6,
      rowH: TOUCH_ROW_H,
      onCursor: () => this.refresh(),
    });
    const text = (x: number) =>
      this.add.text(x, 44, "", {
        ...TEXT.body,
        color: INK.ink,
        wordWrap: { width: 464 },
      });
    this.detail = text(450);
    this.goods = [text(450), text(686)];
    this.reward = text(450);
    this.packMenu = new Menu(this, {
      x: 450,
      y: 258,
      w: 486,
      title: "Your backpack",
      visible: 3,
      rowH: TOUCH_ROW_H,
    });
    const kb = this.input.keyboard;
    kb?.on("keydown-UP", () => this.active.move(-1));
    kb?.on("keydown-DOWN", () => this.active.move(1));
    kb?.on("keydown-LEFT", () => this.focus(0));
    kb?.on("keydown-RIGHT", () => this.focus(1));
    // Enter on a bundle goes over to the backpack: it did nothing, and a player left thinking the good was given.
    kb?.on("keydown-ENTER", () =>
      this.column === 0 ? this.focus(1) : this.active.press(0),
    );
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
    if (hall.roomStatus(this.room) === "ready" && first >= 0) this.focus(1);
  }

  private get active(): Menu {
    return this.column === 0 ? this.bundleMenu : this.packMenu;
  }

  private focus(column: 0 | 1): void {
    this.column = column;
    this.bundleMenu.setFocus(column === 0);
    this.packMenu.setFocus(column === 1);
    this.refresh();
  }

  private say(text: string): void {
    this.message.setText(text);
    this.refresh();
  }

  private refresh(): void {
    const g = this.state;
    const { hall } = g;
    const w = this.watch;
    if (w && hall.complete(w.bundle)) {
      this.watch = undefined;
      return this.finished(w.bundle, w.paid);
    }
    this.money.setText(`Money ${g.money}g`);

    const status = hall.roomStatus(this.room);
    const bundles: BundleDef[] =
      status === "ready" || status === "done" ? hall.bundlesIn(this.room) : [];
    if (bundles.length === 0) return this.notReady(status);
    this.bundleMenu.setRows(
      bundles.map((b) => ({
        label: b.name,
        detail: hall.complete(b.id)
          ? "Done"
          : `${hall.handedIn(b.id).length} of ${b.required}`,
        buttons: [],
      })),
    );
    const bundle = bundles[this.bundleMenu.cursor];
    if (!bundle) return;

    const given = hall.handedIn(bundle.id);
    this.detail.setText([
      `${bundle.name}: ${hall.complete(bundle.id) ? "done" : bundle.required < bundle.items.length ? `any ${bundle.required} of ${bundle.items.length}` : `all ${bundle.required}`}`,
      bundle.hint,
    ]);
    this.layGoods(
      bundle.items.map(
        (i) =>
          `${given.includes(i.id) ? "[x]" : "[ ]"} ${i.name ?? name(i.id)}${i.minQuality === "normal" ? "" : ` (${i.minQuality} or better)`}${i.count > 1 ? ` ${hall.have(bundle.id, i.id)}/${i.count}` : ""}`,
      ),
      `Reward: ${rewardText(bundle)}`,
    );

    const hats = bundle.reward.hats;
    if (hats && hall.complete(bundle.id)) {
      const left = hall.hatPicksLeft(bundle.id, g.wardrobe);
      this.packMenu.setRows(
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
      return;
    }

    const ids: string[] = [];
    for (let i = 0; i < g.inventory.size; i++) {
      const slot = g.inventory.slot(i);
      if (slot && !isToolId(slot.id) && !ids.includes(slot.id))
        ids.push(slot.id);
    }
    // Only goods this bundle takes have the button, and they come first (note 148).
    const takes = (id: string) => !g.hall.problem(g.inventory, bundle.id, id);
    ids.sort((a, b) => Number(takes(b)) - Number(takes(a)));
    const rows: Row[] = ids.map((id) => ({
      label: `${name(id)}  x${g.inventory.count(id)}`,
      ...(takes(id)
        ? {
            buttons: [{ text: "Hand in", run: () => this.give(bundle.id, id) }],
          }
        : { detail: "Not for this one", dim: true, buttons: [] }),
    }));
    this.packMenu.setRows(
      rows.length > 0
        ? rows
        : [{ label: "Your backpack is empty.", dim: true, buttons: [] }],
    );
  }

  /** The goods under the hint, in two columns when there are many, then the reward. */
  private layGoods(lines: string[], reward: string): void {
    const [left, right] = this.goods;
    const half = lines.length > 5 ? Math.ceil(lines.length / 2) : lines.length;
    const y = this.detail.y + this.detail.height;
    left.setText(lines.slice(0, half)).setY(y);
    right.setText(lines.slice(half)).setY(y);
    this.reward.setText(reward).setY(lines.length > 0 ? y + left.height : y);
  }

  /** Say why a room cannot take hand-ins yet. */
  private notReady(status: string): void {
    const left = this.state.hall.gateRemaining(this.room);
    this.bundleMenu.setRows([]);
    this.packMenu.setRows([]);
    this.layGoods([], "");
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
        ? ` ${left} more ${left === 1 ? "bundle mends" : "bundles mend"} this room.`
        : "";
    this.say(
      `${bundle.name} is complete! You receive ${rewardText(bundle)}.${room}${paid ? " The people you have met think the better of you." : ""}`,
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
    this.say(`You take the ${hatById(hatId)?.name ?? hatId}.`);
  }

  private close(): void {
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
