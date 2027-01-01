import Phaser from "phaser";
import type { PieceKind } from "../core/clothes";
import { bodyFrame } from "../core/body";
import { bootsById, ringById } from "../core/equipment";
import { hatById, wearName } from "../core/hats";
import { wornColour } from "../core/look";
import { WORN_PLACES, type WornKey } from "../core/wornslots";
import type { GameState } from "../core/save";
import { wearInReach } from "../core/wear";
import { hatCell, playerBody, PLAYER_ORIGIN_Y } from "./art-body";
import { isGiftRibbon, ribbonHatKey } from "./art-ribbons";
import { paintPlayer } from "./art";
import { PLAYER_KEY } from "./placeholder-textures";
import { itemIcon } from "./ui-items";
import { COLOR, inset, slot } from "./ui-kit";

const UNIT = 3;
const SIZE = 16 * UNIT;
const STEP = SIZE + 6;
/** The farmer's picture is this many units per art pixel. */
const SCALE = 4;
const INK = 0x3a2a1a;

/** The shapes of what belongs in a slot, 12 by 12 art pixels. */
const SHAPES = {
  ring: "............/.....##...../....####..../.....##...../...######.../..##....##../.##......##./.##......##./..##....##../...######.../............/............",
  boots:
    "............/..####....../..####....../..####.####./..####.####./..####.####./..####.####./..########../..##########/..##########/............/............",
  hat: "............/............/....####..../...######.../...######.../...######.../..########../############/############/............/............/............",
  shirt:
    "............/..###..###../.##########./############/############/##.######.##/...######.../...######.../...######.../...######.../...######.../............",
  pants:
    "............/...######.../...######.../...######.../...######.../...##..##.../...##..##.../...##..##.../...##..##.../...##..##.../..###..###../............",
} as const;

const EMPTY_NAMES: Record<string, string> = {
  0: "Ring",
  1: "Ring",
  boots: "Boots",
  hat: "Hat",
  shirt: "Shirt",
  pants: "Pants",
};

/** A slot's shape on its own, in a colour with a dark edge, centred on (cx, cy). */
export function wornShape(
  scene: Phaser.Scene,
  kind: keyof typeof SHAPES,
  cx: number,
  cy: number,
  fill: number | undefined,
): Phaser.GameObjects.Graphics {
  const rows = SHAPES[kind].split("/");
  const g = scene.add.graphics();
  const left = cx - 6 * UNIT;
  const top = cy - 6 * UNIT;
  const paint = (colour: number, alpha: number, grow: number) => {
    g.fillStyle(colour, alpha);
    rows.forEach((row, j) =>
      [...row].forEach((c, i) => {
        if (c === "#")
          g.fillRect(
            left + i * UNIT - grow,
            top + j * UNIT - grow,
            UNIT + 2 * grow,
            UNIT + 2 * grow,
          );
      }),
    );
  };
  if (fill === undefined) paint(INK, 0.22, 0);
  else {
    paint(INK, 1, 2);
    paint(fill, 1, 0);
  }
  return g;
}

/**
 * The farmer as he looks now with the worn slots on both sides (note 146 G32).
 * It only draws and reports taps; the pack scene applies the rules.
 */
export class WornPanel {
  private slots: {
    key: WornKey;
    hit: Phaser.GameObjects.Rectangle;
    cx: number;
    cy: number;
  }[] = [];
  private drawn: Phaser.GameObjects.GameObject[] = [];
  private hat: Phaser.GameObjects.Image;

  constructor(
    private readonly scene: Phaser.Scene,
    private readonly state: GameState,
    x: number,
    y: number,
    on: { tap(key: WornKey): void; say(text: string | undefined): void },
  ) {
    const wellX = x + SIZE + 8;
    inset(scene, wellX, y, 96, 156);
    const footY = y + 6 + 36 * SCALE * PLAYER_ORIGIN_Y;
    scene.add
      .image(wellX + 48, footY, PLAYER_KEY)
      .setOrigin(0.5, PLAYER_ORIGIN_Y)
      .setScale(SCALE);
    this.hat = scene.add
      .image(wellX + 48, footY, hatCell("down", 0, playerBody()).key)
      .setOrigin(0.5, PLAYER_ORIGIN_Y)
      .setScale(SCALE);
    for (const [key, side, row] of WORN_PLACES) {
      const sx = x + side * (SIZE + 8 + 96 + 8);
      const sy = y + row * STEP;
      const { hit } = slot(scene, sx, sy, "empty", UNIT);
      hit.on("pointerdown", () => on.tap(key));
      // A mouse only: after a tap this came last and wrote over what the tap said.
      hit.on("pointerover", (p: Phaser.Input.Pointer) => {
        if (!p.wasTouch) on.say(this.describe(key));
      });
      // A finger "leaves" as it lifts: keep the words up after a tap.
      hit.on("pointerout", (p: Phaser.Input.Pointer) => {
        if (!p.wasTouch) on.say(undefined);
      });
      this.slots.push({ key, hit, cx: sx + SIZE / 2, cy: sy + SIZE / 2 });
    }
  }

  /** The slot under a point, for a dragged stack. */
  at(x: number, y: number): WornKey | undefined {
    return this.slots.find((s) => s.hit.getBounds().contains(x, y))?.key;
  }

  /** The id worn in a slot, undefined when empty. */
  wornId(key: WornKey): string | undefined {
    if (key === "boots") return this.state.equipment.wornBoots();
    if (typeof key === "number") return this.state.equipment.worn()[key];
    return this.state.wardrobe.wornItem(key);
  }

  /** What a slot is and holds, in words. */
  describe(key: WornKey): string {
    const id = this.wornId(key);
    const name =
      id === undefined
        ? undefined
        : (wearName(id) ?? (ringById(id) ?? bootsById(id))?.name);
    const slotName = EMPTY_NAMES[key]!;
    if (name) return `${slotName}: ${name}`;
    if (key === "shirt" || key === "pants") return `${slotName}: everyday`;
    return `${slotName}: nothing`;
  }

  /** The colour of the hat, shirt or trousers in a slot, dye included. */
  private colour(key: "hat" | PieceKind): number | undefined {
    const hex =
      wornColour(this.state.wardrobe, key) ??
      (key === "hat" ? undefined : this.state.look[key]);
    return hex ? Phaser.Display.Color.HexStringToColor(hex).color : undefined;
  }

  /** A slot's shape: faint when empty, else in its colour with a dark edge. */
  private shape(key: WornKey, cx: number, cy: number, fill?: number): void {
    const kind = typeof key === "number" ? "ring" : key;
    this.drawn.push(wornShape(this.scene, kind, cx, cy, fill));
  }

  /** A hat is in the pack and none is on. */
  get hatWaiting(): boolean {
    const worn = this.state.wardrobe.worn;
    return worn === undefined && wearInReach(this.state, "hat").length > 0;
  }

  /** A gold edge and a plus: the faint shape alone did not read as something to press. */
  private invite(cx: number, cy: number): void {
    const at = SIZE / 2 - 6;
    this.drawn.push(
      this.scene.add
        .rectangle(cx, cy, SIZE - 2, SIZE - 2)
        .setStrokeStyle(3, COLOR.gold),
      this.scene.add
        .rectangle(cx + at, cy + at, 18, 18, COLOR.gold)
        .setStrokeStyle(2, INK),
      this.scene.add.rectangle(cx + at, cy + at, 10, 4, INK),
      this.scene.add.rectangle(cx + at, cy + at, 4, 10, INK),
    );
  }

  /** Draw what is worn, with a ring round the slot the keyboard stands on. */
  refresh(focus?: WornKey): void {
    paintPlayer(this.scene, this.state);
    for (const o of this.drawn) o.destroy();
    this.drawn = [];
    for (const { key, cx, cy } of this.slots) {
      if (key === focus)
        this.drawn.push(
          this.scene.add
            .rectangle(cx, cy, SIZE + 2, SIZE + 2)
            .setStrokeStyle(4, COLOR.gold),
        );
      if (key === "hat" || key === "shirt" || key === "pants") {
        this.shape(key, cx, cy, this.colour(key));
        if (key === "hat" && this.hatWaiting) this.invite(cx, cy);
        continue;
      }
      const id = this.wornId(key);
      const icon = id ? itemIcon(this.scene, cx, cy, id, 36) : undefined;
      if (icon) this.drawn.push(icon);
      else this.shape(key, cx, cy, id ? INK : undefined);
    }
    this.drawHat();
  }

  /** The worn hat over the farmer, as the farm draws it. */
  private drawHat(): void {
    const id = this.state.wardrobe.worn;
    const def = id ? hatById(id) : undefined;
    this.hat.setVisible(def !== undefined);
    if (!def) return;
    const f = bodyFrame("down", false, 0, false);
    const cell = hatCell(f.dir, 0, playerBody());
    const ribbon = isGiftRibbon(def.id);
    this.hat
      .setTexture(
        ribbon
          ? ribbonHatKey(this.scene, def.id, def.color, cell.key)
          : cell.key,
      )
      .setFlipX(cell.flip)
      .setTint(ribbon ? 0xffffff : this.colour("hat")!);
  }
}
