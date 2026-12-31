import Phaser from "phaser";
import {
  ACHIEVEMENTS,
  buyHat,
  progress,
  type AchievementDef,
  type AchievementKind,
} from "../core/achievements";
import { HAT_HOW } from "../core/hats";
import { playerLook } from "../core/mirror";
import type { MarkName } from "../core/marks";
import type { GameState } from "../core/save";
import { frame, hintLine, LIST_BOTTOM } from "./panel";
import { STATE_KEY } from "./state";
import { CellGrid, detailPanel, DETAIL_W, DETAIL_X } from "./item-grid";
import { linkRow, type LinkRow } from "./link-row";
import { markImage } from "./keyhelp";
import { progressBar } from "./marks";
import { picture } from "./pixel-marks";
import { COLOR, TEXT } from "./ui-kit";
import { itemIcon, type CellLook } from "./ui-items";
import { hatPicture, pictureImage } from "./wear-art";

const TOP = 84;
const COLS = 8;

/** The picture of each kind of goal: a mark, the coin, or an item. */
const GOAL: Record<AchievementKind, { mark?: MarkName; item?: string }> = {
  money: {},
  craft: { item: "workbench" },
  craftAll: { item: "workbench" },
  shipEach: { item: "turnip" },
  shipOne: { item: "turnip" },
  skill: { mark: "skill-farming" },
  house: { mark: "visit" },
  requests: { mark: "pin" },
  fishKinds: { mark: "fish" },
  fishTotal: { mark: "fish" },
  fishAll: { mark: "fish" },
  elderfruitAll: { item: "elderfruit" },
  donate: { item: "geode" },
  donateAll: { item: "geode" },
  summit: { mark: "tick" },
  lampsAll: { item: "lantern-box" },
  lampsClean: { item: "lantern-box" },
};

/**
 * The achievements page and the hatter (notes 38 and 167): a grid of badges, each the hat its
 * goal earns, in colour once earned and a dark shape before, with a coin on the ones the hatter
 * sells now. Secret goals stay hidden. The farm is paused behind it.
 */
export class AchievementsScene extends Phaser.Scene {
  private state!: GameState;
  private grid!: CellGrid;
  private links!: LinkRow;
  private shown: AchievementDef[] = [];
  private detail: { destroy(): void }[] = [];
  private message!: Phaser.GameObjects.Text;
  private money!: Phaser.GameObjects.Text;

  constructor() {
    super("achievements");
  }

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
  }

  create(): void {
    const { message, money } = frame(this, "Achievements", () => this.close());
    this.message = message;
    this.money = money;
    this.detail = [];
    const g = this.state;
    this.shown = ACHIEVEMENTS.filter(
      (a) => !a.secret || g.achievements.has(a.id),
    );
    this.grid = new CellGrid(this, {
      y: TOP,
      cols: COLS,
      bottom: 350,
      cells: () => this.shown.map((a) => this.cell(a)),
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
    this.money.setText(`Money ${this.state.money}g`);
    this.grid.draw();
  }

  private owned(a: AchievementDef): boolean {
    return !!a.hat && this.state.wardrobe.has(a.hat.id);
  }

  /** The hat is for sale: the goal is earned and the hat not yet owned. */
  private onSale(a: AchievementDef): boolean {
    const g = this.state;
    return !!a.hat && g.achievements.has(a.id) && !this.owned(a);
  }

  /** The badge: the goal's hat, or the item picture of a goal that earns none. */
  private badge(
    a: AchievementDef,
    x: number,
    y: number,
    box: number,
  ): Phaser.GameObjects.Image {
    if (!a.hat) return itemIcon(this, x, y, GOAL[a.kind].item!, box)!;
    const { body } = playerLook(this.state, this.state.players.localId);
    const hat = hatPicture(this, a.hat.id, a.hat.color, body);
    return pictureImage(this, x, y, hat, box);
  }

  private cell(a: AchievementDef): CellLook {
    const g = this.state;
    return {
      hidden: !g.achievements.has(a.id) && !this.owned(a),
      art: (x, y) => {
        const image = this.badge(a, x, y, 52);
        let mark: Phaser.GameObjects.GameObject | undefined;
        if (this.onSale(a))
          mark = this.add
            .image(x + 18, y + 18, picture(this, "mark-coin"))
            .setScale(2)
            .setAlpha(g.money < a.hat!.price ? 0.4 : 1);
        else if (this.owned(a))
          mark = markImage(this, x + 18, y + 18, "tick", 32);
        if (mark) image.once("destroy", () => mark.destroy());
        return image;
      },
    };
  }

  /** The goal's picture, in the panel's 64 square at (x, y). */
  private goalArt(a: AchievementDef, x: number, y: number) {
    const { mark, item } = GOAL[a.kind];
    if (mark) return [markImage(this, x + 32, y + 32, mark, 48)];
    if (item) {
      const icon = itemIcon(this, x + 32, y + 32, item, 48);
      if (icon) return [icon];
    }
    return [
      this.add.image(x + 32, y + 32, picture(this, "mark-coin")).setScale(4),
    ];
  }

  private drawDetail(): void {
    for (const o of this.detail) o.destroy();
    this.detail = [];
    const a = this.shown[this.grid.shown];
    if (!a) return;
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
      art: (ax, ay) => this.goalArt(a, ax, ay),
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
    const badge = this.badge(a, mid, TOP + 216, 96);
    if (!earned && !owned)
      badge.setTint(COLOR.ink).setTintMode(Phaser.TintModes.FILL).setAlpha(0.3);
    this.detail.push(badge);
    if (!a.hat) return;
    const name = this.add
      .text(mid, TOP + 274, a.hat.name, TEXT.body)
      .setOrigin(0.5);
    this.detail.push(name);
  }

  /** Buy the hat of the badge the panel shows. */
  private buyShown(): void {
    const a = this.shown[this.grid.shown];
    if (!a?.hat || !this.onSale(a)) return;
    const { id, name } = a.hat;
    // Deferred: the redraw destroys the button that may have called this.
    this.time.delayedCall(0, () => {
      this.message.setText(
        buyHat(this.state, id) ?? `You bought the ${name}. ${HAT_HOW}`,
      );
      this.refresh();
    });
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
