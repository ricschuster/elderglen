import Phaser from "phaser";
import { respawnAreaForage } from "../core/areas";
import { dateOf } from "../core/calendar";
import { FARM_TYPES } from "../core/farmtypes";
import {
  BOOT_COLOURS,
  canStart,
  cleanName,
  DEFAULT_LOOK,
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
  withBody,
} from "../core/look";
import { startGame } from "../core/toolbar";
import { maps } from "../content/maps";
import { paintLook } from "./art";
import { PLAYER_BODY_KEY } from "./art-body";
import { PLAYER_KEY } from "./placeholder-textures";
import { nightSave } from "./storage";
import { STATE_KEY } from "./state";
import { TEXT } from "./ui-kit";

const DIRS = ["down", "right", "up", "left"] as const;
const X0 = 500; // right half: label column
const X1 = 612; // right half: controls
const ROW_H = 27;
const TOP = 50;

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
 * Hairstyle, accessory and garment pickers go in the look rows (after Boots) once more than one
 * of each is drawn.
 */
export class CreatorScene extends Phaser.Scene {
  private look: PlayerLook = DEFAULT_LOOK;
  private farm = 0;
  private rows: Row[] = [];
  private buttons: Phaser.GameObjects.Rectangle[] = [];
  private focus = 0;
  private dir = 0;
  private turner?: Phaser.Time.TimerEvent;
  private sprite?: Phaser.GameObjects.Image;
  private pet?: Phaser.GameObjects.Rectangle;
  private petInitial?: Phaser.GameObjects.Text;
  private perk?: Phaser.GameObjects.Text;
  private okBox?: Phaser.GameObjects.Rectangle;
  private okText?: Phaser.GameObjects.Text;

  constructor() {
    super("creator");
  }

  init(): void {
    this.look = { ...DEFAULT_LOOK, pet: { ...DEFAULT_LOOK.pet } };
    this.farm = 0;
    this.rows = [];
    this.buttons = [];
    this.sliders = [];
    this.dragging = undefined;
    this.focus = 0;
    this.dir = 0;
  }

  create(): void {
    this.add.text(30, 14, "New game", { ...TEXT.title, color: "#ffe9a0" });
    this.add
      .rectangle(240, 270, 400, 400, 0x4e8f46, 1)
      .setStrokeStyle(3, 0xffffff, 0.4);
    paintLook(this, PLAYER_KEY, this.look);
    this.sprite = this.add
      .image(220, 360, PLAYER_BODY_KEY, "down-0")
      .setOrigin(0.5, 1)
      .setScale(4)
      .setInteractive({ useHandCursor: true })
      .on("pointerdown", () => this.turn());
    this.pet = this.add.rectangle(330, 340, 40, 40, 0xd9a05b, 1);
    this.petInitial = this.add
      .text(330, 340, "C", { ...TEXT.body, color: "#000000" })
      .setOrigin(0.5);
    this.add
      .text(240, 400, "Tap to turn", { ...TEXT.body, color: "#ffffffcc" })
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
    this.textRow("Favourite", y(), "favourite", "A favourite thing");
    this.strip(
      "People",
      y(),
      PEOPLES.map((p) => ({ label: p[0]!.toUpperCase() + p.slice(1) })),
      () => PEOPLES.indexOf(peopleOf(this.look.body)),
      (i) =>
        this.set(
          withBody(this.look, bodyOf(PEOPLES[i]!, isFemale(this.look.body))),
        ),
      60,
    );
    this.strip(
      "Body",
      y(),
      [{ label: "Female" }, { label: "Male" }],
      () => (isFemale(this.look.body) ? 0 : 1),
      (i) =>
        this.set(
          withBody(this.look, bodyOf(peopleOf(this.look.body), i === 0)),
        ),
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
    this.colourRow("Eyes", y(), "eyes");
    this.colourRow("Shirt", y(), "shirt");
    this.colourRow("Trousers", y(), "pants");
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
      60,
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
    this.perk = this.add.text(X1, TOP + n * ROW_H - 4, "", {
      ...TEXT.body,
      color: "#d8e8c8",
      wordWrap: { width: 330 },
    });

    this.button(560, 505, "Random", 0x6a5a8a, () =>
      this.set(randomLook(this.look, Math.random)),
    );
    const ok = this.button(720, 505, "OK", 0x3f7d3a, () => this.confirm());
    this.okBox = ok.box;
    this.okText = ok.label;
    this.button(880, 505, "Back", 0x4a5a7a, () => this.back());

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
    this.sprite?.setFrame(`${DIRS[this.dir]}-0`);
  }

  private refreshAll(): void {
    paintLook(this, PLAYER_KEY, this.look);
    this.sprite?.setFrame(`${DIRS[this.dir]}-0`);
    const coat = PET_COATS[this.look.pet.kind][this.look.pet.coat];
    this.pet?.setFillStyle(Phaser.Display.Color.HexStringToColor(coat).color);
    this.petInitial?.setText(this.look.pet.kind[0]!.toUpperCase());
    this.perk?.setText(FARM_TYPES[this.farm]?.perk ?? "");
    for (const r of this.rows) r.refresh();
    const ready = canStart(this.look);
    this.okBox?.setFillStyle(ready ? 0x3f7d3a : 0x3a3a3a);
    this.okText?.setAlpha(ready ? 1 : 0.5);
    this.rows.forEach((r, i) =>
      r.frame.setStrokeStyle(2, 0xffe9a0, i === this.focus ? 1 : 0),
    );
    this.buttons.forEach((b, i) =>
      b.setStrokeStyle(
        i + this.rows.length === this.focus ? 4 : 2,
        i + this.rows.length === this.focus ? 0xffe9a0 : 0xffffff,
        i + this.rows.length === this.focus ? 1 : 0.8,
      ),
    );
  }

  private rowFrame(y: number, label: string): Row["frame"] {
    this.add.text(X0, y - 9, label, { ...TEXT.body, color: "#ffffff" });
    const index = this.rows.length;
    return this.add
      .rectangle(X0 - 6, y - 12, 448, ROW_H - 2, 0xffffff, 0.05)
      .setOrigin(0, 0)
      .setStrokeStyle(2, 0xffe9a0, 0)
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
    const text = this.add.text(X1, y - 9, "", { ...TEXT.body });
    const index = this.rows.length;
    frame.on("pointerdown", (p: Phaser.Input.Pointer) => {
      // Touch: the browser's own prompt raises the on-screen keyboard.
      if (!p.wasTouch || typeof window.prompt !== "function") return;
      const v = window.prompt(label, this.look[field]);
      if (v !== null) this.set({ ...this.look, [field]: cleanName(v) });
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
          .setColor(v ? "#ffffff" : "#ffffff88");
      },
    });
  }

  private strip(
    label: string,
    y: number,
    items: { label?: string; i?: number }[],
    get: () => number,
    pick: (i: number) => void,
    w: number,
    colour?: (i: number) => string | undefined,
  ): void {
    const frame = this.rowFrame(y, label);
    const cells = items.map((it, i) => {
      const x = X1 + i * (w + 4);
      const box = this.add
        .rectangle(x, y - 10, w, ROW_H - 6, 0x2a3a2a, 1)
        .setOrigin(0, 0)
        .setInteractive({ useHandCursor: true })
        .on("pointerdown", () => {
          this.focus = this.rows.indexOf(row);
          pick(i);
        });
      const t = it.label
        ? this.add
            .text(x + w / 2, y + 2, it.label, {
              ...TEXT.small,
              color: "#ffffff",
            })
            .setOrigin(0.5)
        : undefined;
      return { box, t, i };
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
          if (hex)
            c.box.setFillStyle(
              Phaser.Display.Color.HexStringToColor(hex).color,
            );
          else c.box.setFillStyle(c.i === sel ? 0x4f7a4f : 0x2a3a2a);
          c.box.setStrokeStyle(2, 0xffe9a0, c.i === sel ? 1 : 0);
        }
      },
    };
    this.rows.push(row);
  }

  private colourRow(
    label: string,
    y: number,
    field: "hair" | "eyes" | "shirt" | "pants",
  ): void {
    const frame = this.rowFrame(y, label);
    const swatch = this.add
      .rectangle(X1, y - 10, 24, ROW_H - 6, 0)
      .setOrigin(0, 0);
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
          set(b.c, (p.x - b.x) / BAR_W);
    });
    for (const b of bars)
      this.add
        .rectangle(b.x, y - 10, BAR_W, ROW_H - 6, 0, 0.001)
        .setOrigin(0, 0)
        .setInteractive({ useHandCursor: true })
        .on("pointerdown", (p: Phaser.Input.Pointer) => {
          this.focus = this.rows.indexOf(row);
          this.dragging = { field, c: b.c };
          set(b.c, (p.x - b.x) / BAR_W);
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
          g.fillStyle(0xffffff, 1).fillRect(b.x + f * BAR_W - 2, y - 10, 4, 22);
        }
      },
    };
    this.rows.push(row);
  }

  private sliders: ((p: Phaser.Input.Pointer) => void)[] = [];
  private dragging?: { field: string; c: number };

  private drag(p: Phaser.Input.Pointer): void {
    for (const s of this.sliders) s(p);
  }

  private onKey(e: KeyboardEvent): void {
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
        this.buttons[this.focus - this.rows.length]?.emit("pointerdown");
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
    respawnAreaForage(state, Math.random);
    nightSave(state);
    this.registry.set(STATE_KEY, state);
    this.scene.start("farm");
  }

  private button(
    x: number,
    y: number,
    text: string,
    color: number,
    run: () => void,
  ) {
    const box = this.add
      .rectangle(x, y, 140, 44, color, 1)
      .setStrokeStyle(2, 0xffffff, 0.8)
      .setInteractive({ useHandCursor: true })
      .on("pointerdown", run);
    this.buttons.push(box);
    const label = this.add
      .text(x, y, text, { ...TEXT.body, color: "#ffffff" })
      .setOrigin(0.5);
    return { box, label };
  }
}
