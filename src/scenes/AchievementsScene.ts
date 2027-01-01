import Phaser from "phaser";
import {
  ACHIEVEMENTS,
  GOAL_PICTURE,
  hatsOnSale,
  lostHats,
  progress,
  type AchievementDef,
  type AchievementKind,
} from "../core/achievements";
import { HAT_HOW, hatById } from "../core/hats";
import { dispatch, followGuest } from "./guestlive";
import { playerLook } from "../core/mirror";
import type { GameState } from "../core/save";
import { frame, hintLine, LIST_BOTTOM } from "./panel";
import { STATE_KEY } from "./state";
import { CellGrid, detailPanel, DETAIL_W, DETAIL_X } from "./item-grid";
import { linkRow, type LinkRow } from "./link-row";
import { Purse } from "./purse";
import { markImage } from "./keyhelp";
import { progressBar } from "./marks";
import { picture } from "./pixel-marks";
import { COLOR, TEXT } from "./ui-kit";
import { itemIcon, type CellLook } from "./ui-items";
import { hatPicture, pictureImage } from "./wear-art";

type LostHat = ReturnType<typeof lostHats>[number];

const TOP = 84;
const COLS = 8;

/** The small number that tells apart the goals sharing a picture; none for a goal alone on its picture. */
const NUMBERED: Partial<Record<AchievementKind, "number" | "all">> = {
  money: "number",
  craft: "number",
  craftAll: "all",
  shipEach: "number",
  shipOne: "number",
  house: "number",
  requests: "number",
  fishKinds: "number",
  fishTotal: "number",
  fishAll: "all",
  donate: "number",
  donateAll: "all",
};

const short = (n: number): string =>
  n >= 1_000_000 ? `${n / 1_000_000}M` : n >= 1000 ? `${n / 1000}k` : String(n);

function cellNumber(a: AchievementDef): string {
  const how = NUMBERED[a.kind];
  return how === "number" ? short(a.threshold) : how === "all" ? "all" : "";
}

/**
 * The achievements page and the hatter (notes 38 and 167): a grid of badges, each the picture of
 * its goal, faded until earned, with a tick once the hat is bought and a coin while the hatter
 * sells it. The hat stands in the panel. Secret goals stay hidden. The farm is paused behind it.
 */
export class AchievementsScene extends Phaser.Scene {
  private state!: GameState;
  private grid!: CellGrid;
  private links!: LinkRow;
  private shown: AchievementDef[] = [];
  private detail: { destroy(): void }[] = [];
  private message!: Phaser.GameObjects.Text;
  private purse!: Purse;

  constructor() {
    super("achievements");
  }

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
  }

  create(): void {
    const { message } = frame(this, "Achievements", () => this.close());
    this.message = message;
    this.purse = new Purse(this, 712, 34, 196, 48);
    this.detail = [];
    const g = this.state;
    this.shown = ACHIEVEMENTS.filter(
      (a) => !a.secret || g.achievements.has(a.id),
    );
    this.grid = new CellGrid(this, {
      y: TOP,
      cols: COLS,
      bottom: 350,
      cells: () => [
        ...this.shown.map((a) => this.cell(a)),
        ...lostHats(g).map((h) => this.lostCell(h)),
      ],
      onShow: () => this.drawDetail(),
    });
    const earned = this.shown.filter((a) => g.achievements.has(a.id)).length;
    progressBar(this, 44, 360, 340, earned, this.shown.length, {
      label: `${earned} of ${this.shown.length} earned`,
    });
    this.links = linkRow(this, 44, 394, 512, [
      {
        text: "Collections and the completion total",
        run: () => {
          this.scene.stop();
          this.scene.launch("collections");
        },
      },
    ]);
    hintLine(this, "Arrows: move   Enter: buy   Esc: close");
    const kb = this.input.keyboard;
    kb?.on("keydown-LEFT", () => this.step(-1, 0));
    kb?.on("keydown-RIGHT", () => this.step(1, 0));
    kb?.on("keydown-UP", () => this.step(0, -1));
    kb?.on("keydown-DOWN", () => this.step(0, 1));
    kb?.on("keydown-ENTER", () =>
      this.links.active ? this.links.press() : this.buyShown(),
    );
    followGuest(
      this,
      () => this.refresh(),
      (text) => this.message.setText(text),
    );
    this.refresh();
  }

  private step(dx: number, dy: number): void {
    if (this.links.active) {
      if (dy < 0) this.links.leave();
      return;
    }
    const row = Math.floor(this.grid.cursor / COLS);
    this.grid.move(dx, dy);
    if (dy > 0 && Math.floor(this.grid.cursor / COLS) === row)
      this.links.enter();
  }

  private refresh(): void {
    this.purse.set(this.state.money);
    this.grid.draw();
  }

  private owned(a: AchievementDef): boolean {
    return !!a.hat && this.state.wardrobe.has(a.hat.id);
  }

  /** The hat is for sale: the goal is earned and the hat not had yet, or lost. */
  private onSale(a: AchievementDef): boolean {
    return !!a.hat && hatsOnSale(this.state).some((s) => s.id === a.id);
  }

  /** The hat the goal earns, in a square of `box`. */
  private hat(
    hat: { id: string; color: string },
    x: number,
    y: number,
    box: number,
  ): Phaser.GameObjects.Image {
    const { body } = playerLook(this.state, this.state.players.localId);
    const art = hatPicture(this, hat.id, hat.color, body);
    return pictureImage(this, x, y, art, box);
  }

  private cell(a: AchievementDef): CellLook {
    const g = this.state;
    return {
      art: (x, y) => {
        const number = cellNumber(a);
        // A number stands under the picture, which moves up to make room.
        const image = this.goalImage(a, x, number ? y - 6 : y, 32);
        if (!g.achievements.has(a.id) && !this.owned(a)) image.setAlpha(0.5);
        const extra: Phaser.GameObjects.GameObject[] = [];
        if (number)
          extra.push(
            this.add
              .text(x, y + 18, number, TEXT.number)
              .setOrigin(0.5)
              .setDepth(1),
          );
        if (this.onSale(a))
          extra.push(
            this.add
              .image(x + 22, y - 22, picture(this, "mark-coin"))
              .setScale(2)
              .setDepth(1)
              .setAlpha(g.money < a.hat!.price ? 0.4 : 1),
          );
        else if (this.owned(a))
          extra.push(markImage(this, x + 22, y - 22, "tick", 32).setDepth(1));
        image.once("destroy", () => extra.forEach((o) => o.destroy()));
        return image;
      },
    };
  }

  /** A lost hat that no goal earns, after the badges: Cordelia sells it again (note 169, ruling 7). */
  private lostCell(h: LostHat): CellLook {
    return {
      art: (x, y) => {
        const image = this.hat(hatById(h.id)!, x, y, 32);
        const coin = this.add
          .image(x + 22, y - 22, picture(this, "mark-coin"))
          .setScale(2)
          .setDepth(1)
          .setAlpha(this.state.money < h.price ? 0.4 : 1);
        image.once("destroy", () => coin.destroy());
        return image;
      },
    };
  }

  private drawLost(h: LostHat): void {
    const mid = DETAIL_X + DETAIL_W / 2;
    this.detail = detailPanel(this, TOP, LIST_BOTTOM, {
      title: h.name,
      about: "Lost. Cordelia has another.",
      art: (ax, ay) => [this.hat(hatById(h.id)!, ax + 32, ay + 32, 48)],
      button: {
        text: `Buy  ${h.price}g`,
        enabled: this.state.money >= h.price,
        run: () => this.buyShown(),
      },
    });
    this.detail.push(this.hat(hatById(h.id)!, mid, TOP + 216, 96));
  }

  /** The goal's picture: a mark, an item, or the coin. */
  private goalImage(
    a: AchievementDef,
    x: number,
    y: number,
    size: 32 | 48,
  ): Phaser.GameObjects.Image {
    const { mark, item } = GOAL_PICTURE[a.kind];
    // The sheet holds every one of these marks, so no stand in box comes back.
    if (mark)
      return markImage(this, x, y, mark, size) as Phaser.GameObjects.Image;
    const icon = item ? itemIcon(this, x, y, item, size) : undefined;
    return (
      icon ??
      this.add
        .image(x, y, picture(this, "mark-coin"))
        .setScale(size === 48 ? 4 : 2)
    );
  }

  private drawDetail(): void {
    for (const o of this.detail) o.destroy();
    this.detail = [];
    const a = this.shown[this.grid.shown];
    if (!a) {
      const lost = lostHats(this.state)[this.grid.shown - this.shown.length];
      if (lost) this.drawLost(lost);
      return;
    }
    const g = this.state;
    const earned = g.achievements.has(a.id);
    const owned = this.owned(a);
    const buy = this.onSale(a);
    const { value, max } = progress(g, a);
    const x = DETAIL_X + 16;
    const mid = DETAIL_X + DETAIL_W / 2;
    this.detail = detailPanel(this, TOP, LIST_BOTTOM, {
      title: a.name,
      about: a.goal,
      art: (ax, ay) => [this.goalImage(a, ax + 32, ay + 32, 48)],
      ...(a.hat
        ? {
            button: {
              text: owned ? "Bought" : `Buy  ${a.hat.price}g`,
              enabled: buy && g.money >= a.hat.price,
              run: () => this.buyShown(),
            },
          }
        : {}),
    });
    const at = earned ? max : value;
    this.detail.push(
      progressBar(this, x, TOP + 130, DETAIL_W - 32, at, max),
      this.add
        .text(mid, TOP + 164, `${at} / ${max}`, TEXT.small)
        .setOrigin(0.5),
    );
    if (!a.hat) return;
    const hat = this.hat(a.hat, mid, TOP + 216, 96);
    if (!earned && !owned)
      hat.setTint(COLOR.ink).setTintMode(Phaser.TintModes.FILL).setAlpha(0.3);
    this.detail.push(hat);
    const name = this.add
      .text(mid, TOP + 274, a.hat.name, TEXT.body)
      .setOrigin(0.5);
    this.detail.push(name);
  }

  /** Buy the hat the panel shows; a guest asks the host. */
  private buyShown(): void {
    const at = this.grid.shown;
    const a = this.shown[at];
    const hat = a
      ? this.onSale(a)
        ? a.hat
        : undefined
      : lostHats(this.state)[at - this.shown.length];
    if (!hat) return;
    const { id, name } = hat;
    // Deferred: the redraw destroys the button that may have called this.
    this.time.delayedCall(0, () => {
      const why = dispatch(this.state, { kind: "hat-buy", hat: id });
      if (why !== "sent")
        this.message.setText(why ?? `You bought the ${name}. ${HAT_HOW}`);
      this.refresh();
    });
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
