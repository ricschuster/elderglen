import Phaser from "phaser";
import { itemById } from "../core/items";
import type { GameState } from "../core/save";
import { buyRing, RING_GOLD, RING_GOODS, ringProblem } from "../core/stew";
import { footWords, fullPanel } from "./panel";
import { STATE_KEY } from "./state";
import { button, TEXT, INK } from "./ui-kit";

/**
 * Rosmarin's ring shop (note 113): the one ring she sells in ring 1, with its price in gold and goods
 * against what the player has. The farm is paused behind it.
 */
export class RingScene extends Phaser.Scene {
  constructor() {
    super("ring");
  }

  create(): void {
    const g = this.registry.get(STATE_KEY) as GameState;
    fullPanel(this);
    const line = (y: number, text: string, color: string = INK.ink) =>
      this.add
        .text(480, y, text, { ...TEXT.body, color, align: "center" })
        .setOrigin(0.5);
    this.add
      .text(480, 120, "Rosmarin's rings", { ...TEXT.title, color: INK.gold })
      .setOrigin(0.5);
    line(
      170,
      "A beach ring. It grows on your farm and takes you to the shore.",
    );
    line(215, `${RING_GOLD}g (you have ${g.money}g)`);
    RING_GOODS.forEach((r, i) =>
      line(
        245 + i * 30,
        `${r.count} ${itemById(r.item)?.name ?? r.item} (you have ${g.inventory.count(r.item)})`,
      ),
    );
    const why = line(345, ringProblem(g) ?? "", INK.inkSoft);
    const buy = () => {
      if (buyRing(g)) {
        why.setText("She tips a sackful of something into your pocket.");
        this.time.delayedCall(900, () => this.close());
      } else why.setText(ringProblem(g) ?? "");
    };
    button(this, 230, 380, 220, 60, "Buy", buy);
    button(this, 510, 380, 220, 60, "Close", () => this.close(), {
      danger: true,
    });
    line(484, footWords("Enter: buy   Esc: close"), INK.inkSoft);
    this.input.keyboard?.on("keydown-ENTER", buy);
    this.input.keyboard?.on("keydown-ESC", () => this.close());
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
