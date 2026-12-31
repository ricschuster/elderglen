/**
 * The visual screens' shared pieces (note 167, "Kit API"). Every helper makes plain objects in the
 * scene's own coordinates and returns them, so a screen that redraws can add them to its own list.
 */
import Phaser from "phaser";
import { barFill, type MarkName } from "../core/marks";
import { MENU_H, MENU_W } from "../core/view";
import { itemTip } from "../core/itemtip";
import { keyboardLast, onInputMode } from "./input-mode";
import { markImage } from "./keyhelp";
import { Tooltip } from "./tooltip";
import { COLOR, icon, INK, inset, TEXT, UNIT } from "./ui-kit";
import { itemCell } from "./ui-items";

type Obj = Phaser.GameObjects.GameObject;
type Words = string | (() => string | undefined);
const LONG_PRESS_MS = 450;

export interface Drawn {
  objects: Obj[];
  /** How far right of `x` the piece reaches. */
  width: number;
  destroy(): void;
}

function drawn(objects: Obj[], width: number): Drawn {
  return { objects, width, destroy: () => objects.forEach((o) => o.destroy()) };
}

export interface Tip {
  /** Show or hide the words for the key cursor; nothing shows while a pointer is in use. */
  focus(on: boolean): void;
}

export interface TipOptions {
  /** For a screen that is not a 960 by 540 menu box, as the HUD. */
  bounds?: () => { w: number; h: number };
  /** Words under the object when there is room, as what stands above it must stay in sight. */
  below?: boolean;
}

/** One tip box a scene, and whose words are in it. */
const boxes = new WeakMap<Phaser.Scene, { tip: Tooltip; owner?: Obj }>();

function boxOf(scene: Phaser.Scene) {
  let b = boxes.get(scene);
  // A screen that redraws by clearing its objects takes the box with it.
  if (!b || !b.tip.objects[0]!.scene) {
    b = { tip: new Tooltip(scene) };
    boxes.set(scene, b);
  }
  return b;
}

/** The press that a finger held to read words: its release is not a tap. */
let heldPress: number | undefined;

/** Whether this press was held long enough to show words, so a row can leave its release alone. */
export function heldForWords(pointer: Phaser.Input.Pointer): boolean {
  return heldPress === pointer.downTime;
}

/**
 * Run on the release of a press that began on `object` and was not held to read its words. The run
 * waits a frame, so a redraw does not destroy the object inside its own event.
 */
export function onTap(object: Obj, run: () => void): void {
  let armed = false;
  object.on("pointerdown", () => (armed = true));
  object.on("pointerout", () => (armed = false));
  object.on("pointerup", (p: Phaser.Input.Pointer) => {
    if (armed && !heldForWords(p)) object.scene.time.delayedCall(0, run);
    armed = false;
  });
}

type Bounded = Obj &
  Phaser.GameObjects.Components.GetBounds &
  Phaser.GameObjects.Components.Visible;

/** Whether the pointer is on the object's box with nothing that takes presses above it. */
function pointedAt(object: Bounded, p: Phaser.Input.Pointer): boolean {
  // A press can redraw the screen while the other listeners of that press still run.
  if (!object.scene || !object.visible) return false;
  for (let c = object.parentContainer; c; c = c.parentContainer)
    if (!c.visible) return false;
  const scene = object.scene;
  const at = p.positionToCamera(scene.cameras.main) as Phaser.Math.Vector2;
  if (!object.getBounds().contains(at.x, at.y)) return false;
  const others = scene.input.hitTestPointer(p);
  return (
    others.length === 0 ||
    scene.input.sortGameObjects([...others, object], p)[0] === object
  );
}

/**
 * Words for any game object: on mouse hover, on a held finger and, through `focus`, on the key
 * cursor. An object that is not interactive stays so and is found by the scene's own pointer
 * events, so presses go through it to the row under it. Make it after anything that row is made
 * of. An interactive object (a cell) keeps its own presses.
 */
export function tipOn(
  object: Obj,
  words: Words,
  options: TipOptions = {},
): Tip {
  const scene = object.scene;
  let timer: Phaser.Time.TimerEvent | undefined;
  let focused = false;
  let under = false;
  const open = (finger?: Phaser.Input.Pointer) => {
    const text = typeof words === "string" ? words : words();
    if (!text || !object.scene) return;
    const b = (object as Bounded).getBounds();
    const box = boxOf(scene);
    box.owner = object;
    if (finger) heldPress = finger.downTime;
    box.tip.words(
      text,
      { x: b.x, y: b.y, w: b.width, h: b.height },
      options.bounds?.() ?? { w: MENU_W, h: MENU_H },
      !!finger,
      options.below,
    );
  };
  const close = () => {
    timer?.remove();
    timer = undefined;
    const box = boxes.get(scene);
    if (box?.owner !== object || !box.tip.objects[0]!.scene) return;
    box.owner = undefined;
    box.tip.hide();
  };
  const hold = (p: Phaser.Input.Pointer) => {
    if (!p.wasTouch) return;
    timer?.remove();
    timer = scene.time.delayedCall(LONG_PRESS_MS, () => open(p));
  };
  let unhook = () => {};
  if (object.input) {
    object.on("pointerover", (p: Phaser.Input.Pointer) => {
      if (!p.wasTouch) open();
    });
    object.on("pointerdown", hold);
    object.on("pointerout", close);
    object.on("pointerup", close);
    object.on("pointerupoutside", close);
  } else {
    const leave = () => {
      if (under) close();
      under = false;
    };
    const move = (p: Phaser.Input.Pointer) => {
      if (!pointedAt(object as Bounded, p)) return leave();
      if (!under && !p.wasTouch) open();
      under = true;
    };
    const down = (p: Phaser.Input.Pointer) => {
      if (!pointedAt(object as Bounded, p)) return leave();
      under = true;
      hold(p);
    };
    const events = {
      pointermove: move,
      pointerdown: down,
      pointerup: leave,
      pointerupoutside: leave,
      gameout: leave,
    };
    const input = scene.input;
    for (const [name, fn] of Object.entries(events)) input.on(name, fn);
    unhook = () => {
      for (const [name, fn] of Object.entries(events)) input.off(name, fn);
    };
  }
  const offMode = onInputMode(() => {
    if (focused && !keyboardLast()) close();
  });
  const off = () => {
    offMode();
    unhook();
  };
  object.once(Phaser.GameObjects.Events.DESTROY, () => {
    off();
    close();
  });
  scene.events.once(Phaser.Scenes.Events.SHUTDOWN, off);
  return {
    focus(on) {
      focused = on;
      if (on && keyboardLast()) open();
      else close();
    },
  };
}

/** A picture from the marks sheet, its left top at (x, y), with its words. */
export function mark(
  scene: Phaser.Scene,
  x: number,
  y: number,
  name: MarkName,
  words: Words,
  size = 32,
): Drawn & { image: Obj; tip: Tip } {
  const width = name === "key-wide" ? size * 2 : size;
  const image = markImage(scene, x + width / 2, y + size / 2, name, size);
  return { ...drawn([image], width), image, tip: tipOn(image, words) };
}

/** An invisible box over a piece made of several pictures, to carry its words. */
function zone(
  scene: Phaser.Scene,
  x: number,
  y: number,
  w: number,
  h: number,
): Phaser.GameObjects.Zone {
  return scene.add.zone(x, y, w, h).setOrigin(0);
}

export interface HeartsOptions {
  /** Units per art pixel: 3 in rows, 4 on a detail page. */
  unit?: number;
  /** Hearts drawn; those past `total` are grey. Defaults to `total`. */
  slots?: number;
  /** 0 to 1 of the next heart. */
  part?: number;
  words?: Words;
}

/** Drawn hearts: `filled` of `total`. */
export function hearts(
  scene: Phaser.Scene,
  x: number,
  y: number,
  filled: number,
  total: number,
  options: HeartsOptions = {},
): Drawn & { tip?: Tip } {
  const { unit = 3, slots = total, part = 0, words } = options;
  const objects: Obj[] = [];
  const step = 8 * unit;
  for (let h = 0; h < slots; h++) {
    const key =
      h < filled
        ? "ui-heart-full"
        : h < total
          ? "ui-heart-empty"
          : "ui-heart-grey";
    const at = x + h * step;
    objects.push(icon(scene, at, y, key, unit));
    // The next heart fills from the left, past its outline at once, so a first talk or gift shows.
    if (h === filled && h < total && part > 0) {
      const next = icon(scene, at, y, "ui-heart-full", unit);
      const w = 1 + Math.ceil((next.frame.width - 2) * part);
      objects.push(next.setCrop(0, 0, w, next.frame.height));
    }
  }
  const width = slots * step - unit;
  if (words === undefined) return drawn(objects, width);
  const over = zone(scene, x, y, width, 7 * unit);
  objects.push(over);
  return { ...drawn(objects, width), tip: tipOn(over, words) };
}

export interface BarOptions {
  /** A number after the bar: `true` is "value / max", or give the words. */
  label?: boolean | string;
  /** Height in units. */
  h?: number;
}

/** A bar in a sunken well, `w` units wide, filled to `value` of `max`. */
export function progressBar(
  scene: Phaser.Scene,
  x: number,
  y: number,
  w: number,
  value: number,
  max: number,
  options: BarOptions = {},
): Drawn & { set(value: number, max: number): void } {
  const { label, h = 20 } = options;
  const inner = w - 2 * UNIT;
  const well = inset(scene, x, y, w, h);
  const fill = scene.add
    .rectangle(x + UNIT, y + UNIT, inner, h - 2 * UNIT, COLOR.good)
    .setOrigin(0);
  const number =
    label === undefined || label === false
      ? undefined
      : scene.add.text(x + w + 16, y + h / 2, "", TEXT.small).setOrigin(0, 0.5);
  const set = (v: number, m: number) => {
    const n = barFill(v, m, inner);
    fill.setVisible(n > 0).setSize(n, h - 2 * UNIT);
    number?.setText(typeof label === "string" ? label : `${v} / ${m}`);
  };
  set(value, max);
  const objects: Obj[] = [well, fill, ...(number ? [number] : [])];
  const width = w + (number ? 16 + number.width : 0);
  return { ...drawn(objects, width), set };
}

export interface PipOptions {
  /** Each pip's side: 16 or 32. */
  size?: number;
  /** Defaults to "2 days left". */
  words?: Words;
}

/** A row of day pips: `left` full ones of `total`. */
export function dayPips(
  scene: Phaser.Scene,
  x: number,
  y: number,
  left: number,
  total: number,
  options: PipOptions = {},
): Drawn & { tip: Tip } {
  const { size = 32, words = `${left} ${left === 1 ? "day" : "days"} left` } =
    options;
  const objects: Obj[] = [];
  for (let i = 0; i < total; i++) {
    const full = i < left;
    const name = full ? "day-full" : "day-empty";
    const at = x + i * size + size / 2;
    const pip = markImage(scene, at, y + size / 2, name, size);
    if (full && pip instanceof Phaser.GameObjects.Rectangle)
      pip.setFillStyle(COLOR.gold);
    objects.push(pip);
  }
  const width = total * size;
  const over = zone(scene, x, y, width, size);
  objects.push(over);
  return { ...drawn(objects, width), tip: tipOn(over, words) };
}

/**
 * An item's cell with "have/need" under it, faded when short, its name (or `words`) on hover. `size` is the
 * cell's side (a multiple of 16); the whole piece is 24 units taller.
 */
export function itemNeed(
  scene: Phaser.Scene,
  x: number,
  y: number,
  item: string,
  have: number,
  need: number,
  size = 64,
  words: Words = () => itemTip(item)?.name,
): Drawn & { tip: Tip } {
  const short = have < need;
  const before = scene.children.length;
  const cell = itemCell(scene, x, y, { item, dimmed: short }, size / 16);
  scene.add
    .text(x + size / 2, y + size, `${have}/${need}`, {
      ...TEXT.number,
      color: short ? INK.danger : INK.ink,
    })
    .setOrigin(0.5, 0);
  const objects = scene.children.list.slice(before);
  // The cell only shows its words here: presses go through to a row under it.
  cell.hit.removeInteractive();
  return {
    ...drawn(objects, size),
    tip: tipOn(cell.hit, words),
  };
}

/**
 * Words about tapping and dragging, at the middle of the foot, only while a pointer is in use (the key
 * caps stand there otherwise).
 */
export function pointerLine(
  scene: Phaser.Scene,
  words: string,
  /** False while the screen's own words stand at the foot; call the returned function when it changes. */
  wanted: () => boolean = () => true,
): () => void {
  const line = scene.add
    .text(MENU_W / 2, 486, words, { ...TEXT.body, color: INK.inkSoft })
    .setOrigin(0.5);
  const update = () => line.setVisible(wanted() && !keyboardLast());
  update();
  const off = onInputMode(update);
  scene.events.once(Phaser.Scenes.Events.SHUTDOWN, off);
  return update;
}
