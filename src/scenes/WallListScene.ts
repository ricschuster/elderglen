import { HAT_HOW, hatById } from "../core/hats";
import Phaser from "phaser";
import { itemById } from "../core/items";
import { WALKERS } from "../core/creature-pose";
import { rewardShop, wallList, type SlayerReward } from "../core/slayerlist";
import type { Intent } from "../core/protocol";
import type { GameState } from "../core/save";
import { frame, Menu, type Row } from "./panel";
import { closeWhenDone, dispatch, followGuest } from "./guestlive";
import { STATE_KEY } from "./state";
import { hatCell, playerBody } from "./art-body";
import { creatureTexture } from "./art-creatures";
import { fitIcon } from "./icon-fit";
import { mark, progressBar, tipOn } from "./marks";
import { Purse } from "./purse";
import { COLOR, TEXT } from "./ui-kit";
import { itemIcon } from "./ui-items";

const STATE_WORDS = {
  progress: "In progress",
  ready: "Ready to claim",
  claimed: "Claimed",
} as const;

const ROW_H = 58;

/**
 * Maren's slayer wall list in the mine hall (note 22): twelve goals with the kills
 * so far, the reward and its state, and a second page that sells a met goal's
 * reward again. The farm is paused behind it.
 */
export class WallListScene extends Phaser.Scene {
  private state!: GameState;
  private menu!: Menu;
  private message!: Phaser.GameObjects.Text;
  private purse!: Purse;
  private page: "list" | "shop" = "list";

  constructor() {
    super("walllist");
  }

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.page = "list";
  }

  create(): void {
    const { message } = frame(this, "The wall list", () => this.close());
    this.message = message;
    this.purse = new Purse(this, 712, 32, 196, 48);
    this.menu = new Menu(this, {
      x: 44,
      y: 82,
      w: 872,
      title: "Slayer goals",
      buttonsOnly: true,
      rowH: ROW_H,
    });
    const kb = this.input.keyboard;
    kb?.on("keydown-UP", () => this.menu.move(-1));
    kb?.on("keydown-DOWN", () => this.menu.move(1));
    kb?.on("keydown-ENTER", () => this.menu.press(0));
    this.menu.setFocus(true);
    // A guest's claims and buys go to the host, which judges them against their own kills and purse
    // (note 109); the list redraws when its answer reaches their copy.
    followGuest(
      this,
      () => this.refresh(),
      (text) => this.message.setText(text),
    );
    closeWhenDone(this);
    this.refresh();
  }

  /** Send a claim or a buy through the dispatcher; `done` is the line when it worked (a guest's answer comes later). */
  private act(intent: Intent, done: string): void {
    const why = dispatch(this.state, intent);
    if (why !== "sent") this.message.setText(why ?? done);
    this.refresh();
  }

  private refresh(): void {
    const g = this.state;
    this.purse.set(g.money);
    const switchRow: Row = {
      label:
        this.page === "list" ? "Maren's reward shop" : "Back to the wall list",
      detail:
        this.page === "list"
          ? "A reward you have earned can be bought again here."
          : "Goals, kills and rewards",
      buttons: [
        {
          text: this.page === "list" ? "Shop" : "List",
          run: () => {
            this.page = this.page === "list" ? "shop" : "list";
            this.refresh();
          },
        },
      ],
    };
    const rows = this.page === "list" ? this.listRows() : this.shopRows();
    this.menu.setRows([switchRow, ...rows]);
  }

  private listRows(): Row[] {
    const g = this.state;
    const none = g.combat.noCreatures
      ? " (creatures are off, so none can be met)"
      : "";
    return wallList(g).map(({ goal, reward, state, kills }) => {
      const kind = goal.kinds[0]!;
      const count = Math.min(kills, goal.goal);
      const words = `${reward ? `${reward.count > 1 ? `${reward.count} ` : ""}${reward.name}` : "?"}. ${STATE_WORDS[state]}${state === "progress" ? none : ""}`;
      return {
        label: goal.name,
        art: (x, y) => [this.creature(x + 20, y + 22, kind, kills > 0)],
        draw: (x, y, w, h, on) => {
          const mid = y + h / 2;
          const bar = progressBar(
            this,
            x + 330,
            mid - 12,
            220,
            count,
            goal.goal,
            {
              label: true,
              h: 24,
            },
          );
          const out: { destroy(): void }[] = [...bar.objects];
          if (reward) {
            const picture = this.reward(x + 680, mid, reward);
            if (picture) {
              const tip = tipOn(picture, words);
              if (on) tip.focus(true);
              out.push(picture);
              if (reward.count > 1)
                out.push(
                  this.add
                    .text(x + 700, mid + 4, String(reward.count), TEXT.number)
                    .setOrigin(0, 0.5),
                );
            }
          }
          if (state !== "progress")
            out.push(
              ...mark(
                this,
                // Beside the Claim button, or in its place once claimed.
                state === "claimed" ? x + w - 60 : x + 730,
                mid - 16,
                "tick",
                STATE_WORDS[state],
              ).objects,
            );
          return out;
        },
        buttons:
          state === "ready"
            ? [
                {
                  text: "Claim",
                  run: () => {
                    this.act(
                      { kind: "slayer-claim", goal: goal.id },
                      `Maren hands you ${reward?.name.toLowerCase() ?? "the reward"}.${reward?.kind === "hat" ? ` ${HAT_HOW}` : ""}`,
                    );
                  },
                },
              ]
            : [],
      };
    });
  }

  private shopRows(): Row[] {
    const g = this.state;
    const sold = rewardShop(g);
    if (sold.length === 0)
      return [
        {
          label: "Nothing to sell yet",
          detail: "Meet a goal and its reward is sold here.",
          dim: true,
          buttons: [],
        },
      ];
    return sold.map((r) => ({
      label: r.name,
      art: (x, y) => {
        const picture = this.reward(x + 20, y + 22, r);
        return picture ? [picture] : [];
      },
      price: [{ text: String(r.price), icon: "mark-coin" }],
      dim: g.money < (r.price ?? 0),
      buttons: [
        {
          text: "Buy",
          run: () => {
            this.act(
              { kind: "slayer-buy", item: r.id },
              `Maren hands you the ${(itemById(r.id)?.name ?? r.name).toLowerCase()}.${r.kind === "hat" ? ` ${HAT_HOW}` : ""}`,
            );
          },
        },
      ],
    }));
  }

  /** The creature of a goal, dark if the player has never beaten one. */
  private creature(
    x: number,
    y: number,
    kind: string,
    met: boolean,
  ): Phaser.GameObjects.Image {
    const pose = WALKERS.has(kind) ? "down-0" : "loop-0";
    const key = creatureTexture(this, kind, pose);
    const image = fitIcon(this.add.image(x, y, key), key, 40);
    if (!met)
      image.setTint(COLOR.ink).setTintMode(Phaser.TintModes.FILL).setAlpha(0.6);
    return image;
  }

  /** A reward's picture, centred on (x, y): a ring or item icon, or the hat itself. */
  private reward(
    x: number,
    y: number,
    reward: SlayerReward,
  ): Phaser.GameObjects.Image | undefined {
    if (reward.kind !== "hat") return itemIcon(this, x, y, reward.id, 32);
    const hat = hatById(reward.id);
    if (!hat) return undefined;
    const cell = hatCell("down", 0, playerBody());
    return this.add
      .image(x, y + 18, cell.key)
      .setScale(2)
      .setTint(Number.parseInt(hat.color.slice(1), 16));
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
