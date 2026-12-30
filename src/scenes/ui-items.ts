import Phaser from "phaser";
import { QUALITY_TINT, splitQuality } from "../core/quality";
import { iconKey } from "./art";
import { fitIcon } from "./icon-fit";
import { hallMark } from "./hall-mark";
import { button, COLOR, INK, slot, TEXT, UNIT, type UiSlot } from "./ui-kit";

/**
 * The two ways to show an item in a menu (note 146 design calls), for crafting,
 * cooking, shops, the bin, the report, collections, the guide and the debug menu.
 * Both take an item id (maybe with a quality suffix) and draw its pack icon; an
 * item with no icon leaves the place empty.
 */

/** The picture of an item, centred on (x, y) in a square of `box` units. */
export function itemIcon(
  scene: Phaser.Scene,
  x: number,
  y: number,
  item: string,
  box: number,
): Phaser.GameObjects.Image | undefined {
  const key = iconKey(item);
  if (!key) return undefined;
  return fitIcon(scene.add.image(x, y, key), key, box).setTint(
    QUALITY_TINT[splitQuality(item).quality],
  );
}

export interface CellLook {
  item?: string;
  /** Shown bottom right when above 1. */
  count?: number;
  /** The gold ring. */
  selected?: boolean;
  /** Faded: known, but it cannot be had now. */
  dimmed?: boolean;
  /** A dark shape: not known yet. */
  hidden?: boolean;
  /** The village hall still needs it (note 148). */
  wanted?: boolean;
  /** Words to show in place of an icon the item does not have. */
  short?: string;
  /** A picture of the caller's own at the cell's middle, for what is not an item. */
  art?: (
    x: number,
    y: number,
  ) => Phaser.GameObjects.Image | Phaser.GameObjects.Graphics;
}

export interface ItemCell {
  /** 16 art pixels square; hang `pointerdown`, `pointerover` and `pointerout` on it. */
  hit: UiSlot["hit"];
  destroy(): void;
}

/**
 * A slot with an item in it, for grids. It is 64 units at the default `unit`
 * of 4. Destroy and make it again to change what it shows.
 */
export function itemCell(
  scene: Phaser.Scene,
  x: number,
  y: number,
  look: CellLook,
  unit: number = UNIT,
): ItemCell {
  const size = 16 * unit;
  const back = slot(scene, x, y, look.selected ? "selected" : "empty", unit);
  const icon =
    look.art?.(x + size / 2, y + size / 2) ??
    (look.item
      ? itemIcon(scene, x + size / 2, y + size / 2, look.item, size * 0.75)
      : undefined);
  if (look.dimmed) icon?.setAlpha(0.35);
  if (look.hidden && icon instanceof Phaser.GameObjects.Image)
    icon.setTint(COLOR.ink).setTintMode(Phaser.TintModes.FILL).setAlpha(0.3);
  const words =
    !icon && look.short
      ? scene.add
          .text(x + size / 2, y + size / 2, look.short, {
            ...TEXT.small,
            align: "center",
            wordWrap: { width: size - 4 },
            maxLines: 3,
          })
          .setOrigin(0.5)
          .setAlpha(look.dimmed ? 0.5 : 1)
      : undefined;
  // One long word cannot wrap: narrow it into the cell.
  if (words && words.width > size - 4) words.setScale((size - 4) / words.width);
  const count =
    look.count !== undefined && look.count > 1
      ? scene.add
          .text(x + size - 6, y + size - 2, String(look.count), {
            ...TEXT.number,
            stroke: INK.light,
            strokeThickness: 4,
          })
          .setOrigin(1, 1)
      : undefined;
  const mark = look.wanted
    ? hallMark(scene, x, y, size).setVisible(true)
    : undefined;
  return {
    hit: back.hit,
    destroy() {
      back.destroy();
      icon?.destroy();
      words?.destroy();
      count?.destroy();
      mark?.destroy();
    },
  };
}

export interface RowLook {
  item: string;
  name: string;
  /** Words at the right end, left of any buttons. */
  right?: string;
  /** The colour of `right`; say the state in the words too, not by colour alone. */
  rightInk?: string;
  buttons?: { text: string; run: () => void; disabled?: boolean }[];
}

/**
 * One line for an item: icon, name, then words or buttons at the right end. It
 * fills `w` by `h` units from (x, y) and draws no background of its own. Give
 * `h` 46 or more when it has buttons. Returns the pieces to destroy.
 */
export function itemRow(
  scene: Phaser.Scene,
  x: number,
  y: number,
  w: number,
  look: RowLook,
  h = 40,
): { destroy(): void }[] {
  const mid = y + h / 2;
  const box = Math.min(32, h - 2);
  const parts: { destroy(): void }[] = [];
  const icon = itemIcon(scene, x + box / 2, mid, look.item, box);
  if (icon) parts.push(icon);
  let end = x + w;
  for (const b of [...(look.buttons ?? [])].reverse()) {
    const bw = Math.ceil(Math.max(52, b.text.length * 8 + 18) / 4) * 4;
    const bh = Math.floor((h - 2) / 4) * 4;
    end -= bw;
    parts.push(
      button(scene, end, mid - bh / 2, bw, bh, b.text, b.run, {
        disabled: b.disabled,
      }),
    );
    end -= 4;
  }
  let right = 0;
  if (look.right) {
    const text = scene.add
      .text(end, mid - 1, look.right, {
        ...TEXT.body,
        color: look.rightInk ?? INK.inkSoft,
      })
      .setOrigin(1, 0.5);
    right = text.width + 8;
    parts.push(text);
  }
  const name = scene.add
    .text(x + box + 8, mid - 1, look.name, TEXT.body)
    .setOrigin(0, 0.5);
  // A name too long for its room is narrowed, never run over the right side.
  const room = end - right - (x + box + 8);
  if (name.width > room) name.setScale(room / name.width, 1);
  parts.push(name);
  return parts;
}
