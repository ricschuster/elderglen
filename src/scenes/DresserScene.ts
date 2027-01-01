import Phaser from "phaser";
import { isSkirt, pieceById, type PieceKind } from "../core/clothes";
import {
  dresserAt,
  dresserCells,
  ownPieces,
  type DresserRef,
  type OwnPiece,
} from "../core/dresser";
import { gearLines } from "../core/equipment";
import { hatById, wearDef, wearName, wearParts } from "../core/hats";
import { itemTip } from "../core/itemtip";
import { dressedLook, tryOn, tintHex } from "../core/look";
import { playerLook } from "../core/mirror";
import type { GameState } from "../core/save";
import { frame, hintLine, LIST_BOTTOM } from "./panel";
import { iconKey, paintFigure, paintPlayer } from "./art";
import { STATE_KEY } from "./state";
import { closeWhenDone, dispatch, followGuest } from "./guestlive";
import { CellGrid, detailPanel, DETAIL_W, DETAIL_X } from "./item-grid";
import { markImage } from "./keyhelp";
import { button, COLOR, inset, TEXT } from "./ui-kit";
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
const PREVIEW_KEY = "dresser-preview";
/** The farmer's feet. */
const FEET = { x: 130, y: 376, scale: 8 };

/**
 * A dresser's screen (notes 167 and 169): what is in this dresser as a grid beside the farmer,
 * who tries on the picked piece, with Wear and Take out. The other tab holds what the player
 * wears and carries that can be put away. Opened from the dresser in a house.
 */
export class DresserScene extends Phaser.Scene {
  private state!: GameState;
  private ref!: DresserRef;
  private grid!: CellGrid;
  private message!: Phaser.GameObjects.Text;
  private entries: OwnPiece[] = [];
  /** The tab with the player's own things. */
  private own = false;
  private detail: { destroy(): void }[] = [];
  private body!: Phaser.GameObjects.Image;
  private hat!: Phaser.GameObjects.Image;
  private tabs: Phaser.GameObjects.Rectangle[] = [];

  constructor() {
    super("dresser");
  }

  init(data: { mapId: string; x: number; y: number }): void {
    this.ref = { map: data.mapId, x: data.x, y: data.y };
    this.state = this.registry.get(STATE_KEY) as GameState;
  }

  create(): void {
    this.message = frame(this, "Dresser", () => this.close()).message;
    this.own = false;
    this.detail = [];
    this.tabs = [];
    closeWhenDone(this);
    inset(this, 44, TOP, 172, 300);
    this.paint(undefined);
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
    ["In the dresser", "Your things"].forEach((text, i) => {
      const x = 232 + i * 186;
      button(this, x, 38, 180, 38, text, () => this.setTab(i === 1));
      this.tabs.push(
        this.add
          .rectangle(x, 38, 180, 38)
          .setOrigin(0)
          .setStrokeStyle(3, COLOR.gold),
      );
    });
    hintLine(
      this,
      "Arrows: move   Enter: wear or put away   T: take out   Tab: switch   Esc: close",
    );
    const kb = this.input.keyboard;
    kb?.on("keydown-LEFT", () => this.grid.move(-1, 0));
    kb?.on("keydown-RIGHT", () => this.grid.move(1, 0));
    kb?.on("keydown-UP", () => this.grid.move(0, -1));
    kb?.on("keydown-DOWN", () => this.grid.move(0, 1));
    kb?.on("keydown-ENTER", () => this.act(this.own ? "put" : "wear"));
    kb?.on("keydown-T", () => {
      if (!this.own) this.act("take");
    });
    kb?.addCapture("TAB");
    kb?.on("keydown-TAB", () => this.setTab(!this.own));
    followGuest(
      this,
      () => this.refresh(),
      (why) => this.message.setText(why),
    );
    this.refresh();
  }

  private setTab(own: boolean): void {
    this.own = own;
    this.message.setText("");
    this.grid.reset();
    // Deferred: the redraw must not run inside the tab button's own press.
    this.time.delayedCall(0, () => this.refresh());
  }

  private refresh(): void {
    paintPlayer(this, this.state);
    const dresser = dresserAt(this.state, this.ref);
    this.entries = this.own
      ? ownPieces(this.state)
      : dresser
        ? dresserCells(dresser).map((item) => ({ item }))
        : [];
    this.tabs.forEach((t, i) => t.setVisible((i === 1) === this.own));
    this.grid.draw();
  }

  /** Wear or take out the picked piece of the dresser, or put the player's own away. A guest asks the host. */
  private act(what: "wear" | "take" | "put"): void {
    const e = this.entries[this.grid.shown];
    if (!e || (what === "put") !== this.own) return;
    // Deferred: the redraw destroys the button that may have called this.
    this.time.delayedCall(0, () => {
      const why = dispatch(this.state, {
        kind: `dresser-${what}`,
        dresser: this.ref,
        ...(e.slot === undefined ? { item: e.item } : { slot: e.slot }),
      });
      this.message.setText(why && why !== "sent" ? why : "");
      this.refresh();
    });
  }

  private get look() {
    return playerLook(this.state, this.state.players.localId);
  }

  /** The colour a hat or a piece of clothing is, dyed or not. */
  private colourOf(item: string): string {
    const p = wearParts(item)!;
    if (p.tint) return tintHex(p.tint);
    return wearDef(p.kind, p.id)?.color ?? "#888888";
  }

  /** A hat or garment's picture; rings and boots show their item picture. */
  private picture(item: string): Picture | undefined {
    const p = wearParts(item);
    if (!p) return undefined;
    return p.kind === "hat"
      ? hatPicture(this, p.id, this.colourOf(item), this.look.body)
      : garmentPicture(
          this,
          p.kind as PieceKind,
          this.colourOf(item),
          this.look,
          p.id,
        );
  }

  private image(
    x: number,
    y: number,
    item: string,
    size: number,
  ): Phaser.GameObjects.Image {
    const p = this.picture(item);
    if (p) return pictureImage(this, x, y, p, size);
    return this.add
      .image(x, y, iconKey(item) ?? "__MISSING")
      .setDisplaySize(size, size);
  }

  private cells(): CellLook[] {
    return this.entries.map((e) => ({
      art: (x, y) => {
        const image = this.image(x, y, e.item, 52);
        if (e.slot !== undefined) {
          const tick = markImage(this, x + 18, y + 18, "tick", 32);
          image.once("destroy", () => tick.destroy());
        }
        return image;
      },
    }));
  }

  /** The farmer as they are, with the hat or clothing `item` on. */
  private paint(item: string | undefined): string | undefined {
    const worn = dressedLook(this.look, this.state.wardrobe);
    const p = item === undefined ? undefined : wearParts(item);
    const look =
      p && p.kind !== "hat"
        ? tryOn(worn, p.kind, p.id, this.colourOf(item!))
        : worn;
    const hat = p?.kind === "hat" ? item : this.state.wardrobe.wornItem("hat");
    paintFigure(this, PREVIEW_KEY, look, hat && wearParts(hat)?.id);
    return hat;
  }

  private nameOf(item: string): string {
    const p = wearParts(item);
    if (!p) return itemTip(item).name;
    const def =
      p.kind === "hat" ? hatById(p.id) : pieceById(p.kind as PieceKind, p.id);
    return wearName(item) ?? def?.name ?? item;
  }

  private aboutOf(e: OwnPiece): string {
    const lines = gearLines(e.item);
    const kind = wearParts(e.item)?.kind;
    const what =
      kind === "hat"
        ? "A hat."
        : kind === "shirt"
          ? "A shirt."
          : kind === "pants"
            ? isSkirt(wearParts(e.item)?.id)
              ? "A skirt."
              : "Trousers."
            : undefined;
    return [
      ...(e.slot === undefined ? [] : ["You are wearing this."]),
      ...(what ? [what] : lines),
    ].join("\n");
  }

  private showPick(): void {
    for (const o of this.detail) o.destroy();
    this.detail = [];
    const e = this.entries[this.grid.shown];
    const hat = this.paint(e?.item);
    this.body.setTexture(PREVIEW_KEY, "down-0");
    this.hat.setVisible(hat !== undefined);
    if (hat !== undefined) {
      const cell = hatSheet(
        this,
        wearParts(hat)!.id,
        this.colourOf(hat),
        this.look.body,
      );
      this.hat.setTexture(cell.key, "__BASE").setTint(cell.tint);
    }
    if (!e) {
      this.detail = [
        this.add.text(
          232,
          TOP + 12,
          this.own
            ? "You have no hats, clothes, rings or boots."
            : "Hats, clothes, rings and boots go in here.",
          { ...TEXT.body, wordWrap: { width: 600 } },
        ),
      ];
      return;
    }
    this.detail = detailPanel(this, TOP, LIST_BOTTOM, {
      title: this.nameOf(e.item),
      about: this.aboutOf(e),
      aboutLines: 9,
      art: (x, y) => [this.image(x + 32, y + 32, e.item, 64)],
    });
    const x = DETAIL_X + 16;
    const w = DETAIL_W - 32;
    const half = (w - 8) / 2;
    const add = (
      left: number,
      width: number,
      text: string,
      run: () => void,
    ) => {
      this.detail.push(
        button(this, left, LIST_BOTTOM - 56, width, 44, text, run),
      );
    };
    if (this.own) add(x, w, "Put away", () => this.act("put"));
    else {
      add(x, half, "Wear", () => this.act("wear"));
      add(x + half + 8, half, "Take out", () => this.act("take"));
    }
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
