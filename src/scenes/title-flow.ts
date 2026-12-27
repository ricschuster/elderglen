import type Phaser from "phaser";
import { respawnAreaForage } from "../core/areas";
import { dateOf } from "../core/calendar";
import { farmMapOf } from "../core/farmtypes";
import { resumeAt } from "../core/house";
import type { GameState } from "../core/save";
import { coverStep, TITLE_H, TITLE_W } from "../core/titleview";
import { MENU_H, MENU_W } from "../core/view";
import { useSlot } from "./storage";
import { STATE_KEY } from "./state";
import { inset, TEXT } from "./ui-kit";

/** The painted valley and the game's name (`art/title/`). */
const VALLEY_KEY = "title-valley";
const NAME_KEY = "title-name";
const MIST_KEY = "title-mist";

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

/** Where smoke leaves a chimney in the picture, and the lit panes (x, y, w, h), in its pixels. */
const CHIMNEYS = [
  [482, 193],
  [167, 166],
  [118, 201],
  [208, 200],
] as const;
const PANES = [
  [456, 222, 5, 4],
  [481, 222, 5, 4],
  [454, 232, 5, 4],
  [482, 232, 5, 4],
  [134, 196, 4, 7],
  [162, 196, 4, 7],
  [198, 220, 4, 4],
  [131, 223, 3, 3],
] as const;
const PUFFS = 5;
const PUFF_MS = 5200;

/**
 * The life in the picture: mist that drifts along the valley, smoke from the
 * chimneys, and window light that breathes. All of it moves by whole picture pixels.
 */
export function titleLife(
  scene: Phaser.Scene,
  picture: Phaser.GameObjects.Image,
): void {
  const world = scene.add.container(picture.x, picture.y);
  const at = (x: number, y: number) => [x - TITLE_W / 2, y - TITLE_H / 2];
  const mist = [
    { y: 168, speed: 3.2, alpha: 0.5 },
    { y: 236, speed: -2, alpha: 0.32 },
  ].map((m) => {
    const [x, y] = at(TITLE_W / 2, m.y);
    const strip = scene.add
      .tileSprite(x!, y!, TITLE_W, 48, MIST_KEY)
      .setAlpha(m.alpha);
    world.add(strip);
    return { strip, speed: m.speed };
  });
  const panes = PANES.map(([px, py, w, h], i) => {
    const [x, y] = at(px, py);
    const pane = scene.add.rectangle(x, y, w, h, 0xfff0b0, 0).setOrigin(0);
    world.add(pane);
    return { pane, beat: 0.5 + ((i * 37) % 11) / 16, from: i * 1.9 };
  });
  const smoke = CHIMNEYS.flatMap(([px, py], c) =>
    Array.from({ length: PUFFS }, (_, i) => {
      const [x, y] = at(px, py);
      const puff = scene.add.rectangle(x, y, 2, 2, 0xe9dcea, 0);
      world.add(puff);
      return { puff, x: x!, y: y!, from: c * 900 + (i * PUFF_MS) / PUFFS };
    }),
  );
  const live = (time: number) => {
    world.setScale(picture.scale);
    for (const m of mist)
      m.strip.tilePositionX = Math.round((time / 1000) * m.speed);
    for (const p of panes)
      p.pane.fillAlpha =
        0.12 + 0.12 * Math.sin((time / 1000) * p.beat + p.from);
    for (const s of smoke) {
      const t = ((time + s.from) % PUFF_MS) / PUFF_MS;
      // The dawn air carries it a little to the left as it rises and thins.
      s.puff
        .setPosition(
          Math.round(s.x - 9 * t * t + Math.sin(t * 7 + s.from) * 1.2),
          Math.round(s.y - 22 * t),
        )
        .setSize(t < 0.35 ? 2 : 3, t < 0.35 ? 2 : 3);
      s.puff.fillAlpha = 0.55 * Math.min(1, t * 8) * (1 - t);
    }
  };
  scene.events.on("update", live);
  scene.events.once("shutdown", () => scene.events.off("update", live));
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
  loadingSign(scene, () => beginGame(scene, state));
}

/** Say that the farm is coming, and only then make it: a tablet takes seconds, and the still screen looked dead. */
function loadingSign(scene: Phaser.Scene, run: () => void): void {
  // The sheet below takes every press; the keys go with their listeners.
  scene.input.keyboard?.removeAllListeners();
  const [w, h] = [320, 64];
  const [x, y] = [(MENU_W - w) / 2, (MENU_H - h) / 2];
  scene.add
    .rectangle(MENU_W / 2, MENU_H / 2, 4000, 4000, 0x1c1118, 0.45)
    .setInteractive();
  inset(scene, x, y, w, h);
  scene.add
    .text(MENU_W / 2, MENU_H / 2 - 2, "Loading...", TEXT.title)
    .setOrigin(0.5);
  // Long enough for the sign to be on the screen before the work starts.
  scene.time.delayedCall(80, run);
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
