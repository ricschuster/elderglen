/**
 * The pieces of a save's card (note 167, ruling 8), on the Saves and Load screens: the farmer as
 * that save has him, and its day and money as pictures with numbers. The words show on hover.
 */
import Phaser from "phaser";
import { dateOf } from "../core/calendar";
import { hatById } from "../core/hats";
import { dressedLook, wornColour } from "../core/look";
import type { GameState } from "../core/save";
import { personLookOf } from "./art";
import { paintBody, PLAYER_ORIGIN_Y } from "./art-body";
import { wornHat } from "./art-hats";
import { tipOn } from "./marks";
import { icon, INK, TEXT } from "./ui-kit";

/** The farmer as that save has him, hat and all, standing on (x, footY). */
export function saveFigure(
  scene: Phaser.Scene,
  g: GameState,
  x: number,
  footY: number,
  id: string,
  scale: number,
): void {
  const look = dressedLook(g.look, g.wardrobe);
  const key = `save-face-${id}`;
  paintBody(
    scene,
    `save-body-${id}`,
    look.body,
    personLookOf(look),
    look.hairStyle,
    key,
    { farmer: true, hat: g.wardrobe.worn, ...look.cut },
  );
  scene.add
    .image(x, footY, key)
    .setOrigin(0.5, PLAYER_ORIGIN_Y)
    .setScale(scale);
  const hat = g.wardrobe.worn ? hatById(g.wardrobe.worn) : undefined;
  if (!hat) return;
  const colour = wornColour(g.wardrobe, "hat") ?? hat.color;
  const h = wornHat(scene, hat.id, colour, look.body, "down", 0);
  scene.add
    .image(x, footY, h.key, "__BASE")
    .setOrigin(0.5, PLAYER_ORIGIN_Y)
    .setScale(scale)
    .setFlipX(h.flip)
    .setTint(h.tint);
}

/**
 * The season's picture with the day and year, then the coin with the money, in a line whose middle
 * is `y`. Returns where the line ends.
 */
export function dayAndMoney(
  scene: Phaser.Scene,
  x: number,
  y: number,
  day: number,
  money: number,
): number {
  const part = (key: string, words: string, number: string, at: number) => {
    const picture = icon(scene, at, y, key, 2).setOrigin(0, 0.5);
    tipOn(picture, words);
    const text = scene.add
      .text(at + picture.displayWidth + 6, y, number, TEXT.body)
      .setOrigin(0, 0.5);
    return text.x + text.width;
  };
  let end: number;
  // A backup of a save that could not be read has no day.
  if (day < 1) {
    const text = scene.add
      .text(x, y, "unreadable", { ...TEXT.body, color: INK.inkSoft })
      .setOrigin(0, 0.5);
    end = text.x + text.width;
  } else {
    const { season, dayOfSeason, year } = dateOf(day);
    end = part(
      `ui-season-${season}`,
      `${season} ${dayOfSeason}, year ${year}`,
      `${dayOfSeason}, year ${year}`,
      x,
    );
  }
  return part("ui-coin", "money", money.toLocaleString("en-US"), end + 16);
}
