import type Phaser from "phaser";
import { counterName, type CounterEntry } from "../core/festivals";
import { hatById } from "../core/hats";
import type { GameState } from "../core/save";
import { bodyFrame } from "../core/body";
import { hatCell, playerBody } from "./art-body";
import type { CounterRow } from "./CounterScene";

/**
 * How a market or festival counter's line looks on the shop screen (note 153): its item with how
 * many the player has, or the hat itself.
 */
export function entryLook(
  scene: Phaser.Scene,
  g: GameState,
  e: CounterEntry,
): Pick<CounterRow, "item" | "have" | "art"> & { about: string } {
  if (e.item)
    return { item: e.item, have: g.inventory.count(e.item), about: "" };
  const hat = e.hat ? hatById(e.hat) : undefined;
  if (!hat) return { about: counterName(e) };
  return {
    about: `${hat.name}: a hat to wear.`,
    art: (x, y) => {
      const f = bodyFrame("down", false, 0, false);
      const cell = hatCell(f.dir, 0, playerBody());
      return [
        scene.add
          .image(x + 20, y + 36, cell.key)
          .setScale(2)
          .setTint(Number.parseInt(hat.color.slice(1), 16)),
      ];
    },
  };
}
