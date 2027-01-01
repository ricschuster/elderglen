import { HAT_HOW } from "../core/hats";
import { withArticle } from "../core/itemwords";
import Phaser from "phaser";
import { paintPlayer } from "./art";
import { isSkirt, pieceById, type TailorKind } from "../core/clothes";
import { CLOTH } from "../core/artisan";
import { bootsById } from "../core/equipment";
import { hatById } from "../core/hats";
import { itemById } from "../core/items";
import { hsvToHex, tintHex } from "../core/look";
import { dressedLook } from "../core/look";
import { playerLook } from "../core/mirror";
import type { GameState } from "../core/save";
import {
  CLOTH_COST,
  POT_COLOURS,
  bootsTailorProblem,
  pieceName,
  potColourOf,
  sewProblem,
  spoolRowOf,
} from "../core/tailoring";
import { BackpackGrid, PACK_COLS, PACK_W } from "./backpack-grid";
import { frame, hintLine } from "./panel";
import { mark, onTap, tipOn } from "./marks";
import { SlotCursor, type Target } from "./slot-cursor";
import { STATE_KEY } from "./state";
import type { Intent } from "../core/protocol";
import { closeWhenDone, dispatch, followGuest } from "./guestlive";
import { button, COLOR, INK, TEXT, type UiButton } from "./ui-kit";
import { itemCell, type CellLook, type ItemCell } from "./ui-items";
import { garmentPicture, hatPicture, pictureImage } from "./wear-art";

const PACK_X = (960 - PACK_W) / 2;
const PACK_Y = 288;
const PIECES: TailorKind[] = ["hat", "shirt", "pants"];
/** The six pots as paint. */
const POT_PAINT: Record<string, number> = {
  red: 0xc0392b,
  orange: 0xe07b24,
  yellow: 0xe8c33a,
  green: 0x4f9a48,
  blue: 0x3f6fb5,
  purple: 0x7d4fa3,
};
const BARS = [
  { key: "h", label: "Colour", max: 360, step: 20 },
  { key: "s", label: "Strength", max: 1, step: 0.1 },
  { key: "v", label: "Light", max: 1, step: 0.1 },
] as const;
const BAR_X = 560;
const BAR_W = 342;

/**
 * The Hatter's sewing machine and dye pots (note 96, note 167). The pack lies below; in `sew`
 * a click puts a thing in the feed or on the spool and the piece it makes is shown; in `dye`
 * the worn piece, the six pots and three colour bars are pictures.
 */
export class TailorScene extends Phaser.Scene {
  private state!: GameState;
  private mode: "sew" | "dye" = "sew";
  private message!: Phaser.GameObjects.Text;
  private grid!: BackpackGrid;
  private cursor!: SlotCursor;
  private drawn: Phaser.GameObjects.GameObject[] = [];
  /** What lies in the feed (cloth or boots) and on the spool. */
  private feed: string | undefined;
  private spool: string | undefined;
  /** The piece picked for dyeing. */
  private piece: TailorKind | undefined;
  /** A pot's item: unset takes the first that stains it, null stands empty. */
  private pots = new Map<string, string | null>();
  private tint = { h: 200, s: 0.6, v: 0.9 };
  private dragging: number | undefined;

  constructor() {
    super("tailor");
  }

  init(data: { mode?: "sew" | "dye" }): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.mode = data.mode ?? "sew";
    this.feed = this.spool = this.piece = this.dragging = undefined;
    this.pots.clear();
    this.drawn = [];
  }

  create(): void {
    const f = frame(
      this,
      this.mode === "sew" ? "Sewing machine" : "Dye pots",
      () => this.close(),
    );
    this.message = f.message.setWordWrapWidth(740);
    hintLine(this, "Arrows: move   Enter: choose   Esc: close");
    this.say(
      this.mode === "sew"
        ? "One cloth in the feed, one item on the spool."
        : "Six items, one for each pot, then pick the color.",
    );
    this.grid = new BackpackGrid(this, this.state, {
      x: PACK_X,
      y: PACK_Y,
      look: (id) => ({ dim: !this.fits(id) }),
      onClick: (i) => this.take(i),
      onHover: (i) => i !== undefined && this.name(i),
    });
    this.cursor = new SlotCursor(this);
    const kb = this.input.keyboard;
    kb?.on("keydown-UP", () => this.cursor.move(0, -1));
    kb?.on("keydown-DOWN", () => this.cursor.move(0, 1));
    kb?.on("keydown-LEFT", () => this.cursor.move(-1, 0));
    kb?.on("keydown-RIGHT", () => this.cursor.move(1, 0));
    kb?.on("keydown-ENTER", () => this.cursor.press());
    kb?.on("keydown-ESC", () => this.close());
    this.input.on("pointermove", (p: Phaser.Input.Pointer) => {
      if (this.dragging !== undefined && p.isDown) this.slide(this.dragging, p);
    });
    this.input.on("pointerup", () => (this.dragging = undefined));
    // A guest's actions go to the host; the screen redraws when its answer arrives (note 108 group 5).
    followGuest(
      this,
      () => this.refresh(),
      (text) => this.say(text),
    );
    closeWhenDone(this);
    this.refresh(this.mode === "sew" ? 1 : 0);
  }

  private say(text: string): void {
    this.message.setText(text);
  }

  /** Send an action through the dispatcher. `done` is the line when it worked; a guest's answer comes later. */
  private act(intent: Intent, done: string): void {
    const why = dispatch(this.state, intent);
    if (why !== "sent") this.say(why ?? done);
    this.refresh();
  }

  private fits(id: string): boolean {
    if (this.mode === "dye") return potColourOf(id) !== undefined;
    return (
      id === CLOTH ||
      spoolRowOf(id) !== undefined ||
      bootsById(id) !== undefined
    );
  }

  private name(index: number): void {
    const id = this.state.inventory.slot(index)?.id;
    if (!id) return;
    const name = itemById(id)?.name ?? bootsById(id)?.name ?? id;
    this.say(
      this.fits(id)
        ? name
        : this.mode === "sew"
          ? `${name}: the machine has no pattern for that.`
          : `${name}: it stains no pot.`,
    );
  }

  /** A click on a backpack slot: the item goes where it belongs. */
  private take(index: number): void {
    const id = this.state.inventory.slot(index)?.id;
    if (!id) return;
    this.name(index);
    if (!this.fits(id)) return;
    if (this.mode === "dye") this.pots.set(potColourOf(id)!, id);
    else if (bootsById(id)) {
      if (this.feed && bootsById(this.feed)) this.spool = id;
      else {
        this.feed = id;
        this.spool = undefined;
      }
    } else if (id === CLOTH) {
      if (this.spool && bootsById(this.spool)) this.spool = undefined;
      this.feed = id;
    } else {
      this.spool = id;
      this.feed = this.state.inventory.count(CLOTH) > 0 ? CLOTH : undefined;
    }
    this.refresh();
  }

  private refresh(start?: number): void {
    paintPlayer(this, this.state);
    for (const o of this.drawn) o.destroy();
    const from = this.children.length;
    const top = this.mode === "sew" ? this.drawSew() : this.drawDye();
    this.drawn = this.children.list.slice(from);
    this.grid.draw(undefined);
    this.cursor.set([...top, ...this.packTargets()], start);
  }

  private packTargets(): Target[][] {
    const rows: Target[][] = [];
    for (let i = 0; i < this.grid.size; i++) {
      (rows[Math.floor(i / PACK_COLS)] ??= []).push({
        ...this.grid.at(i),
        w: 48,
        h: 48,
        run: () => this.take(i),
        seen: () => this.name(i),
      });
    }
    return rows;
  }

  /** A slot with words; a press runs `run`. */
  private place(
    x: number,
    y: number,
    size: number,
    look: CellLook,
    words: string,
    run: () => void,
  ): { cell: ItemCell; target: Target } {
    const cell = itemCell(this, x, y, look, size / 16);
    onTap(cell.hit, run);
    tipOn(cell.hit, words);
    return {
      cell,
      target: { x, y, w: size, h: size, run, seen: () => this.say(words) },
    };
  }

  private label(x: number, y: number, text: string, width = 200): void {
    this.add
      .text(x, y, text, {
        ...TEXT.small,
        align: "center",
        wordWrap: { width },
      })
      .setOrigin(0.5, 0);
  }

  private press(
    x: number,
    y: number,
    w: number,
    text: string,
    enabled: boolean,
    run: () => void,
  ): Target {
    const b: UiButton = button(this, x, y, w, 48, text, run, {
      disabled: !enabled,
    });
    return { x, y, w, h: 48, run: () => enabled && b.hit.active && run() };
  }

  /** A faded question mark in a slot's middle. */
  private unknown(x: number, y: number): Phaser.GameObjects.Image {
    return this.add
      .text(x, y, "?", { ...TEXT.title, color: INK.inkSoft })
      .setOrigin(0.5) as unknown as Phaser.GameObjects.Image;
  }

  private drawSew(): Target[][] {
    const g = this.state;
    const inv = g.inventory;
    if (this.feed && inv.count(this.feed) < 1) this.feed = undefined;
    if (this.spool && inv.count(this.spool) < 1) this.spool = undefined;
    const { feed, spool } = this;
    const boots = feed !== undefined && bootsById(feed) !== undefined;
    const name = (id: string): string =>
      itemById(id)?.name ?? bootsById(id)?.name ?? id;

    // The sewing table, from the Hatter's room art.
    if (this.textures.exists("int-brimmer-sewing-table"))
      this.add.image(112, 160, "int-brimmer-sewing-table").setScale(4);

    const cloth = inv.count(CLOTH);
    const feedPlace = this.place(
      232,
      128,
      64,
      feed ? { item: feed } : { item: CLOTH, dimmed: true },
      feed
        ? name(feed)
        : `The feed: ${CLOTH_COST} cloth, or a pair of boots. You have ${cloth} cloth.`,
      () => {
        this.feed = undefined;
        this.refresh();
      },
    );
    this.label(264, 198, feed ? name(feed) : "Feed", 110);
    this.add.text(336, 160, "+", TEXT.title).setOrigin(0.5);
    const spoolPlace = this.place(
      376,
      128,
      64,
      spool ? { item: spool } : {},
      spool ? name(spool) : "The spool: what picks the piece.",
      () => {
        this.spool = undefined;
        this.refresh();
      },
    );
    this.label(408, 198, spool ? name(spool) : "Spool", 110);
    this.add
      .graphics()
      .fillStyle(COLOR.ink, 1)
      .fillRect(466, 154, 30, 12)
      .fillTriangle(496, 144, 496, 176, 516, 160);

    let look: CellLook = { art: (x, y) => this.unknown(x, y) };
    let words = "Put something on the spool to see what comes out.";
    let under = "";
    let problem: string | undefined = "";
    let sew = (): void => {};
    let pair: ReturnType<typeof bootsById>;
    const row = spool && !boots ? spoolRowOf(spool) : undefined;
    if (row) {
      const item = spool!;
      under = pieceName(row.kind, row.id);
      problem = sewProblem(g, item);
      if (!problem && feed !== CLOTH) problem = "Put cloth in the feed.";
      words = problem ? `${under}. ${problem}` : under;
      look = {
        dimmed: problem !== undefined,
        art: (x, y) => this.wear(x, y, row.kind, row.id, undefined, 72),
      };
      sew = () => {
        this.spool = undefined;
        this.act(
          { kind: "tailor-sew", item },
          `You sew ${withArticle(pieceName(row.kind, row.id).toLowerCase())}.${row.kind === "hat" ? ` ${HAT_HOW}` : ""}`,
        );
      };
    } else if (boots && spool && bootsById(spool)) {
      problem = bootsTailorProblem(g, feed, spool);
      pair = bootsById(spool);
      under = `${bootsById(feed)!.name}, new stats`;
      words = problem ?? under;
      look = { item: feed, dimmed: problem !== undefined };
      sew = () => {
        this.feed = this.spool = undefined;
        this.act({ kind: "tailor-boots", feed, spool }, "You make a new pair.");
      };
    } else if (boots) {
      pair = bootsById(feed);
      words = "Put another pair of boots on the spool.";
    }
    const out = this.place(544, 112, 96, look, words, () => this.say(words));
    this.label(592, 212, under, 180);
    if (pair) {
      const stats = `Defense ${pair.defense}, immunity ${pair.immunity}`;
      mark(this, 650, 130, "shield", stats);
      this.add.text(686, 134, `${pair.defense}  ${pair.immunity}`, TEXT.number);
    }
    if (problem) this.say(problem);
    const action = this.press(750, 136, 140, "Sew", problem === undefined, sew);
    return [[feedPlace.target, spoolPlace.target, out.target, action]];
  }

  /** The picture of a hat or garment in its own colour, or in `colour`. */
  private wear(
    x: number,
    y: number,
    kind: TailorKind,
    id: string,
    colour: string | undefined,
    box: number,
  ): Phaser.GameObjects.Image {
    const w = this.state.wardrobe;
    const tint = w.tintOf(kind, id);
    const paint =
      colour ??
      (tint
        ? tintHex(tint)
        : ((kind === "hat" ? hatById(id) : pieceById(kind, id))?.color ??
          "#888888"));
    const look = dressedLook(
      playerLook(this.state, this.state.players.localId),
      w,
    );
    const picture =
      kind === "hat"
        ? hatPicture(this, id, paint, look.body)
        : garmentPicture(this, kind, paint, look, id);
    return pictureImage(this, x, y, picture, box);
  }

  private drawDye(): Target[][] {
    const g = this.state;
    const w = g.wardrobe;
    const worn = PIECES.filter((k) => w.wornOf(k) !== undefined);
    if (!this.piece || !worn.includes(this.piece)) this.piece = worn[0];
    const piece = this.piece;
    const id = piece ? w.wornOf(piece) : undefined;

    const pieces = PIECES.map((kind, i) => {
      const at = w.wornOf(kind);
      const words = at
        ? `Your ${isSkirt(at) ? "skirt" : kind}: ${pieceName(kind, at)}${w.tintOf(kind, at) ? ", dyed" : ""}`
        : `Wear ${kind === "pants" ? "pants or a skirt" : `a ${kind}`} to dye ${kind === "pants" ? "them" : "it"}.`;
      return this.place(
        48 + i * 76,
        112,
        64,
        {
          selected: at !== undefined && kind === piece,
          art: (x, y) =>
            at ? this.wear(x, y, kind, at, undefined, 48) : this.unknown(x, y),
        },
        words,
        () => {
          if (at) this.piece = kind;
          this.say(words);
          this.refresh();
        },
      ).target;
    });

    this.place(
      300,
      96,
      96,
      {
        art: (x, y) =>
          piece && id
            ? this.wear(x, y, piece, id, hsvToHex(this.tint), 72)
            : this.unknown(x, y),
      },
      piece && id
        ? `${pieceName(piece, id)} in the new color`
        : "Wear a hat, shirt, pants or skirt to dye it",
      () => {},
    );
    this.label(
      348,
      196,
      piece && id ? pieceName(piece, id) : "Nothing to dye",
      150,
    );

    const bars = BARS.map((bar, n): Target[] => {
      const y = 96 + n * 36;
      this.add.text(420, y + 14, bar.label, TEXT.body).setOrigin(0, 0.5);
      const art = this.add.graphics();
      const steps = bar.max / bar.step;
      const cells = bar.key === "h" ? steps : steps + 1;
      for (let k = 0; k < cells; k++) {
        const col = hsvToHex({ ...this.tint, [bar.key]: k * bar.step });
        art
          .fillStyle(Phaser.Display.Color.HexStringToColor(col).color, 1)
          .fillRect(BAR_X + (k * BAR_W) / cells, y, BAR_W / cells + 1, 28);
      }
      const at = Math.round(this.tint[bar.key] / bar.step);
      art
        .lineStyle(3, COLOR.ink, 1)
        .strokeRect(BAR_X + (at * BAR_W) / cells, y - 3, BAR_W / cells, 34);
      this.add
        .zone(BAR_X, y, BAR_W, 32)
        .setOrigin(0)
        .setInteractive()
        .on("pointerdown", (p: Phaser.Input.Pointer) => {
          this.dragging = n;
          this.slide(n, p);
        });
      return [
        {
          x: BAR_X,
          y,
          w: BAR_W,
          h: 28,
          run: () => {},
          step: (d) => this.adjust(n, this.tint[bar.key] + d * bar.step),
        },
      ];
    });

    // The pots, each with the item it would take.
    const used = new Map<string, number>();
    const chosen: (string | undefined)[] = POT_COLOURS.map((colour) => {
      let found = this.pots.get(colour) ?? undefined;
      if (found && g.inventory.count(found) < 1) found = undefined;
      for (
        let i = 0;
        this.pots.get(colour) !== null && !found && i < g.inventory.size;
        i++
      ) {
        const slot = g.inventory.slot(i);
        if (
          slot &&
          potColourOf(slot.id) === colour &&
          slot.count > (used.get(slot.id) ?? 0)
        )
          found = slot.id;
      }
      if (found) used.set(found, (used.get(found) ?? 0) + 1);
      return found;
    });
    const pots = POT_COLOURS.map((colour, i) => {
      const item = chosen[i];
      const x = 48 + i * 64;
      this.add
        .rectangle(x - 4, 218, 56, 56, POT_PAINT[colour] ?? COLOR.ink)
        .setOrigin(0);
      return this.place(
        x,
        222,
        48,
        item ? { item } : { art: (cx, cy) => this.unknown(cx, cy) },
        item
          ? `${colour} pot: ${itemById(item)?.name ?? item}`
          : `The ${colour} pot needs something ${colour}.`,
        () => {
          if (item) this.pots.set(colour, null);
          else this.pots.delete(colour);
          this.refresh();
        },
      ).target;
    });

    const ready = piece !== undefined && chosen.every((c) => c !== undefined);
    const dye = this.press(448, 222, 120, "Dye", ready, () => {
      this.pots.clear();
      this.act(
        {
          kind: "tailor-dye",
          piece: piece!,
          id: id!,
          pots: chosen as string[],
          tint: { ...this.tint },
        },
        "The color takes.",
      );
    });
    const dyed = piece !== undefined && w.tintOf(piece, id!) !== undefined;
    const undo = this.press(584, 222, 120, "Undo", dyed, () =>
      this.act(
        { kind: "tailor-undye", piece: piece!, id: id! },
        "The dye is gone.",
      ),
    );
    return [pieces, ...bars, [...pots, dye, undo]];
  }

  private slide(n: number, p: Phaser.Input.Pointer): void {
    const bar = BARS[n]!;
    const x = this.cameras.main.getWorldPoint(p.x, p.y).x;
    const f = Phaser.Math.Clamp((x - BAR_X) / BAR_W, 0, 0.999);
    const cells = bar.max / bar.step + (bar.key === "h" ? 0 : 1);
    this.adjust(n, Math.floor(f * cells) * bar.step);
  }

  private adjust(n: number, value: number): void {
    const { key, max } = BARS[n]!;
    const next =
      key === "h"
        ? (value + 360) % 360
        : Math.min(max, Math.max(0, Math.round(value * 100) / 100));
    if (next === this.tint[key]) return;
    this.tint[key] = next;
    this.refresh();
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
