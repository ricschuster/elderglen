/** The pictures the journal's cards name in words (note 167, `CardPicture` in `core/goals.ts`). */
import Phaser from "phaser";
import { hallRestored } from "../core/bundles";
import { dateOf } from "../core/calendar";
import type { CardPicture } from "../core/goals";
import { hatById } from "../core/hats";
import { playerLook } from "../core/mirror";
import type { MarkName } from "../core/marks";
import type { GameState } from "../core/save";
import { buildingIcon } from "./building-icon";
import { carpenterPictures } from "./carpenter-pictures";
import { fitIcon } from "./icon-fit";
import { markImage } from "./keyhelp";
import { picture } from "./pixel-marks";
import { addPortrait } from "./portrait";
import { itemIcon } from "./ui-items";
import { hatPicture } from "./wear-art";

/** A building by its name in the data: the farm's own, or a house of the valley in this season. */
function buildingKey(
  scene: Phaser.Scene,
  g: GameState,
  id: string,
): string | undefined {
  const farm = carpenterPictures(scene, g);
  if (id === "house") return farm.house(g.houseTier);
  if (id === "kitchen") return farm.house(1);
  if (id === "coop") return farm.coop(1);
  const name =
    id !== "hall"
      ? id
      : hallRestored(g.hall)
        ? "long-table-restored"
        : "long-table-ruined";
  const { season } = dateOf(g.day.clock.day);
  return (
    buildingIcon(scene, [{ key: `${name}-${season}`, x: 0, y: 0 }]) ??
    buildingIcon(scene, [{ key: `${name}-spring`, x: 0, y: 0 }])
  );
}

/** Draw a card's picture in a square of `box` units, its left top at (x, y). */
export function cardPicture(
  scene: Phaser.Scene,
  g: GameState,
  pic: CardPicture,
  x: number,
  y: number,
  box: number,
): Phaser.GameObjects.GameObject[] {
  const at = pic.indexOf(":");
  const kind = pic.slice(0, at);
  const id = pic.slice(at + 1);
  const cx = x + box / 2;
  const cy = y + box / 2;
  if (kind === "face") return addPortrait(scene, id, x, y, box, true);
  if (kind === "mark")
    return [markImage(scene, cx, cy, id as MarkName, box >= 64 ? 48 : 32)];
  if (kind === "item") {
    const made = itemIcon(scene, cx, cy, id, box);
    return made ? [made] : [];
  }
  if (kind === "hat") {
    const def = hatById(id);
    if (!def) return [];
    const { body } = playerLook(g, g.players.localId);
    const p = hatPicture(scene, id, def.color, body);
    const image = scene.add.image(cx, cy, p.key, p.frame).setTint(p.tint);
    return [
      image.setScale(
        Math.max(1, Math.floor(box / Math.max(image.width, image.height))),
      ),
    ];
  }
  if (kind === "coin")
    return [
      scene.add
        .image(cx, cy, picture(scene, "mark-coin"))
        .setScale(box >= 48 ? 4 : 2),
    ];
  const key = buildingKey(scene, g, id);
  return key ? [fitIcon(scene.add.image(cx, cy, key), key, box)] : [];
}
