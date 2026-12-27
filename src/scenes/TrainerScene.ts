import Phaser from "phaser";
import {
  SHOP_RINGS,
  STARTERS,
  buyBack,
  buyRing,
  recoveryFee,
  ringLocked,
  takeKept,
  takeStarter,
} from "../core/combat";
import { itemById } from "../core/items";
import type { GameState } from "../core/save";
import { frame, Menu, type Row } from "./panel";
import { STATE_KEY } from "./state";
import type { FarmScene } from "./FarmScene";
import { TEXT, INK } from "./ui-kit";

/** What each family feels like, in the trainer's placeholder words (note 22). */
const FAMILY_TALK = {
  blade: "A quick short arc. Good for everything.",
  club: "Slow and wide. It hits several at once.",
  sling: "Pebbles, soft and from afar.",
} as const;

/**
 * The trainer at the mine entrance (note 22): a human woman who hands over the
 * first weapon free and teaches the three families on request. Her name and
 * voice wait for the cast and dialogue notes. The farm is paused behind it.
 */
export class TrainerScene extends Phaser.Scene {
  private state!: GameState;
  private menu!: Menu;
  private message!: Phaser.GameObjects.Text;

  constructor() {
    super("trainer");
  }

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
  }

  create(): void {
    const { message } = frame(this, "The trainer", () => this.close());
    this.message = message;
    this.add
      .text(
        48,
        80,
        "Fighting is a choice here. Nobody has to. If you want a weapon, ask.\nThe dummy by the wall never hits back.",
        { ...TEXT.body, color: INK.ink, wordWrap: { width: 760 } },
      )
      .setOrigin(0);
    this.menu = new Menu(this, {
      x: 24,
      y: 134,
      w: 600,
      title: "A weapon to start with, free, and lost things",
      buttonsOnly: true,
    });
    const kb = this.input.keyboard;
    kb?.on("keydown-UP", () => this.menu.move(-1));
    kb?.on("keydown-DOWN", () => this.menu.move(1));
    kb?.on("keydown-ENTER", () => this.menu.press(0));
    this.menu.setFocus(true);
    this.refresh();
  }

  private refresh(): void {
    const g = this.state;
    const rows: Row[] = STARTERS.map((w) => ({
      label: w.name,
      detail: `${FAMILY_TALK[w.family]}  damage ${w.damage}`,
      dim: g.inventory.count(w.id) > 0,
      buttons: [
        {
          text: "Take",
          run: () => {
            const minded = g.combat.kept.length;
            const problem = takeStarter(g, w.id);
            const left = g.combat.kept[minded];
            // It went to the second row unseen, with the hoe still in hand (note 148, player m9).
            if (!problem) (this.scene.get("farm") as FarmScene).holdItem(w.id);
            this.message.setText(
              problem ??
                `You hold the ${w.name.toLowerCase()} in your hand.${
                  left
                    ? ` Your backpack was full: Maren keeps your ${itemById(left.id)?.name ?? left.id} for you.`
                    : ""
                }`,
            );
            this.refresh();
          },
        },
      ],
    }));
    const found: Row[] = g.combat.counter.map((l, i) => {
      const fee = recoveryFee(l);
      return {
        label: `${l.count} ${itemById(l.id)?.name ?? l.id}`,
        detail: `${fee}g. Buy one back and the rest stay lost.`,
        dim: g.money < fee,
        buttons: [
          {
            text: "Buy back",
            run: () => {
              const problem = buyBack(g, i);
              this.message.setText(
                problem ?? "She slides it across the counter.",
              );
              this.refresh();
            },
          },
        ],
      };
    });
    const kept: Row[] = g.combat.kept.map((l, i) => ({
      label: `${l.count} ${itemById(l.id)?.name ?? l.id}`,
      detail: "Yours. She keeps it for you.",
      dim: g.inventory.room(l.id) < l.count,
      buttons: [
        {
          text: "Take",
          run: () => {
            this.message.setText(takeKept(g, i) ?? "You have it back.");
            this.refresh();
          },
        },
      ],
    }));
    const rings: Row[] = SHOP_RINGS.map((r) => {
      const locked = ringLocked(g, r);
      return {
        label: r.name,
        detail: locked ?? `${r.shop?.price}g, defense ${r.defense ?? 0}`,
        dim: !!locked || g.money < (r.shop?.price ?? 0),
        buttons: [
          {
            text: "Buy",
            run: () => {
              this.message.setText(
                buyRing(g, r.id) ?? `You take the ${r.name.toLowerCase()}.`,
              );
              this.refresh();
            },
          },
        ],
      };
    });
    this.menu.setRows([...rows, ...kept, ...rings, ...found]);
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
