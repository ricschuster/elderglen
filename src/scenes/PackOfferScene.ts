import Phaser from "phaser";
import { audio } from "../audio/engine";
import type { GameState } from "../core/save";
import { keeperShown, shortWords } from "../core/shopkeepers";
import { nextBackpack, upgradeBackpack } from "../core/upgrades";
import { ask } from "./ask";
import { STATE_KEY } from "./state";

/**
 * The offer at the store's pack display (note 146 G10): the next backpack size and its
 * price. One offer, so it is the question box with the store keeper (note 153), not the
 * shop screen. The farm is paused behind it.
 */
export class PackOfferScene extends Phaser.Scene {
  constructor() {
    super("packoffer");
  }

  create(): void {
    const g = this.registry.get(STATE_KEY) as GameState;
    const pack = nextBackpack(g.inventory);
    if (!pack) return this.close();
    const short = shortWords(g, pack.cost);
    const who = keeperShown(g, "store");
    const leave = { text: "Close", run: () => this.close() };
    const offer = `${pack.size} things instead of ${g.inventory.size}. You have ${g.money}g.`;
    ask(this, who, offer, [
      {
        text: `A bigger backpack: ${pack.cost}g${short ? ` (${short})` : ""}`,
        faded: !!short,
        run: () => {
          const bought = upgradeBackpack(g.inventory, g);
          audio.sfx(bought ? "money.buy" : "ui.error");
          ask(
            this,
            who,
            bought
              ? `Your backpack now holds ${pack.size} things.`
              : "Not enough money.",
            [leave],
          );
        },
      },
      leave,
    ]);
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
