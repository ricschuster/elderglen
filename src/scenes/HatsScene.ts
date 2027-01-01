import Phaser from "phaser";
import { pieceById, type PieceKind, type TailorKind } from "../core/clothes";
import { hatById } from "../core/hats";
import { wearInReach } from "../core/wear";
import { dressedLook, tintHex } from "../core/look";
import { playerLook } from "../core/mirror";
import type { GameState } from "../core/save";
import { frame, hintLine, LIST_BOTTOM } from "./panel";
import { paintFigure, paintPlayer } from "./art";
import { wornShape } from "./pack-worn";
import { STATE_KEY } from "./state";
import { dispatch, followGuest } from "./guestlive";
import { CellGrid, detailPanel } from "./item-grid";
import { linkRow, type LinkRow } from "./link-row";
import { markImage } from "./keyhelp";
import { button, COLOR, inset } from "./ui-kit";
import type { CellLook } from "./ui-items";
import {
  garmentPicture,
  hatPicture,
  hatSheet,
  pictureImage,
  type Picture,
} from "./wear-art";

const TOP = 84;
const COLS = 5;
const PREVIEW_KEY = "hats-preview";
/** The farmer's feet. */
const FEET = { x: 130, y: 376, scale: 8 };

interface Entry {
  kind: TailorKind;
  /** Undefined is no hat. */
  id?: string;
}

/**
 * The hat box (notes 10 and 167): the hats the player owns as a grid beside the farmer, who
 * wears the picked one; shirts and trousers behind their own tab. Opened from the Hats key or
 * button. Hats are only a look (`10_customisation.md`).
 */
export class HatsScene extends Phaser.Scene {
  private state!: GameState;
  private grid!: CellGrid;
  private links!: LinkRow;
  private entries: Entry[] = [];
  private clothes = false;
  private detail: { destroy(): void }[] = [];
  private body!: Phaser.GameObjects.Image;
  private hat!: Phaser.GameObjects.Image;
  private tabs: Phaser.GameObjects.Rectangle[] = [];
  /** Opened from a slot on the pack page, so closing goes back there. */
  private fromPack = false;

  constructor() {
    super("hats");
  }

  init(data?: { from?: "pack" }): void {
    this.fromPack = data?.from === "pack";
    this.scene.settings.data = {}; // a later plain open must not inherit it
    this.state = this.registry.get(STATE_KEY) as GameState;
  }

  create(): void {
    frame(this, "Hats", () => this.close());
    this.clothes = false;
    this.detail = [];
    this.tabs = [];
    inset(this, 44, TOP, 172, 300);
    this.paint({ kind: "hat", id: this.state.wardrobe.worn });
    this.body = this.add
      .image(FEET.x, FEET.y, PREVIEW_KEY, "down-0")
      .setOrigin(0.5, 1)
      .setScale(FEET.scale);
    this.hat = this.add
      .image(FEET.x, FEET.y, this.body.texture.key)
      .setOrigin(0.5, 1)
      .setScale(FEET.scale)
      .setVisible(false);
    this.grid = new CellGrid(this, {
      x: 232,
      y: TOP,
      cols: COLS,
      bottom: 384,
      cells: () => this.cells(),
      onShow: () => this.showPick(),
    });
    const hasClothes = (["shirt", "pants"] as const).some(
      (k) => wearInReach(this.state, k).length > 0,
    );
    if (hasClothes)
      ["Hats", "Clothes"].forEach((text, i) => {
        const x = 232 + i * 136;
        button(this, x, 38, 130, 38, text, () => this.setTab(i === 1));
        this.tabs.push(
          this.add
            .rectangle(x, 38, 130, 38)
            .setOrigin(0)
            .setStrokeStyle(3, COLOR.gold),
        );
      });
    this.links = linkRow(this, 44, 394, 508, [
      { text: "Rings", run: () => this.go("equipment") },
      { text: "Achievements", run: () => this.go("achievements") },
      { text: "Collections", run: () => this.go("collections") },
      { text: "Requests", run: () => this.go("requests", { list: true }) },
    ]);
    hintLine(
      this,
      hasClothes
        ? "Arrows: move   Enter: wear   Tab: clothes   Esc: close"
        : "Arrows: move   Enter: wear   Esc: close",
    );
    const kb = this.input.keyboard;
    kb?.on("keydown-LEFT", () => this.step(-1, 0));
    kb?.on("keydown-RIGHT", () => this.step(1, 0));
    kb?.on("keydown-UP", () => this.step(0, -1));
    kb?.on("keydown-DOWN", () => this.step(0, 1));
    kb?.on("keydown-ENTER", () =>
      this.links.active ? this.links.press() : this.wearShown(),
    );
    if (hasClothes) {
      kb?.addCapture("TAB");
      kb?.on("keydown-TAB", () => this.setTab(!this.clothes));
    }
    followGuest(
      this,
      () => this.refresh(),
      () => {},
    );
    this.refresh();
  }

  private step(dx: number, dy: number): void {
    if (this.links.active) {
      if (dy < 0) this.links.leave();
      else if (dx) this.links.move(dx);
      return;
    }
    const row = Math.floor(this.grid.cursor / COLS);
    this.grid.move(dx, dy);
    if (dy > 0 && Math.floor(this.grid.cursor / COLS) === row)
      this.links.enter();
  }

  private setTab(clothes: boolean): void {
    this.clothes = clothes;
    this.links.leave();
    this.grid.reset();
    // Deferred: the redraw must not run inside the tab button's own press.
    this.time.delayedCall(0, () => this.refresh());
  }

  /** Wear a piece from the pack, or take the worn one off into it; a guest asks the host (notes 53 and 169). */
  private wear(kind: TailorKind, id: string | undefined): void {
    dispatch(this.state, { kind: "wardrobe-wear", piece: kind, id });
    this.refresh();
  }

  private refresh(): void {
    paintPlayer(this, this.state);
    const g = this.state;
    this.entries = this.clothes
      ? (["shirt", "pants"] as const).flatMap((kind) =>
          wearInReach(g, kind).map((id) => ({ kind, id })),
        )
      : [undefined, ...wearInReach(g, "hat")].map((id) => ({
          kind: "hat" as const,
          id,
        }));
    this.tabs.forEach((t, i) => t.setVisible((i === 1) === this.clothes));
    this.grid.draw();
  }

  private isWorn(e: Entry): boolean {
    return this.state.wardrobe.wornOf(e.kind) === e.id;
  }

  private nameOf(e: Entry): string {
    if (e.id === undefined) return "No hat";
    const def =
      e.kind === "hat" ? hatById(e.id) : pieceById(e.kind as PieceKind, e.id);
    return def?.name ?? e.id;
  }

  /** The colour a piece is, dyed or not. */
  private colourOf(e: Entry & { id: string }): string {
    const tint = this.state.wardrobe.tintOf(e.kind, e.id);
    if (tint) return tintHex(tint);
    const def =
      e.kind === "hat" ? hatById(e.id) : pieceById(e.kind as PieceKind, e.id);
    return def?.color ?? "#888888";
  }

  private get look() {
    return playerLook(this.state, this.state.players.localId);
  }

  private picture(e: Entry): Picture | undefined {
    if (e.id === undefined) return undefined;
    const colour = this.colourOf({ kind: e.kind, id: e.id });
    return e.kind === "hat"
      ? hatPicture(this, e.id, colour, this.look.body)
      : garmentPicture(this, e.kind as PieceKind, colour, this.look);
  }

  private cells(): CellLook[] {
    return this.entries.map((e) => ({
      art: (x, y) => {
        const p = this.picture(e);
        const image = p
          ? pictureImage(this, x, y, p, 52)
          : wornShape(this, "hat", x, y, undefined);
        if (this.isWorn(e)) {
          const tick = markImage(this, x + 18, y + 18, "tick", 32);
          image.once("destroy", () => tick.destroy());
        }
        return image as Phaser.GameObjects.Image;
      },
    }));
  }

  /** The farmer as they are, with the piece `e` on. */
  private paint(e: Entry): void {
    const look = { ...dressedLook(this.look, this.state.wardrobe) };
    if (e.kind !== "hat" && e.id !== undefined)
      look[e.kind as PieceKind] = this.colourOf({ kind: e.kind, id: e.id });
    const hat = e.kind === "hat" ? e.id : this.state.wardrobe.worn;
    paintFigure(this, PREVIEW_KEY, look, hat !== undefined);
  }

  private showPick(): void {
    for (const o of this.detail) o.destroy();
    this.detail = [];
    const e = this.entries[this.grid.shown];
    if (!e) return;
    this.paint(e);
    this.body.setTexture(PREVIEW_KEY, "down-0");
    const hat = e.kind === "hat" ? e.id : this.state.wardrobe.worn;
    this.hat.setVisible(hat !== undefined);
    if (hat !== undefined) {
      const cell = hatSheet(
        this,
        hat,
        this.colourOf({ kind: "hat", id: hat }),
        this.look.body,
      );
      this.hat.setTexture(cell.key, "__BASE").setTint(cell.tint);
    }
    const worn = this.isWorn(e);
    const takeOff = worn && e.kind !== "hat";
    this.detail = detailPanel(this, TOP, LIST_BOTTOM, {
      title: this.nameOf(e),
      about: worn
        ? "You are wearing this."
        : e.kind === "shirt"
          ? "A shirt."
          : e.kind === "pants"
            ? "Trousers."
            : "Only a look.",
      art: (x, y) => {
        const p = this.picture(e);
        return p ? [pictureImage(this, x + 32, y + 32, p, 64)] : [];
      },
      button: {
        text: takeOff ? "Take off" : worn ? "Worn" : "Wear",
        enabled: takeOff || !worn,
        run: () => this.wearShown(),
      },
    });
  }

  /** Wear the piece the panel shows; worn clothes come off. */
  private wearShown(): void {
    const e = this.entries[this.grid.shown];
    if (!e) return;
    const worn = this.isWorn(e);
    if (worn && e.kind === "hat") return;
    // Deferred: the redraw destroys the button that may have called this.
    this.time.delayedCall(0, () => this.wear(e.kind, worn ? undefined : e.id));
  }

  private go(key: string, data?: object): void {
    this.scene.stop();
    this.scene.launch(key, data);
  }

  private close(): void {
    this.scene.stop();
    if (this.fromPack) this.scene.launch("menu", { tab: "pack" });
    else this.scene.resume("farm");
  }
}
