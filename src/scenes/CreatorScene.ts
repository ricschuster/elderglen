import { layWayside } from "../core/wayside";
import Phaser from "phaser";
import { respawnAreaForage } from "../core/areas";
import { dateOf } from "../core/calendar";
import { newGuides } from "../core/guides";
import { FARM_TYPES } from "../core/farmtypes";
import {
  BOOT_COLOURS,
  canStart,
  cleanName,
  DEFAULT_LOOK,
  HAIR_STYLES,
  hexToHsv,
  hsvToHex,
  isFemale,
  bodyOf,
  NAME_MAX,
  PEOPLES,
  PET_COATS,
  PET_KINDS,
  type PlayerLook,
  peopleOf,
  randomLook,
  skinTonesFor,
  startingHair,
  withBody,
} from "../core/look";
import { saveSettings, type Settings } from "../core/bindings";
import { startGame } from "../core/toolbar";
import { maps } from "../content/maps";
import { warmUp } from "./art-options";
import type { BakeAhead } from "./bake-ahead";
import {
  colourPicker,
  type ColourField,
  type ColourPicker,
} from "./colour-picker";
import { paintLook } from "./art";
import { PLAYER_BODY_KEY } from "./art-body";
import { paintPet, PET_SHEET_KEY } from "./art-pet";
import { PLAYER_KEY } from "./placeholder-textures";
import type { NameAsk } from "./NameScene";
import {
  browserSettingsStore,
  loadDeviceSettings,
  nightSave,
  useSlot,
} from "./storage";
import { STATE_KEY } from "./state";
import { footWords, fullPanel } from "./panel";
import { titleBackdrop } from "./title-flow";
import { COLOR, INK, TEXT, button, inset, type UiButton } from "./ui-kit";

const DIRS = ["down", "right", "up", "left"] as const;
const X0 = 468; // right half: label column
const X1 = 566; // right half: controls
const ROW_H = 27;
const TOP = 55;
const CHIP_H = 27;
const CHIP_PAD = 14;
const CHOSEN_TINT = 0xffc94a;
/** Where the preview farmer and pet stand. */
const FEET = 292;
/** Where a row's label and controls stand; the Hints row is under the preview, not in the column. */
interface Place {
  x: number;
  controls: number;
  w: number;
}
const COLUMN: Place = { x: X0, controls: X1, w: 436 };
const UNDER_PREVIEW: Place = { x: 62, controls: 284, w: 380 };
const START_HINT = "Name yourself and your farm, then press OK.";

interface Row {
  y: number;
  frame: Phaser.GameObjects.Rectangle;
  /** Keyboard: true when the key was used. */
  key(e: KeyboardEvent): boolean;
  refresh(): void;
}

/**
 * The new game screen (`docs/design/121_new_game_screen.md`): a live preview on the left, the
 * names, the look, the pet and the farm type on the right, Random, OK and Back below. Mouse,
 * touch and keyboard (Up, Down or Tab move between rows; Left and Right change a row; type
 * into a text row) all reach every row. It starts a game as the old farm choice did.
 *
 * Accessory and garment pickers go in the look rows (after Boots) once more than one of each is
 * drawn. The Hints row is a setting of the device, not of the farm (note 150).
 */
export class CreatorScene extends Phaser.Scene {
  private look: PlayerLook = DEFAULT_LOOK;
  private farm = 0;
  /** Until the player picks a hairstyle, Female and Male each bring their own. */
  private hairPicked = false;
  private settings!: Settings;
  private warm?: BakeAhead;
  /** Open over the page on touch: the bars of a colour row, finger sized. */
  private picker: ColourPicker | undefined;
  private rows: Row[] = [];
  /** The three buttons below: a gold ring for the keyboard cursor and the action. */
  private buttons: { ring: Phaser.GameObjects.Rectangle; run: () => void }[] =
    [];
  private focus = 0;
  private dir = 0;
  private turner?: Phaser.Time.TimerEvent;
  private sprite?: Phaser.GameObjects.Image;
  private pet?: Phaser.GameObjects.Image;
  private perk?: Phaser.GameObjects.Text;
  private ok?: UiButton;
  /** What is still missing before OK works. */
  private hint?: Phaser.GameObjects.Text;

  constructor() {
    super("creator");
  }

  /** The empty slot the new farm goes into. It is taken with OK: until then Continue keeps its farm. */
  private slot?: number;

  init(data: { slot?: number }): void {
    this.slot = data.slot;
    this.look = { ...DEFAULT_LOOK, pet: { ...DEFAULT_LOOK.pet } };
    this.farm = 0;
    this.hairPicked = false;
    this.settings = loadDeviceSettings();
    this.rows = [];
    this.buttons = [];
    this.sliders = [];
    this.dragging = undefined;
    this.picker = undefined;
    this.focus = 0;
    this.dir = 0;
  }

  update(): void {
    this.warm?.step("resting");
  }

  create(): void {
    // The first maps are painted while the player chooses (note 147 W3).
    this.warm = warmUp(this, startGame());
    titleBackdrop(this);
    fullPanel(this);
    this.add.text(60, 50, "New game", TEXT.title);
    inset(this, 56, 92, 384, 256);
    // The preview ground is world art, a patch of meadow in the well.
    this.add.rectangle(248, 220, 360, 232, 0x4e8f46, 1);
    paintLook(this, PLAYER_KEY, this.look);
    this.sprite = this.add
      .image(210, FEET, PLAYER_BODY_KEY, "down-0")
      .setOrigin(0.5, 1)
      .setScale(4)
      .setInteractive({ useHandCursor: true })
      .on("pointerdown", () => this.turn());
    paintPet(this, this.look.pet);
    this.pet = this.add
      .image(330, FEET, PET_SHEET_KEY, "down-0")
      .setOrigin(0.5, 1)
      .setScale(4);
    this.add
      .text(248, 318, footWords("Tap to turn"), {
        ...TEXT.body,
        color: INK.light,
        stroke: INK.outline,
        strokeThickness: 4,
      })
      .setOrigin(0.5);
    this.turner = this.time.addEvent({
      delay: 1200,
      loop: true,
      callback: () => this.turn(),
    });

    let n = 0;
    const y = () => TOP + n++ * ROW_H;
    this.textRow("Name", y(), "name", "Your name");
    this.textRow("Farm name", y(), "farmName", "Your farm");
    this.textRow("Favorite", y(), "favourite", "A favorite thing");
    this.strip(
      "People",
      y(),
      PEOPLES.map((p) => ({
        label: p === "halfling" ? "Brimmer" : p[0]!.toUpperCase() + p.slice(1),
      })),
      () => PEOPLES.indexOf(peopleOf(this.look.body)),
      (i) =>
        this.set(
          withBody(this.look, bodyOf(PEOPLES[i]!, isFemale(this.look.body))),
        ),
      0,
    );
    this.strip(
      "Body",
      y(),
      [{ label: "Female" }, { label: "Male" }],
      () => (isFemale(this.look.body) ? 0 : 1),
      (i) => this.setBody(i === 0),
      60,
    );
    this.strip(
      "Skin",
      y(),
      Array.from({ length: 8 }, (_, i) => ({ i })),
      () => skinTonesFor(this.look.body).indexOf(this.look.skin),
      (i) => this.set({ ...this.look, skin: skinTonesFor(this.look.body)[i]! }),
      30,
      (i) => skinTonesFor(this.look.body)[i],
    );
    this.colourRow("Hair", y(), "hair");
    this.hairRow("Hairstyle", y());
    this.colourRow("Eyes", y(), "eyes");
    this.colourRow("Shirt", y(), "shirt");
    this.colourRow("Pants", y(), "pants");
    this.strip(
      "Boots",
      y(),
      BOOT_COLOURS.map((_, i) => ({ i })),
      () => BOOT_COLOURS.indexOf(this.look.boots),
      (i) => this.set({ ...this.look, boots: BOOT_COLOURS[i]! }),
      30,
      (i) => BOOT_COLOURS[i],
    );
    this.strip(
      "Pet",
      y(),
      PET_KINDS.map((k) => ({ label: k[0]!.toUpperCase() + k.slice(1) })),
      () => PET_KINDS.indexOf(this.look.pet.kind),
      (i) =>
        this.set({
          ...this.look,
          pet: { ...this.look.pet, kind: PET_KINDS[i]! },
        }),
      70,
    );
    this.strip(
      "Coat",
      y(),
      [0, 1, 2].map((i) => ({ i })),
      () => this.look.pet.coat,
      (i) =>
        this.set({
          ...this.look,
          pet: { ...this.look.pet, coat: i as 0 | 1 | 2 },
        }),
      30,
      (i) => PET_COATS[this.look.pet.kind][i],
    );
    this.strip(
      "Farm",
      y(),
      FARM_TYPES.map((t) => ({ label: t.name })),
      () => this.farm,
      (i) => {
        this.farm = i;
        this.refreshAll();
      },
      100,
    );
    this.strip(
      "Hints for new players",
      372,
      [{ label: "Off" }, { label: "On" }],
      () => (this.settings.hints ? 1 : 0),
      (i) => {
        this.settings.hints = i === 1;
        saveSettings(browserSettingsStore, this.settings);
        this.refreshAll();
      },
      60,
      undefined,
      UNDER_PREVIEW,
    );
    this.add.text(
      62,
      386,
      "Shows your next goal and lights the way.",
      TEXT.small,
    );
    this.perk = this.add.text(62, 416, "", {
      ...TEXT.small,
      wordWrap: { width: 380 },
    });

    this.hint = this.add
      .text(60, 476, "", { ...TEXT.body, color: INK.gold })
      .setOrigin(0, 0.5);

    this.button(536, 476, "Random", () =>
      this.set(randomLook(this.look, Math.random)),
    );
    this.ok = this.button(680, 476, "OK", () => this.confirm());
    this.button(824, 476, "Back", () => this.back());

    // The browser's own event, not Phaser's frame queue: fast typing queues several keys a frame.
    const onKey = (e: KeyboardEvent) => this.onKey(e);
    window.addEventListener("keydown", onKey);
    this.events.once("shutdown", () =>
      window.removeEventListener("keydown", onKey),
    );
    this.input.on("pointermove", (p: Phaser.Input.Pointer) => this.drag(p));
    this.events.once("shutdown", () => this.turner?.remove());
    this.refreshAll();
  }

  private set(look: PlayerLook): void {
    this.look = look;
    this.refreshAll();
  }

  private turn(): void {
    this.dir = (this.dir + 1) % DIRS.length;
    this.turner?.reset({
      delay: 1200,
      loop: true,
      callback: () => this.turn(),
    });
    this.face();
  }

  /** Turn the farmer and the pet. The pet's sheet has no left cells: left is right, mirrored. */
  private face(): void {
    const dir = DIRS[this.dir]!;
    this.sprite?.setFrame(`${dir}-0`);
    this.pet
      ?.setFrame(`${dir === "left" ? "right" : dir}-0`)
      .setFlipX(dir === "left");
  }

  private setBody(female: boolean): void {
    const look = withBody(this.look, bodyOf(peopleOf(this.look.body), female));
    if (!this.hairPicked) look.hairStyle = startingHair(look.body);
    this.set(look);
  }

  private openPicker(field: ColourField): void {
    // The farmer and the pet step up, clear of the picker.
    for (const o of [this.sprite, this.pet]) o?.setY(FEET - 16);
    this.picker ??= colourPicker(
      this,
      field,
      () => this.look[field],
      (hex) => this.set({ ...this.look, [field]: hex }),
      () => this.closePicker(),
    );
  }

  private closePicker(): void {
    this.picker?.close();
    this.picker = undefined;
    for (const o of [this.sprite, this.pet]) o?.setY(FEET);
  }

  private refreshAll(): void {
    paintLook(this, PLAYER_KEY, this.look);
    paintPet(this, this.look.pet);
    this.face();
    for (const r of this.rows) r.refresh();
    this.picker?.refresh();
    const ready = canStart(this.look);
    this.ok?.setDisabled(!ready);
    this.perk?.setText(FARM_TYPES[this.farm]?.perk ?? "");
    this.hint?.setText(ready ? "" : START_HINT);
    this.rows.forEach((r, i) =>
      r.frame.setStrokeStyle(2, COLOR.gold, i === this.focus ? 1 : 0),
    );
    this.buttons.forEach((b, i) =>
      b.ring.setStrokeStyle(
        3,
        COLOR.gold,
        i + this.rows.length === this.focus ? 1 : 0,
      ),
    );
  }

  private rowFrame(y: number, label: string, at = COLUMN): Row["frame"] {
    if (this.rows.length === 0) inset(this, X0 - 12, 41, 452, 15 * ROW_H + 8);
    this.add.text(at.x, y - 9, label, TEXT.body);
    const index = this.rows.length;
    return this.add
      .rectangle(at.x - 6, y - 12, at.w, ROW_H - 2, COLOR.gold, 0)
      .setOrigin(0, 0)
      .setStrokeStyle(2, COLOR.gold, 0)
      .setInteractive()
      .on("pointerdown", () => {
        this.focus = index;
        this.refreshAll();
      });
  }

  private textRow(
    label: string,
    y: number,
    field: "name" | "farmName" | "favourite",
    placeholder: string,
  ): void {
    const frame = this.rowFrame(y, label);
    const text = this.add.text(X1, y - 9, "", TEXT.body);
    const index = this.rows.length;
    frame.on("pointerdown", (p: Phaser.Input.Pointer) => {
      if (p.wasTouch) this.askFor(label, field);
    });
    this.rows.push({
      y,
      frame,
      key: (e) => {
        const v = this.look[field];
        if (e.key === "Backspace")
          this.set({ ...this.look, [field]: v.slice(0, -1) });
        else if (
          e.key.length === 1 &&
          v.length < NAME_MAX &&
          !e.ctrlKey &&
          !e.metaKey
        )
          this.set({ ...this.look, [field]: v + e.key });
        else return false;
        return true;
      },
      refresh: () => {
        const v = this.look[field];
        const on = this.focus === index;
        text
          .setText(v ? v + (on ? "|" : "") : on ? "|" : placeholder)
          .setColor(v ? INK.ink : INK.inkSoft);
      },
    });
  }

  /** Touch: the game's own letter keys, as for a pet (the tablet's plain box took two taps to raise its keyboard). */
  private askFor(
    label: string,
    field: "name" | "farmName" | "favourite",
  ): void {
    const ask: NameAsk = {
      title: label,
      value: this.look[field],
      back: this.scene.key,
      done: (next) => {
        if (next !== null) this.set({ ...this.look, [field]: cleanName(next) });
      },
    };
    this.scene.launch("name-horse", { ask });
    this.scene.pause();
  }

  private strip(
    label: string,
    y: number,
    items: { label?: string; i?: number }[],
    get: () => number,
    pick: (i: number) => void,
    w: number,
    colour?: (i: number) => string | undefined,
    at = COLUMN,
  ): void {
    const frame = this.rowFrame(y, label, at);
    let next = at.controls;
    const cells = items.map((it, i) => {
      // A width of 0 sizes each button to its own word.
      const cw = w || this.wordWidth(it.label!) + CHIP_PAD;
      const x = next;
      next += cw + 4;
      const choose = () => {
        this.focus = this.rows.indexOf(row);
        pick(i);
      };
      // Label chips are kit buttons; colour chips are data swatches with an ink edge.
      const swatch = it.label
        ? undefined
        : this.add
            .rectangle(x, y - 10, cw, CHIP_H - 4, 0)
            .setOrigin(0, 0)
            .setStrokeStyle(2, COLOR.ink, 1)
            .setInteractive({ useHandCursor: true })
            .on("pointerdown", choose);
      const face = it.label
        ? button(this, x, y - 12, cw, CHIP_H, it.label, choose).face
        : undefined;
      const ring = this.add
        .rectangle(
          x,
          it.label ? y - 12 : y - 10,
          cw,
          it.label ? CHIP_H : CHIP_H - 4,
        )
        .setOrigin(0, 0)
        .setStrokeStyle(3, COLOR.gold, 0);
      return { swatch, ring, face, i };
    });
    const row: Row = {
      y,
      frame,
      key: (e) => {
        const d = e.key === "ArrowLeft" ? -1 : e.key === "ArrowRight" ? 1 : 0;
        if (!d) return false;
        pick((get() + d + items.length) % items.length);
        return true;
      },
      refresh: () => {
        const sel = get();
        for (const c of cells) {
          const hex = colour?.(c.i);
          if (hex && c.swatch)
            c.swatch.setFillStyle(
              Phaser.Display.Color.HexStringToColor(hex).color,
            );
          // The chosen word button is gold all over: the thin ring alone was easy to miss.
          c.face?.setTint(c.i === sel ? CHOSEN_TINT : 0xffffff);
          c.ring.setStrokeStyle(3, COLOR.gold, c.i === sel ? 1 : 0);
        }
      },
    };
    this.rows.push(row);
  }

  private wordWidth(word: string): number {
    const t = this.add.text(0, 0, word, TEXT.body);
    const w = Math.ceil(t.width);
    t.destroy();
    return w;
  }

  /** One hairstyle at a time, by name: a step back, the name and its number, a step on. */
  private hairRow(label: string, y: number): void {
    const frame = this.rowFrame(y, label);
    const step = (d: number) => {
      const n = HAIR_STYLES.length;
      const at = HAIR_STYLES.findIndex((s) => s.id === this.look.hairStyle);
      this.hairPicked = true;
      this.set({ ...this.look, hairStyle: HAIR_STYLES[(at + d + n) % n]!.id });
    };
    const press = (d: number) => () => {
      this.focus = this.rows.indexOf(row);
      step(d);
    };
    const W = 60;
    const NAME_W = 192;
    button(this, X1, y - 12, W, CHIP_H, "<", press(-1));
    button(this, X1 + W + NAME_W, y - 12, W, CHIP_H, ">", press(1));
    const name = this.add
      .text(X1 + W + NAME_W / 2, y + 1, "", TEXT.body)
      .setOrigin(0.5);
    const row: Row = {
      y,
      frame,
      key: (e) => {
        const d = e.key === "ArrowLeft" ? -1 : e.key === "ArrowRight" ? 1 : 0;
        if (d) step(d);
        return d !== 0;
      },
      refresh: () => {
        const at = HAIR_STYLES.findIndex((s) => s.id === this.look.hairStyle);
        name.setText(`${at + 1}. ${HAIR_STYLES[at]?.name ?? ""}`);
      },
    };
    this.rows.push(row);
  }

  private colourRow(label: string, y: number, field: ColourField): void {
    const frame = this.rowFrame(y, label);
    const swatch = this.add
      .rectangle(X1, y - 10, 24, CHIP_H - 4, 0)
      .setOrigin(0, 0)
      .setStrokeStyle(2, COLOR.ink, 1);
    // By finger the little bars are too small to aim at: a touch anywhere on the row opens the big ones.
    const byTouch = (p: Phaser.Input.Pointer): boolean => {
      if (p.wasTouch) this.openPicker(field);
      return p.wasTouch;
    };
    frame.on("pointerdown", byTouch);
    swatch.setInteractive().on("pointerdown", byTouch);
    const g = this.add.graphics();
    const BAR_W = 88;
    const bars = [0, 1, 2].map((c) => ({ c, x: X1 + 34 + c * (BAR_W + 8) }));
    const set = (c: number, f: number) => {
      const hsv = hexToHsv(this.look[field]);
      f = Phaser.Math.Clamp(f, 0, 1);
      if (c === 0) hsv.h = f * 360;
      else if (c === 1) hsv.s = f;
      else hsv.v = f;
      this.set({ ...this.look, [field]: hsvToHex(hsv) });
    };
    this.sliders.push((p) => {
      for (const b of bars)
        if (
          p.isDown &&
          this.dragging?.field === field &&
          this.dragging.c === b.c
        )
          set(b.c, (this.menuX(p) - b.x) / BAR_W);
    });
    for (const b of bars)
      this.add
        .rectangle(b.x, y - 10, BAR_W, CHIP_H - 4, 0, 0.001)
        .setOrigin(0, 0)
        .setInteractive({ useHandCursor: true })
        .on("pointerdown", (p: Phaser.Input.Pointer) => {
          this.focus = this.rows.indexOf(row);
          if (byTouch(p)) return this.refreshAll();
          this.dragging = { field, c: b.c };
          set(b.c, (this.menuX(p) - b.x) / BAR_W);
        });
    this.input.on("pointerup", () => (this.dragging = undefined));
    const row: Row = {
      y,
      frame,
      key: (e) => {
        const d = e.key === "ArrowLeft" ? -1 : e.key === "ArrowRight" ? 1 : 0;
        if (!d) return false;
        const hsv = hexToHsv(this.look[field]);
        // Left and Right turn the hue; Shift steps the value, Alt the saturation.
        if (e.shiftKey) hsv.v = Phaser.Math.Clamp(hsv.v + d * 0.05, 0, 1);
        else if (e.altKey) hsv.s = Phaser.Math.Clamp(hsv.s + d * 0.05, 0, 1);
        else hsv.h = (hsv.h + d * 10 + 360) % 360;
        this.set({ ...this.look, [field]: hsvToHex(hsv) });
        return true;
      },
      refresh: () => {
        const hsv = hexToHsv(this.look[field]);
        swatch.setFillStyle(
          Phaser.Display.Color.HexStringToColor(this.look[field]).color,
        );
        g.clear();
        for (const b of bars) {
          const steps = 12;
          for (let k = 0; k < steps; k++) {
            const f = (k + 0.5) / steps;
            const col =
              b.c === 0
                ? hsvToHex({ h: f * 360, s: 0.8, v: 0.9 })
                : b.c === 1
                  ? hsvToHex({ h: hsv.h, s: f, v: Math.max(hsv.v, 0.4) })
                  : hsvToHex({ h: hsv.h, s: hsv.s, v: f });
            g.fillStyle(Phaser.Display.Color.HexStringToColor(col).color, 1);
            g.fillRect(b.x + (k * BAR_W) / steps, y - 6, BAR_W / steps + 1, 14);
          }
          const f = b.c === 0 ? hsv.h / 360 : b.c === 1 ? hsv.s : hsv.v;
          g.fillStyle(COLOR.ink, 1).fillRect(
            b.x + f * BAR_W - 2,
            y - 10,
            4,
            CHIP_H,
          );
        }
      },
    };
    this.rows.push(row);
  }

  private sliders: ((p: Phaser.Input.Pointer) => void)[] = [];
  private dragging?: { field: string; c: number };

  /** Where the pointer is across the menu box, whatever the window's size. */
  private menuX(p: Phaser.Input.Pointer): number {
    return this.cameras.main.getWorldPoint(p.x, p.y).x;
  }

  private drag(p: Phaser.Input.Pointer): void {
    for (const s of this.sliders) s(p);
  }

  private onKey(e: KeyboardEvent): void {
    if (this.picker) {
      if (e.key === "Escape" || e.key === "Enter") this.closePicker();
      return;
    }
    const n = this.rows.length + this.buttons.length;
    if (e.key === "Escape") return this.back();
    if (e.key === "ArrowDown" || (e.key === "Tab" && !e.shiftKey)) {
      e.preventDefault();
      this.focus = (this.focus + 1) % n;
    } else if (e.key === "ArrowUp" || (e.key === "Tab" && e.shiftKey)) {
      e.preventDefault();
      this.focus = (this.focus - 1 + n) % n;
    } else if (this.focus >= this.rows.length) {
      if (e.key === "Enter" || e.key === " ")
        this.buttons[this.focus - this.rows.length]?.run();
      else if (e.key === "ArrowLeft") this.focus = (this.focus - 1 + n) % n;
      else if (e.key === "ArrowRight") this.focus = (this.focus + 1) % n;
      else return;
    } else if (this.rows[this.focus]?.key(e)) {
      e.preventDefault();
      return;
    } else if (e.key === "Enter") {
      // Enter walks down the rows, and starts the game from the last one.
      this.focus =
        this.focus + 1 < this.rows.length
          ? this.focus + 1
          : this.rows.length + 1;
    } else return;
    this.refreshAll();
  }

  private back(): void {
    this.scene.start("title");
  }

  private confirm(): void {
    if (!canStart(this.look)) return;
    const type = FARM_TYPES[this.farm];
    if (!type) return;
    const look: PlayerLook = {
      ...this.look,
      name: cleanName(this.look.name),
      farmName: cleanName(this.look.farmName),
      favourite: cleanName(this.look.favourite),
    };
    const state = startGame(type.id, Math.random, undefined, look);
    state.forage.respawn(
      dateOf(state.day.clock.day).season,
      maps.get(type.map).forageSpots,
      Math.random,
    );
    layWayside(state, maps.get(type.map));
    respawnAreaForage(state, Math.random);
    // Cuthbert's welcome is owed until it has been seen or skipped (note 148).
    state.story.arrival = true;
    // The first lessons, on new farms only.
    state.lessons = [];
    // And only a farm begun here is called on by the guides.
    state.story.guides = newGuides();
    if (this.slot !== undefined) useSlot(this.slot);
    nightSave(state);
    this.registry.set(STATE_KEY, state);
    this.scene.start("intro");
  }

  /** A kit button centred on (x, y), 128 by 36, with a ring for the keyboard cursor. */
  private button(
    x: number,
    y: number,
    text: string,
    run: () => void,
  ): UiButton {
    const b = button(this, x - 64, y - 18, 128, 36, text, run);
    const ring = this.add
      .rectangle(x - 68, y - 22, 136, 44)
      .setOrigin(0, 0)
      .setStrokeStyle(3, COLOR.gold, 0);
    this.buttons.push({ ring, run });
    return b;
  }
}
