import Phaser from "phaser";
import { itemById } from "../core/items";
import { pondAt, pondMenu, type PondMenu } from "../core/pond";
import type { GameState } from "../core/save";
import { iconKey } from "./art";
import { closeWhenDone, dispatch, followGuest } from "./guestlive";
import { fitIcon } from "./icon-fit";
import { frame, Menu } from "./panel";
import { STATE_KEY } from "./state";
import { inset, nameplate, TEXT } from "./ui-kit";

export interface PondData {
  /** The pond's top left tile. */
  x: number;
  y: number;
}

const MID = 480;
const SLOT = 64;
const GAP = 4;
const ROW_Y = 136;
const BOX_W = 320;
const BOX_H = 164;
const BOX_Y = 220;

/**
 * The pond's screen (`docs/design/93_fish_pond_and_water_finds.md`, "Interface"), in icons: a
 * slot a place in the pond, a box for what the fish ask for and one for the goods that wait, and
 * the Empty button. Tablet friendly (one button, no drag).
 */
export class PondScene extends Phaser.Scene {
  private state!: GameState;
  private at: PondData = { x: 0, y: 0 };
  private menu!: Menu;
  /** What `refresh` drew, to take down before it draws again. */
  private drawn: { destroy(): void }[] = [];
  private message!: Phaser.GameObjects.Text;

  constructor() {
    super("pond");
  }

  init(data: PondData): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.at = data;
    // The scene object is used again: the last visit's objects are already gone.
    this.drawn = [];
  }

  create(): void {
    const { message } = frame(this, "Fish pond", () => this.close());
    this.message = message;
    this.menu = new Menu(this, {
      x: 24,
      y: BOX_Y + BOX_H - 24,
      w: 912,
      title: "",
      highTitle: true,
      buttonsOnly: true,
    });
    this.menu.setFocus(true);
    const kb = this.input.keyboard;
    kb?.on("keydown-UP", () => this.menu.move(-1));
    kb?.on("keydown-DOWN", () => this.menu.move(1));
    kb?.on("keydown-ENTER", () => this.menu.press(0));
    // A guest's Empty is sent to the host; the menu redraws when its answer arrives (note 108 group 3).
    followGuest(
      this,
      () => this.refresh(),
      (text) => this.message.setText(text),
    );
    closeWhenDone(this);
    this.refresh();
  }

  private refresh(): void {
    const p = pondAt(this.state, this.at.x, this.at.y);
    if (!p) return this.close();
    const m = pondMenu(p);
    for (const o of this.drawn) o.destroy();
    this.drawn = [];
    this.drawPond(m);
    this.menu.setRows([
      {
        label: "Empty the pond",
        detail: "every fish goes to your pack and the pond starts over",
        dim: !m.canEmpty,
        buttons: [{ text: "Empty", run: () => this.empty() }],
      },
    ]);
  }

  private drawPond(m: PondMenu): void {
    if (m.fish) this.drawFish(m.fish);
    else
      this.words(
        MID,
        ROW_Y,
        m.building > 0
          ? `The carpenter is still digging: ${m.building} ${m.building === 1 ? "day" : "days"} to go.`
          : "No fish yet. Hold a fish and press Action by the pond.",
      );
    const boxes: ((x: number) => void)[] = [];
    const { ask, waiting } = m;
    if (ask)
      boxes.push((x) =>
        this.drawBox(
          x,
          ask.item,
          `The fish want ${nameOf(ask.item)}`,
          `${ask.given} of ${ask.need} given`,
        ),
      );
    if (waiting)
      boxes.push((x) =>
        this.drawBox(
          x,
          waiting.item,
          "Ready to take",
          `${waiting.count} ${nameOf(waiting.item)}`,
        ),
      );
    boxes.forEach((draw, i) =>
      draw(MID + (i - (boxes.length - 1) / 2) * (BOX_W + 24)),
    );
  }

  /** The fish's name, and a slot for each place in the pond: faded ones are free. */
  private drawFish(fish: NonNullable<PondMenu["fish"]>): void {
    this.drawn.push(...nameplate(this, MID, ROW_Y - 56, nameOf(fish.id), true));
    const wide = fish.cap * (SLOT + GAP) - GAP;
    const count = this.add
      .text(0, ROW_Y, `${fish.count} of ${fish.cap} fish`, TEXT.body)
      .setOrigin(0, 0.5);
    const left = Math.round(MID - (wide + 16 + count.width) / 2);
    count.setX(left + wide + 16);
    this.drawn.push(count);
    for (let i = 0; i < fish.cap; i++) {
      const x = left + i * (SLOT + GAP);
      this.drawn.push(inset(this, x, ROW_Y - SLOT / 2, SLOT, SLOT));
      this.picture(x + SLOT / 2, ROW_Y, fish.id, 48)?.setAlpha(
        i < fish.count ? 1 : 0.2,
      );
    }
  }

  /** A box for one item: what it is for above its large icon, a number line below. */
  private drawBox(x: number, item: string, above: string, below: string): void {
    this.drawn.push(inset(this, x - BOX_W / 2, BOX_Y, BOX_W, BOX_H));
    this.words(x, BOX_Y + 28, above);
    this.picture(x, BOX_Y + 86, item, 80);
    this.words(x, BOX_Y + 142, below);
  }

  private words(x: number, y: number, text: string): void {
    this.drawn.push(this.add.text(x, y, text, TEXT.body).setOrigin(0.5));
  }

  private picture(
    x: number,
    y: number,
    item: string,
    box: number,
  ): Phaser.GameObjects.Image | undefined {
    const key = iconKey(item);
    if (!key) return undefined;
    const image = fitIcon(this.add.image(x, y, key), key, box);
    this.drawn.push(image);
    return image;
  }

  private empty(): void {
    const why = dispatch(this.state, {
      kind: "pond-empty",
      pond: { x: this.at.x, y: this.at.y },
    });
    if (why === "sent") return;
    this.message.setText(why ?? "The fish are in your pack.");
    this.refresh();
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}

const nameOf = (id: string): string => itemById(id)?.name ?? id;
