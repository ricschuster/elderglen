/**
 * A Guide card's lines with their pictures (note 167, ruling 8): the pictures in a narrow column,
 * the sentence beside them, a page at a time when they do not fit.
 */
import Phaser from "phaser";
import type { GuideStep } from "../core/guide";
import { parseHint, type KeyCap, type MarkName } from "../core/marks";
import type { GameState } from "../core/save";
import { carpenterPictures } from "./carpenter-pictures";
import { fitIcon } from "./icon-fit";
import { DETAIL_W, DETAIL_X } from "./item-grid";
import { markImage } from "./keyhelp";
import { addPortrait } from "./portrait";
import { button, TEXT } from "./ui-kit";
import { itemIcon } from "./ui-items";

/** A picture's box, and the column the pictures stand in. */
const PIC = 32;
const COLUMN = 2 * PIC + 4;
/** A building needs more room than an item to be made out: two columns, this tall. */
const BUILDING_H = 48;
const PAD = 14;
const GAP = 8;

type Obj = { destroy(): void };

export interface Steps {
  objects: Obj[];
  /** Turn to the next page, round to the first. Undefined when all fits. */
  more?: () => void;
}

/** The key cap for a key's name, as the foot of a screen draws it. */
const capOf = (name: string): KeyCap =>
  parseHint(`${name}: x`)[0]?.keys[0] ?? { mark: "key-wide", label: name };

const widthOf = (pic: string): number =>
  pic.startsWith("building:") ||
  (pic.startsWith("key:") && capOf(pic.slice(4)).mark === "key-wide")
    ? 2 * PIC
    : PIC;

const heightOf = (pic: string): number =>
  pic.startsWith("building:") ? BUILDING_H : PIC;

/** One picture with its left top at (x, y). */
function picture(
  scene: Phaser.Scene,
  g: GameState,
  pic: string,
  x: number,
  y: number,
): Obj[] {
  const cx = x + widthOf(pic) / 2;
  const cy = y + heightOf(pic) / 2;
  const [kind, name] = pic.startsWith("tool:")
    ? ["item", pic]
    : pic.includes(":")
      ? [pic.slice(0, pic.indexOf(":")), pic.slice(pic.indexOf(":") + 1)]
      : ["item", pic];
  if (kind === "mark") return [markImage(scene, cx, cy, name as MarkName, PIC)];
  if (kind === "key") {
    const cap = capOf(name);
    const made: Obj[] = [markImage(scene, cx, cy, cap.mark, PIC)];
    if (cap.label)
      made.push(
        scene.add.text(cx, cy - 2, cap.label, TEXT.body).setOrigin(0.5),
      );
    return made;
  }
  if (kind === "who") return addPortrait(scene, name, x, y, PIC, true);
  if (kind === "item") {
    const made = itemIcon(scene, cx, cy, name, PIC);
    return made ? [made] : [];
  }
  const key = kind === "building" ? carpenterPictures(scene, g).house(1) : name;
  if (!key || !scene.textures.exists(key)) return [];
  const image = scene.add.image(cx, cy, key);
  // A kit picture keeps whole pixels; a building is shrunk to the box.
  if (kind === "building") return [fitIcon(image, key, BUILDING_H)];
  return [
    image.setScale(
      Math.max(1, Math.floor(PIC / Math.max(image.width, image.height))),
    ),
  ];
}

/** Where each picture of a step stands in the column, and how tall they are together. */
function place(pics: string[]) {
  let x = 0;
  let y = 0;
  let row = 0;
  const at = pics.map((pic) => {
    const w = widthOf(pic);
    if (x > 0 && x + w > COLUMN) {
      x = 0;
      y += row + 2;
      row = 0;
    }
    row = Math.max(row, heightOf(pic));
    const spot = { pic, x, y };
    x += w + 2;
    return spot;
  });
  return { at, h: y + row };
}

/** The steps from `top` to the panel's foot, with a "More" button when there are more. */
export function stepList(
  scene: Phaser.Scene,
  g: GameState,
  steps: readonly GuideStep[],
  top: number,
  bottom: number,
): Steps {
  const column = steps.some((s) => s.pics.length) ? COLUMN + 6 : 0;
  const made = steps.map((s) => {
    const indent = s.pics.length ? column : 0;
    const text = scene.add
      .text(DETAIL_X + PAD + indent, 0, s.text, {
        ...TEXT.small,
        wordWrap: { width: DETAIL_W - 2 * PAD - indent },
      })
      .setVisible(false);
    const spots = place(s.pics);
    return { text, spots, h: Math.max(spots.h, text.height) + GAP };
  });
  const paginate = (room: number) => {
    const pages: (typeof made)[] = [[]];
    let used = 0;
    for (const step of made) {
      const page = pages[pages.length - 1]!;
      if (page.length && used + step.h - GAP > room) {
        pages.push([step]);
        used = step.h;
      } else {
        page.push(step);
        used += step.h;
      }
    }
    return pages;
  };
  // With more than one page, the button takes the foot of the panel.
  const whole = paginate(bottom - top - 8);
  const pages = whole.length > 1 ? paginate(bottom - top - 58) : whole;
  const objects: Obj[] = made.map((m) => m.text);
  const drawn: Obj[] = [];
  let page = 0;
  const show = () => {
    for (const o of drawn.splice(0)) o.destroy();
    for (const m of made) m.text.setVisible(false);
    let y = top;
    for (const step of pages[page]!) {
      // A short line stands level with the middle of its picture.
      const drop = Math.max(0, (step.spots.h - step.text.height) / 2);
      step.text.setY(Math.round(y + drop)).setVisible(true);
      for (const s of step.spots.at)
        drawn.push(...picture(scene, g, s.pic, DETAIL_X + PAD + s.x, y + s.y));
      y += step.h;
    }
  };
  show();
  objects.push({ destroy: () => drawn.splice(0).forEach((o) => o.destroy()) });
  if (pages.length === 1) return { objects };
  const more = () => {
    page = (page + 1) % pages.length;
    show();
  };
  objects.push(
    button(scene, DETAIL_X + 16, bottom - 52, DETAIL_W - 32, 44, "More", more),
  );
  return { objects, more };
}
