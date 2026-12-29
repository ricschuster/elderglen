import type Phaser from "phaser";
import { artSlice } from "./art-sheets";

/**
 * The UI kit's text (note 124). One pixel font, Jersey 10 (OFL, `public/fonts/`), drawn
 * only at whole multiples of its 10 pixel design grid so glyph pixels land on whole canvas
 * pixels at UI size 100. A failed font load falls back to monospace.
 *
 * Mapping from the old literal sizes (px) to styles:
 *
 *   6 to 12   small   10 (tiny captions and slot labels)
 *   13 to 22  body    20 (hints, lists, labels, buttons, paragraphs)
 *   23 to 38  title   30 (headings, big buttons)
 *   44        fontPx(4), 40
 *   96        fontPx(10), 100
 *   number    20 (stack counts, gold); same size as body, a name for later restyling
 */
export const FONT = '"Jersey 10", monospace';
/** The font's design pixel size. */
export const FONT_GRID = 10;

type Style = Phaser.Types.GameObjects.Text.TextStyle;

/** A style at a whole multiple of the font's design size. */
export function fontPx(multiple: number): Style {
  return { fontFamily: FONT, fontSize: `${FONT_GRID * multiple}px` };
}

/**
 * Named colours from the palette (`art-source/palette/elderglen-home.gpl`), as numbers for
 * Phaser and strings for text. Ink is bark 1, soft ink cream 1, gold gold 1, danger amber 1
 * and good meadow 1: all dark enough to read on vellum. Light is cream 4 and outline bark 0,
 * for text on the dark world.
 */
export const COLOR = {
  ink: 0x3d211f,
  inkSoft: 0x6b4a33,
  gold: 0x946221,
  danger: 0x853118,
  good: 0x265434,
  water: 0x4aa8ff,
  light: 0xf7f2e1,
  outline: 0x291418,
} as const;
const str = (n: number) => `#${n.toString(16).padStart(6, "0")}`;
export const INK = {
  ink: str(COLOR.ink),
  inkSoft: str(COLOR.inkSoft),
  gold: str(COLOR.gold),
  danger: str(COLOR.danger),
  good: str(COLOR.good),
  light: str(COLOR.light),
  outline: str(COLOR.outline),
} as const;

/** Small is 20 px like body (10 was too tiny at 960 by 540) and differs by colour. */
export const TEXT = {
  title: { ...fontPx(3), color: INK.ink },
  body: { ...fontPx(2), color: INK.ink },
  small: { ...fontPx(2), color: INK.inkSoft },
  number: { ...fontPx(2), color: INK.ink },
  // Names in the world: the camera enlarges these two or three times, so a bigger one hides the door it names (note 148).
  world: { ...fontPx(1), color: INK.ink },
} as const satisfies Record<string, Style>;

// ---- the pieces (note 124 U3a). Sizes are in menu units: 4 units per art pixel.

/** Menu units per art pixel at UI size 100. */
export const UNIT = 4;

type Slice = [number, number, number, number];
const NINE: Record<string, Slice> = {};

function sliceOf(key: string): Slice {
  return (NINE[key] ??= artSlice(key));
}

/** Where a hosted menu page's panel starts in the menu box: the icon tabs stand above it (note 146 G3). */
export const STRIP_H = 52;
/** The rim of a panel, in units: five art pixels of oak. */
export const RIM = 5 * UNIT;
/**
 * How far a hosted page stands below its own coordinates, to make room for the tabs: its camera is shifted
 * by this (`centreView`), so a page lays itself out as if the strip were not there.
 */
export const HOST_SHIFT = 20;

/** Whole repeat length of a panel's edge, in art pixels. */
const REPEAT = 12;

/** Tiles `sw` by `sh` source strip along `length` pixels from (dx, dy), clipping equal partial repeats at both ends. */
function tileEdge(
  c: CanvasRenderingContext2D,
  src: CanvasImageSource,
  sx: number,
  sy: number,
  sw: number,
  sh: number,
  dx: number,
  dy: number,
  length: number,
  across: boolean,
): void {
  const n = Math.floor(length / REPEAT);
  const rest = length - n * REPEAT;
  const lead = Math.floor(rest / 2);
  const trail = rest - lead;
  const at = (o: number, a: number, len: number) => {
    // Draw len pixels of the repeat from its offset a, at offset o along the edge.
    if (len <= 0) return;
    if (across) c.drawImage(src, sx + a, sy, len, sh, dx + o, dy, len, sh);
    else c.drawImage(src, sx, sy + a, sw, len, dx, dy + o, sw, len);
  };
  at(0, REPEAT - lead, lead);
  for (let i = 0; i < n; i++) at(lead + i * REPEAT, 0, REPEAT);
  at(lead + n * REPEAT, 0, trail);
}

/** A panel or dialogue box composed at an art size, cached by key and size. */
function composed(
  scene: Phaser.Scene,
  key: string,
  w: number,
  h: number,
  crest: boolean,
): string {
  const name = `${key}@${w}x${h}${crest ? "" : "-plain"}`;
  if (scene.textures.exists(name)) return name;
  const src = scene.textures.get(key).getSourceImage() as CanvasImageSource;
  const b = sliceOf(key)[0];
  const t = scene.textures.createCanvas(name, w, h)!;
  const c = t.getContext();
  const mid = REPEAT;
  const inner = (u: number) => u - 2 * b;
  // The flat middle, tiled from the source's centre patch.
  for (let y = b; y < h - b; y += mid)
    for (let x = b; x < w - b; x += mid)
      c.drawImage(
        src,
        b,
        b,
        Math.min(mid, w - b - x),
        Math.min(mid, h - b - y),
        x,
        y,
        Math.min(mid, w - b - x),
        Math.min(mid, h - b - y),
      );
  // Edges: the band's repeat starts at pixel b of each edge.
  tileEdge(c, src, b, 0, mid, b, b, 0, inner(w), true);
  tileEdge(c, src, b, b + mid, mid, b, b, h - b, inner(w), true);
  tileEdge(c, src, 0, b, b, mid, 0, b, inner(h), false);
  tileEdge(c, src, b + mid, b, b, mid, w - b, b, inner(h), false);
  // Corners.
  c.drawImage(src, 0, 0, b, b, 0, 0, b, b);
  c.drawImage(src, b + mid, 0, b, b, w - b, 0, b, b);
  c.drawImage(src, 0, b + mid, b, b, 0, h - b, b, b);
  c.drawImage(src, b + mid, b + mid, b, b, w - b, h - b, b, b);
  const braid = scene.textures.get("ui-crest").getSourceImage();
  if (crest && w > 3 * braid.width)
    c.drawImage(
      braid as CanvasImageSource,
      Math.floor((w - braid.width) / 2),
      0,
    );
  t.refresh();
  return name;
}

/** A hit area over a unit rectangle, with no picture of its own. */
function hit(scene: Phaser.Scene, x: number, y: number, w: number, h: number) {
  return scene.add
    .rectangle(x, y, w, h, 0x000000, 0)
    .setOrigin(0)
    .setInteractive({ useHandCursor: true });
}

function nine(
  scene: Phaser.Scene,
  key: string,
  x: number,
  y: number,
  w: number,
  h: number,
  unit: number = UNIT,
): Phaser.GameObjects.NineSlice {
  const [l, r, t, b] = sliceOf(key);
  return scene.add
    .nineslice(x, y, key, undefined, w / unit, h / unit, l, r, t, b)
    .setOrigin(0)
    .setScale(unit);
}

/** The oak and vellum panel (or the gilded dialogue box), its edges tiled whole. */
export function panel(
  scene: Phaser.Scene,
  x: number,
  y: number,
  w: number,
  h: number,
  kind: "panel" | "dialogue" = "panel",
  /** The braid in the middle of the top edge (a menu page has its tabs there). */
  crest = true,
): Phaser.GameObjects.Image {
  const key = kind === "panel" ? "ui-panel" : "ui-dialogue";
  const name = composed(
    scene,
    key,
    Math.round(w / UNIT),
    Math.round(h / UNIT),
    crest,
  );
  return scene.add.image(x, y, name).setOrigin(0).setScale(UNIT);
}

/** A sunken well. */
export function inset(
  scene: Phaser.Scene,
  x: number,
  y: number,
  w: number,
  h: number,
  unit: number = UNIT,
): Phaser.GameObjects.NineSlice {
  return nine(scene, "ui-inset", x, y, w, h, unit);
}

/**
 * The portrait well (a square nine slice, 4 art pixel border) at `unit` units per art pixel,
 * and the inner square's side so a caller can fit a picture in it.
 */
export function portraitWell(
  scene: Phaser.Scene,
  x: number,
  y: number,
  size: number,
  unit: number = UNIT,
): { well: Phaser.GameObjects.NineSlice; inner: number } {
  const well = nine(scene, "ui-portrait-well", x, y, size, size, unit);
  return { well, inner: size - 2 * sliceOf("ui-portrait-well")[0] * unit };
}

export type SlotState = "empty" | "selected" | "hover";

export interface UiSlot {
  /** The interactive area, 16 art pixels square (64 units at the default unit). */
  hit: Phaser.GameObjects.Rectangle;
  /** The slot picture. */
  img: Phaser.GameObjects.Image;
  /** Move the slot and size it at `unit` HUD units per art pixel (4 big, 3 small). */
  move(x: number, y: number, unit: number): void;
  /** Show or hide the picture and the interactive area together. */
  setVisible(on: boolean): void;
  /** Empty, selected (gold ring) or hover (pale ring); a pointer over the slot also shows hover. */
  set(state: SlotState): void;
  /** Remove the slot (for grids that redraw). */
  destroy(): void;
}

/** A 16 pixel item slot (64 units at the default 4 units per pixel). */
export function slot(
  scene: Phaser.Scene,
  x: number,
  y: number,
  state: SlotState = "empty",
  unit: number = UNIT,
): UiSlot {
  const keys = {
    empty: "ui-slot",
    selected: "ui-slot-selected",
    hover: "ui-slot-hover",
  } as const;
  const img = scene.add.image(x, y, keys[state]).setOrigin(0).setScale(unit);
  const area = hit(scene, x, y, 16 * unit, 16 * unit);
  let base = state;
  let over = false;
  const show = () =>
    img.setTexture(
      keys[base === "selected" ? "selected" : over ? "hover" : base],
    );
  area.on("pointerover", () => {
    over = true;
    show();
  });
  area.on("pointerout", () => {
    over = false;
    show();
  });
  return {
    hit: area,
    img,
    set(s) {
      base = s;
      show();
    },
    move(nx, ny, u) {
      img.setPosition(nx, ny).setScale(u);
      area.setPosition(nx, ny).setSize(16 * u, 16 * u);
    },
    setVisible(on) {
      img.setVisible(on);
      area.setVisible(on);
    },
    destroy() {
      img.destroy();
      area.destroy();
    },
  };
}

export interface UiButton {
  /** The button's picture. */
  face: Phaser.GameObjects.NineSlice;
  hit: Phaser.GameObjects.Rectangle;
  label: Phaser.GameObjects.Text;
  setLabel(text: string): void;
  setDisabled(disabled: boolean): void;
  /** Show or hide the button's pieces together. */
  setVisible(on: boolean): void;
  /** Move the button's pieces together (the HUD re-anchors its buttons). */
  move(x: number, y: number): void;
  /** Remove the button's pieces (for lists that redraw). */
  destroy(): void;
}

/** A raised button: pressed while the pointer is down, the click fires on release over it. */
export function button(
  scene: Phaser.Scene,
  x: number,
  y: number,
  w: number,
  h: number,
  label: string,
  onClick: () => void,
  opts: { danger?: boolean; disabled?: boolean } = {},
): UiButton {
  const base = opts.danger ? "ui-button-danger" : "ui-button";
  const [l, r, t, b] = sliceOf(base);
  const face = scene.add
    .nineslice(x, y, base, undefined, w / UNIT, h / UNIT, l, r, t, b)
    .setOrigin(0)
    .setScale(UNIT);
  const text = scene.add
    .text(x + w / 2, y + h / 2 - 2, label, {
      ...TEXT.body,
      color: opts.danger ? INK.light : INK.ink,
    })
    .setOrigin(0.5);
  const area = hit(scene, x, y, w, h);
  let disabled = opts.disabled === true;
  let down = false;
  const look = () => {
    const key = disabled
      ? "ui-button-disabled"
      : down
        ? `${base}-pressed`
        : base;
    face.setTexture(key);
    text
      .setY(face.y + h / 2 - 2 + (down && !disabled ? UNIT : 0))
      .setColor(disabled ? INK.inkSoft : opts.danger ? INK.light : INK.ink);
  };
  area.on("pointerdown", () => {
    if (disabled) return;
    down = true;
    look();
  });
  area.on("pointerout", () => {
    down = false;
    look();
  });
  area.on("pointerup", () => {
    if (!down) return;
    down = false;
    look();
    onClick();
  });
  look();
  return {
    face,
    hit: area,
    label: text,
    setLabel: (s) => void text.setText(s),
    move(nx, ny) {
      face.setPosition(nx, ny);
      area.setPosition(nx, ny);
      text.setPosition(nx + w / 2, ny + h / 2 - 2);
    },
    setDisabled(d) {
      disabled = d;
      down = false;
      look();
    },
    setVisible(on) {
      face.setVisible(on);
      text.setVisible(on);
      area.setVisible(on);
    },
    destroy() {
      face.destroy();
      text.destroy();
      area.destroy();
    },
  };
}

/** The small tooltip and hint box (nine slice, 3 art pixel edges). */
export function tipBox(
  scene: Phaser.Scene,
  x: number,
  y: number,
  w: number,
  h: number,
): Phaser.GameObjects.NineSlice {
  return nine(scene, "ui-tooltip", x, y, w, h);
}

/** A small picture (heart, tick box) at `unit` HUD units per art pixel. */
export function icon(
  scene: Phaser.Scene,
  x: number,
  y: number,
  key: string,
  unit: number = UNIT,
): Phaser.GameObjects.Image {
  return scene.add.image(x, y, key).setOrigin(0).setScale(unit);
}

/** Resize a nine slice made by this kit to a size in units. */
export function resizeBox(
  box: Phaser.GameObjects.NineSlice,
  w: number,
  h: number,
): void {
  box.setSize(Math.ceil(w / UNIT), Math.ceil(h / UNIT));
}

/** The clock panel (nine slice, 8 art pixel edges). */
export function clockBox(
  scene: Phaser.Scene,
  x: number,
  y: number,
  w: number,
  h: number,
  unit: number = UNIT,
): Phaser.GameObjects.NineSlice {
  return nine(scene, "ui-clock", x, y, w, h, unit);
}

/** An energy or health bar's frame: a tall well with a vellum plate at its foot. */
export function energyFrame(
  scene: Phaser.Scene,
  x: number,
  y: number,
  w: number,
  h: number,
  unit: number,
): Phaser.GameObjects.NineSlice {
  return nine(scene, "ui-energy-frame", x, y, w, h, unit);
}

/** A menu tab's width in units: sixteen art pixels, a finger wide. */
export const TAB_W = 16 * UNIT;
/** How far an off tab stands below the open one. */
const TAB_DROP = UNIT;
/** The page's fill, as `ui-panel` draws it (cream 3). */
const VELLUM = 0xd9caad;

/**
 * A square icon tab over a panel whose top edge is at `STRIP_H`. The open tab is raised and runs over the
 * panel's rim, so the page goes up into it; the others end at the rim. `key` names the icon,
 * `ui-tabicon-<key>`, drawn at three units a pixel.
 */
export function tab(
  scene: Phaser.Scene,
  x: number,
  key: string,
  on: boolean,
): { hit: Phaser.GameObjects.Rectangle; parts: { destroy(): void }[] } {
  const y = on ? 0 : TAB_DROP;
  const face = nine(
    scene,
    on ? "ui-tab-on" : "ui-tab-off",
    x,
    y,
    TAB_W,
    (on ? STRIP_H + RIM : STRIP_H) - y,
  );
  const pic = scene.add
    .image(x + TAB_W / 2, y + (on ? 28 : 23), `ui-tabicon-${key}`)
    .setScale(3);
  const area = hit(scene, x, 0, TAB_W, STRIP_H);
  // Under the open tab the page has no shaded edge: its vellum runs up into the tab.
  const join = scene.add
    .rectangle(x + 8, STRIP_H + RIM, TAB_W - 16, on ? 8 : 0, VELLUM)
    .setOrigin(0)
    .setVisible(on);
  return { hit: area, parts: [face, pic, area, join] };
}

/**
 * A name plate that ends at `right` (or has its middle there), centred on y, as wide as its name:
 * light words on dark oak.
 */
export function nameplate(
  scene: Phaser.Scene,
  right: number,
  y: number,
  name: string,
  middle = false,
): { destroy(): void }[] {
  const text = scene.add
    .text(0, y - 1, name, { ...TEXT.body, color: INK.light })
    .setOrigin(0.5);
  const w = Math.ceil((text.width + 32) / UNIT) * UNIT;
  const left = middle ? Math.round(right - w / 2) : right - w;
  const plate = nine(scene, "ui-nameplate", left, y - 20, w, 40);
  text.setX(left + w / 2);
  scene.children.moveBelow(plate, text);
  return [plate, text];
}

/** The small round X. 48 units square. */
export function closeButton(
  scene: Phaser.Scene,
  x: number,
  y: number,
  onClick: () => void,
): Phaser.GameObjects.Rectangle {
  const img = scene.add.image(x, y, "ui-close").setOrigin(0).setScale(UNIT);
  const area = hit(scene, x, y, 12 * UNIT, 12 * UNIT);
  area.on("pointerdown", () => img.setTexture("ui-close-pressed"));
  area.on("pointerout", () => img.setTexture("ui-close"));
  area.on("pointerup", () => {
    img.setTexture("ui-close");
    onClick();
  });
  return area;
}

/** Loads the UI font before the game starts. Never rejects: a failure keeps monospace. */
export async function loadUiFont(): Promise<void> {
  try {
    const face = new FontFace(
      "Jersey 10",
      `url(${import.meta.env.BASE_URL}fonts/Jersey10-Regular.ttf)`,
    );
    document.fonts.add(await face.load());
  } catch {
    // Fall back to monospace.
  }
}
