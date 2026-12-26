import { dateOf } from "../core/calendar";
import type { Tile } from "../core/festivalroutes";
import { drawPiece } from "./art-scenery";
import type { FarmScene } from "./FarmScene";
import { TEXT } from "./ui-kit";

// The Seedswap hunt on the screen, alone and with other players.

/** Lays out the hunt's packets that are left as pictures, and takes up the ones that are gone. */
export function drawPackets(farm: FarmScene, left: readonly Tile[]): void {
  const drawn = (farm.huntPackets ??= new Map());
  const keys = new Set(left.map(String));
  for (const [key, images] of drawn)
    if (!keys.has(key)) {
      for (const o of images) o.destroy();
      drawn.delete(key);
    }
  const { season } = dateOf(farm.state.day.clock.day);
  for (const [x, y] of left) {
    const key = `${x},${y}`;
    if (drawn.has(key)) continue;
    const images = drawPiece(farm, { x, y, art: "seed-packet" }, season);
    farm.uiCamera.ignore(images);
    drawn.set(key, images);
  }
}

/** The hunt's clock line at the top of the screen. */
export function huntClock(farm: FarmScene, line: string): void {
  if (!farm.huntText) {
    const { width } = farm.scale.gameSize;
    farm.huntText = farm.add
      .text(width / 2, 48, "", { ...TEXT.body, color: "#ffffff" })
      .setOrigin(0.5, 0)
      .setScrollFactor(0)
      .setDepth(2000);
    farm.cameras.main.ignore(farm.huntText);
  }
  farm.huntText.setText(line);
}

/** Takes the hunt's packets and clock off the screen. */
export function clearHunt(farm: FarmScene): void {
  if (farm.huntPackets) drawPackets(farm, []);
  farm.huntText?.destroy();
  farm.huntPackets = farm.huntText = undefined;
}
