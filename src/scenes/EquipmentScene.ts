import Phaser from "phaser";
import { gearLines, RING_SLOTS, RINGS, ringById } from "../core/equipment";
import { packRings } from "../core/forge";
import { itemTip } from "../core/itemtip";
import type { GameState } from "../core/save";
import { packBoots } from "../core/tailoring";
import { keyboardLast, onInputMode } from "./input-mode";
import { dispatch, followGuest } from "./guestlive";
import { heldForWords, mark, tipOn, type Tip } from "./marks";
import { wornShape } from "./pack-worn";
import { frame, hintLine } from "./panel";
import { STATE_KEY } from "./state";
import { COLOR, INK, slot, TEXT } from "./ui-kit";
import { itemCell, itemIcon } from "./ui-items";

const CELL = 64;
const STEP = 72;
const WORN_Y = 132;
const PACK_Y = 240;
const PACK_X = 48;
const COLS = 12;
/** Where the words on the worn things start, right of the shield and the drop. */
const EFFECTS_X = 580;
/** The worn places: the two rings, then the boots. */
const WORN = RING_SLOTS + 1;

/** A thing on the screen to press: what it does, and the words it shows. */
interface Spot {
  x: number;
  y: number;
  run: () => void;
  tip: Tip;
}

/** What a ring or a pair of boots is and does, in words. */
function about(id: string): string {
  return [itemTip(id).name, ...gearLines(id)].join("\n");
}

/**
 * The ring slots and the boots (`37_equipment.md`, note 167): what is worn in slots, what the pack
 * holds in cells under them. A worn ring leaves the pack. Opened from the hat box.
 */
export class EquipmentScene extends Phaser.Scene {
  private state!: GameState;
  private drawn: { destroy(): void }[] = [];
  private spots: Spot[] = [];
  private cursor = 0;
  private ring?: Phaser.GameObjects.Rectangle;
  private note!: Phaser.GameObjects.Text;

  constructor() {
    super("equipment");
  }

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.drawn = [];
    this.spots = [];
    this.cursor = 0;
    this.ring = undefined;
  }

  create(): void {
    frame(this, "Rings and boots", () => this.close());
    hintLine(this, "Arrows: move   Enter: wear or take off   Esc: close");
    this.note = this.add.text(48, 432, "", {
      ...TEXT.body,
      color: INK.gold,
    });
    const kb = this.input.keyboard;
    kb?.on("keydown-LEFT", () => this.move(-1, 0));
    kb?.on("keydown-RIGHT", () => this.move(1, 0));
    kb?.on("keydown-UP", () => this.move(0, -1));
    kb?.on("keydown-DOWN", () => this.move(0, 1));
    kb?.on("keydown-ENTER", () => this.spots[this.cursor]?.run());
    const unhook = onInputMode(() => this.showCursor());
    this.events.once("shutdown", unhook);
    followGuest(
      this,
      () => this.refresh(),
      (text) => this.note.setText(text),
    );
    this.refresh();
  }

  private move(dx: number, dy: number): void {
    // The first press only shows where the cursor stands.
    if (this.ring?.visible) {
      const at = this.cursor;
      const packed = this.spots.length - WORN;
      let next: number;
      if (dx) next = at + dx;
      else if (at < WORN) next = dy > 0 && packed ? WORN + at : at;
      else if (at + dy * COLS >= WORN) next = at + dy * COLS;
      else next = Math.min(WORN - 1, at - WORN);
      if (next >= 0 && next < this.spots.length) this.cursor = next;
    }
    this.showCursor(true);
  }

  private showCursor(key = false): void {
    const spot = this.spots[this.cursor];
    const on = key || keyboardLast();
    for (const s of this.spots) if (s !== spot) s.tip.focus(false);
    if (spot) this.ring?.setPosition(spot.x + CELL / 2, spot.y + CELL / 2);
    this.ring?.setVisible(on && spot !== undefined);
    spot?.tip.focus(on);
  }

  /** A cell or slot that is pressed on the release of a press not held to read its words. */
  private spot(
    hit: Phaser.GameObjects.Rectangle,
    x: number,
    y: number,
    words: string,
    run: () => void,
    below = false,
  ): void {
    const tip = tipOn(hit, words, { below });
    hit.on("pointerup", (p: Phaser.Input.Pointer) => {
      // The redraw destroys the cell that sent this, so it waits a frame.
      if (!heldForWords(p)) this.time.delayedCall(0, run);
    });
    this.spots.push({ x, y, run, tip });
  }

  /** Put a thing on or take a slot off, through the host in a shared game, so a guest's stays on. */
  private equip(what: { id?: string; slot?: number | "boots" }): void {
    const why = dispatch(this.state, { kind: "equip", ...what });
    // A guest's screen redraws when the host's answer reaches their copy.
    if (why === "sent") return;
    this.note.setText(why ?? "");
    this.refresh();
  }

  private refresh(): void {
    const { equipment: eq, inventory: inv } = this.state;
    for (const o of this.drawn.splice(0)) o.destroy();
    this.spots = [];
    const boots = eq.wornBoots();
    [...eq.worn(), boots].forEach((id, i) => {
      // A gap sets the boots apart from the rings.
      const x = PACK_X + i * STEP + (i === RING_SLOTS ? 16 : 0);
      const { hit, img } = slot(this, x, WORN_Y);
      const cx = x + CELL / 2;
      const cy = WORN_Y + CELL / 2;
      const isBoots = i === RING_SLOTS;
      const icon = id ? itemIcon(this, cx, cy, id, 48) : undefined;
      this.drawn.push(
        hit,
        img,
        icon ?? wornShape(this, isBoots ? "boots" : "ring", cx, cy, undefined),
      );
      this.spot(
        hit,
        x,
        WORN_Y,
        id
          ? `${about(id)}\nPress to take off.`
          : isBoots
            ? "Boots: nothing"
            : "Ring: nothing",
        () => {
          if (!id) return;
          this.equip({ slot: isBoots ? "boots" : i });
        },
      );
    });

    this.stats(eq.defense(), eq.resistPercent());
    this.effects([...eq.worn(), boots]);

    const rings = [
      ...RINGS,
      ...packRings(inv).combos.map((c) => ringById(c)!),
    ].filter((r) => inv.count(r.id) > 0);
    const packed = [...packBoots(this.state), ...rings.map((r) => r.id)].map(
      (id) => ({ id, count: inv.count(id) }),
    );
    packed.forEach((p, i) => {
      const x = PACK_X + (i % COLS) * CELL;
      const y = PACK_Y + Math.floor(i / COLS) * CELL;
      const cell = itemCell(this, x, y, { item: p.id, count: p.count });
      this.drawn.push(cell);
      // Under the cell: above it stand the worn slots the pick is compared with.
      this.spot(
        cell.hit,
        x,
        y,
        `${about(p.id)}\nPress to wear.`,
        () => this.equip({ id: p.id }),
        true,
      );
    });
    if (packed.length === 0)
      this.drawn.push(
        this.add.text(
          PACK_X,
          PACK_Y,
          "No rings or boots in the pack.",
          TEXT.small,
        ),
      );

    this.ring?.destroy();
    this.ring = this.add
      .rectangle(0, 0, CELL + 2, CELL + 2)
      .setStrokeStyle(4, COLOR.gold)
      .setVisible(false);
    this.cursor = Math.min(this.cursor, this.spots.length - 1);
    this.showCursor();
  }

  /** The shield with the defense, and the drop with the chance to resist bad effects, if any. */
  private stats(defense: number, resist: number): void {
    const y = WORN_Y + 8;
    const shield = mark(this, 340, y, "shield", `Defense ${defense}`, 48);
    const value = this.add
      .text(400, y + 24, String(defense), TEXT.title)
      .setOrigin(0, 0.5);
    tipOn(value, `Defense ${defense}`);
    this.drawn.push(shield, value);
    if (resist <= 0) return;
    const words = `Resists ${resist} percent of bad effects`;
    const drop = mark(this, value.x + value.width + 40, y, "resist", words, 48);
    const percent = this.add
      .text(value.x + value.width + 100, y + 24, `${resist}%`, TEXT.title)
      .setOrigin(0, 0.5);
    tipOn(percent, words);
    this.drawn.push(drop, percent);
  }

  /** What the worn things do together, beside the marks, which already give the defense and the resistance. */
  private effects(worn: readonly (string | null | undefined)[]): void {
    const lines = worn.flatMap((id) =>
      gearLines(id ?? "").filter((l) => !/^(Defense|Resists) /.test(l)),
    );
    this.drawn.push(
      this.add.text(EFFECTS_X, WORN_Y - 8, [...new Set(lines)].join("\n"), {
        ...TEXT.small,
        wordWrap: { width: 912 - EFFECTS_X },
      }),
    );
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
