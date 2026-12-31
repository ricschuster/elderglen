import Phaser from "phaser";
import { audio } from "../audio/engine";
import type { GameState } from "../core/save";
import { keeperShown, shortWords } from "../core/shopkeepers";
import { nextBackpack, upgradeBackpack } from "../core/upgrades";
import { ask } from "./ask";
import { mark, tipOn } from "./marks";
import { picture } from "./pixel-marks";
import { STATE_KEY } from "./state";
import { COLOR, panel, slot, TEXT } from "./ui-kit";

const COLS = 6;
const STEP = 34;

/**
 * The offer at the store's pack display (note 146 G10): the next backpack size and its
 * price. One offer, so it is the question box with the store keeper (note 153), not the
 * shop screen. The farm is paused behind it.
 */
export class PackOfferScene extends Phaser.Scene {
  private shown: { destroy(): void }[] = [];

  constructor() {
    super("packoffer");
  }

  create(): void {
    this.shown = [];
    const g = this.registry.get(STATE_KEY) as GameState;
    const pack = nextBackpack(g.inventory);
    if (!pack) return this.close();
    const short = shortWords(g, pack.cost);
    const who = keeperShown(g, "store");
    const leave = { text: "Close", run: () => this.close() };
    const had = g.inventory.size;
    const offer = `A bigger backpack? You have ${g.money}g.`;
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
          this.picture(had, pack.size, bought ? undefined : pack.cost);
        },
      },
      leave,
    ]);
    this.picture(had, pack.size, pack.cost);
  }

  /** The two backpacks as blocks of slots, an arrow and the price. Without a price it is bought. */
  private picture(had: number, size: number, cost: number | undefined): void {
    for (const o of this.shown) o.destroy();
    const before = this.children.length;
    panel(this, 180, 36, 600, 252);
    const block = (n: number, x: number, old: number, words: string) => {
      const rows = Math.ceil(n / COLS);
      const top = 162 - (rows * STEP - 2) / 2;
      for (let i = 0; i < n; i++)
        slot(
          this,
          x + (i % COLS) * STEP,
          top + Math.floor(i / COLS) * STEP,
          i < old ? "empty" : "hover",
          2,
        ).hit.removeInteractive();
      const over = this.add.zone(x, top, COLS * STEP, rows * STEP).setOrigin(0);
      tipOn(over, words);
    };
    block(had, 214, had, `Your backpack: ${had} things`);
    block(size, 544, had, `The bigger one: ${size} things`);
    this.add.rectangle(466, 138, 44, 12, COLOR.ink);
    this.add.triangle(500, 138, 0, 0, 0, 36, 24, 18, COLOR.ink);
    if (cost === undefined) mark(this, 464, 172, "tick", "Bought");
    else {
      this.add.image(450, 188, picture(this, "mark-coin")).setScale(2);
      this.add.text(468, 187, String(cost), TEXT.body).setOrigin(0, 0.5);
    }
    this.shown = this.children.list.slice(before);
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
