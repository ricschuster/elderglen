import type Phaser from "phaser";
import { respawnAreaForage } from "../core/areas";
import { dateOf } from "../core/calendar";
import { farmMapOf } from "../core/farmtypes";
import { resumeAt } from "../core/house";
import type { GameState } from "../core/save";
import { coverStep } from "../core/titleview";
import { MENU_H, MENU_W } from "../core/view";
import { useSlot } from "./storage";
import { STATE_KEY } from "./state";

/** The painted valley and the game's name (`art/title/`). */
const VALLEY_KEY = "title-valley";
const NAME_KEY = "title-name";

/**
 * The painted valley behind a screen of the title flow. It covers the window at
 * whole pixel steps, in the very place the loading view had it, whatever the
 * menu box's own size is.
 */
export function titleBackdrop(scene: Phaser.Scene): Phaser.GameObjects.Image {
  const picture = scene.add.image(MENU_W / 2, MENU_H / 2, VALLEY_KEY);
  const fit = () => {
    const { width, height } = scene.scale.gameSize;
    picture.setScale(coverStep(width, height) / scene.cameras.main.zoom);
  };
  scene.events.on("prerender", fit);
  scene.events.once("shutdown", () => scene.events.off("prerender", fit));
  return picture;
}

/** The game's name, where the loading view has it. */
export function titleName(scene: Phaser.Scene): Phaser.GameObjects.Image {
  return scene.add
    .image(MENU_W / 2, MENU_H / 2 - 246, NAME_KEY)
    .setOrigin(0.5, 0)
    .setScale(2);
}

/** Go on with the save in `slot`. */
export function playSlot(
  scene: Phaser.Scene,
  slot: number,
  state: GameState,
): void {
  useSlot(slot);
  beginGame(scene, state);
}

/** Start the farm on `state`, where that save left off. */
export function beginGame(scene: Phaser.Scene, state: GameState): void {
  // A save holds the day's forage; roll only when it is missing (older saves).
  if (!state.forage.loaded)
    state.forage.respawn(
      dateOf(state.day.clock.day).season,
      farmMapOf(state).forageSpots,
      Math.random,
    );
  respawnAreaForage(state, Math.random, true);
  scene.registry.set(STATE_KEY, state);
  scene.scene.start("farm", resumeAt(state));
}
