import Phaser from "phaser";
import presets from "../content/colour-presets.json";
import { hexToHsv, hsvToHex, type Hsv } from "../core/look";
import { button, COLOR, panel, TEXT } from "./ui-kit";

/**
 * The finger-sized colour picker of the new game screen: the row's three bars (colour, strength, light) drawn
 * big, ten ready colours and Done, over the lower part of the page so the farmer stays in view.
 */

export type ColourField = keyof typeof presets;

const NAMES: Record<ColourField, string> = {
  hair: "Hair",
  eyes: "Eyes",
  shirt: "Shirt",
  pants: "Pants",
};
const TOP = 292;
/** The picker's frame stands this far up, so its top edge clears the first bar. */
const FRAME_TOP = TOP - 24;
const BAR_X = 160;
const BAR_W = 752;
const BAR_H = 48;
const BAR_STEP = 52;
const CHIP = 48;
const CHIP_Y = 456;
const STEPS = 48;

const colour = (hex: string) =>
  Phaser.Display.Color.HexStringToColor(hex).color;

export interface ColourPicker {
  /** Draw the marks again for the field's colour now. */
  refresh(): void;
  close(): void;
}

export function colourPicker(
  scene: Phaser.Scene,
  field: ColourField,
  get: () => string,
  set: (hex: string) => void,
  done: () => void,
): ColourPicker {
  const from = scene.children.length;
  // Everything under the picker is out of reach; the right half is dimmed, the farmer is not.
  scene.add.rectangle(0, 0, 960, 540, 0, 0.001).setOrigin(0).setInteractive();
  scene.add.rectangle(452, 36, 484, FRAME_TOP - 36, 0, 0.45).setOrigin(0);
  panel(scene, 16, FRAME_TOP, 928, 536 - FRAME_TOP, "panel", false);
  const g = scene.add.graphics();
  let dragging: number | undefined;
  const barY = (c: number) => TOP + 10 + c * BAR_STEP;
  const slide = (c: number, p: Phaser.Input.Pointer) => {
    const x = scene.cameras.main.getWorldPoint(p.x, p.y).x;
    const f = Phaser.Math.Clamp((x - BAR_X) / BAR_W, 0, 1);
    const hsv: Hsv = hexToHsv(get());
    if (c === 0) hsv.h = Math.min(f * 360, 359);
    else if (c === 1) hsv.s = f;
    else hsv.v = f;
    set(hsvToHex(hsv));
  };
  ["Colour", "Strength", "Light"].forEach((label, c) => {
    scene.add.text(48, barY(c) + BAR_H / 2, label, TEXT.body).setOrigin(0, 0.5);
    scene.add
      .rectangle(BAR_X, barY(c), BAR_W, BAR_H, 0, 0.001)
      .setOrigin(0)
      .setInteractive()
      .on("pointerdown", (p: Phaser.Input.Pointer) => {
        dragging = c;
        slide(c, p);
      });
  });
  // The finger may slide off the bar: the bar it began on keeps it until it lifts.
  const onMove = (p: Phaser.Input.Pointer) => {
    if (dragging !== undefined && p.isDown) slide(dragging, p);
  };
  const onUp = () => void (dragging = undefined);
  scene.input.on("pointermove", onMove);
  scene.input.on("pointerup", onUp);

  scene.add
    .text(48, CHIP_Y + CHIP / 2, NAMES[field], TEXT.title)
    .setOrigin(0, 0.5);
  presets[field].forEach((hex, i) => {
    scene.add
      .rectangle(BAR_X + i * (CHIP + 8), CHIP_Y, CHIP, CHIP, colour(hex))
      .setOrigin(0)
      .setStrokeStyle(2, COLOR.ink, 1)
      .setInteractive()
      .on("pointerdown", () => set(hex));
  });
  button(scene, 752, CHIP_Y, 160, CHIP, "Done", done);
  const parts = scene.children.list.slice(from);

  const refresh = () => {
    const now = get();
    const hsv = hexToHsv(now);
    g.clear();
    for (let c = 0; c < 3; c++) {
      const y = barY(c);
      for (let k = 0; k < STEPS; k++) {
        const f = (k + 0.5) / STEPS;
        const col =
          c === 0
            ? hsvToHex({ h: f * 360, s: 0.8, v: 0.9 })
            : c === 1
              ? hsvToHex({ h: hsv.h, s: f, v: Math.max(hsv.v, 0.4) })
              : hsvToHex({ h: hsv.h, s: hsv.s, v: f });
        g.fillStyle(colour(col), 1);
        g.fillRect(BAR_X + (k * BAR_W) / STEPS, y + 4, BAR_W / STEPS + 1, 40);
      }
      const f = c === 0 ? hsv.h / 360 : c === 1 ? hsv.s : hsv.v;
      g.fillStyle(COLOR.ink, 1).fillRect(BAR_X + f * BAR_W - 6, y, 12, BAR_H);
      g.fillStyle(colour(now), 1).fillRect(
        BAR_X + f * BAR_W - 3,
        y + 3,
        6,
        BAR_H - 6,
      );
    }
    presets[field].forEach((hex, i) => {
      if (hex === now)
        g.lineStyle(5, COLOR.gold, 1).strokeRect(
          BAR_X + i * (CHIP + 8) - 3,
          CHIP_Y - 3,
          CHIP + 6,
          CHIP + 6,
        );
    });
    scene.children.bringToTop(g);
  };
  refresh();
  return {
    refresh,
    close() {
      scene.input.off("pointermove", onMove);
      scene.input.off("pointerup", onUp);
      for (const o of parts) o.destroy();
    },
  };
}
