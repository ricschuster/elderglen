import Phaser from "phaser";
import { iconKey } from "./art";
import { fitIcon } from "./icon-fit";
import { INK, resizeBox, TEXT, tipBox } from "./ui-kit";

const PAD_X = 14;
const PAD_Y = 10;
/** How long a met goal stays, ticked, before the next one comes. */
const DONE_MS = 2600;
const FADE_MS = 260;
/** The side of the picture of the good a goal is about. */
const ICON = 32;
/** The longest a goal reads in, its way with it. Five cut the way off (note 148, player 30). */
const MAX_LINES = 8;

/**
 * The goal line (note 148): the current goal, small, in a box of its own. A goal that
 * is met stands ticked for a moment, then the next one fades in. A click or a tap
 * opens the journal.
 */
export class GoalLine {
  readonly objects: Phaser.GameObjects.GameObject[];
  private readonly box: Phaser.GameObjects.NineSlice;
  private readonly text: Phaser.GameObjects.Text;
  private readonly hit: Phaser.GameObjects.Rectangle;
  private goal = "";
  private item: string | undefined;
  private readonly icon: Phaser.GameObjects.Image;
  private iconOn = false;
  private readonly met: string[] = [];
  /** Milliseconds the met goal has left on screen. */
  private left = 0;
  private words = "";
  private alpha = 1;
  private on = false;

  constructor(
    scene: Phaser.Scene,
    private readonly width: number,
    onOpen: () => void,
    /** By touch the box lets a finger through to the world: walking taps opened the journal (note 148, player m9). */
    private readonly through: boolean,
  ) {
    this.box = tipBox(scene, 0, 0, width, 40);
    this.text = scene.add.text(0, 0, "", {
      ...TEXT.body,
      wordWrap: { width: width - 2 * PAD_X },
      maxLines: MAX_LINES,
    });
    this.hit = scene.add
      .rectangle(0, 0, width, 40, 0xffffff, 0.001)
      .setOrigin(0)
      .setInteractive({ useHandCursor: true });
    this.hit.on("pointerdown", onOpen);
    this.icon = scene.add.image(0, 0, "__DEFAULT").setVisible(false);
    this.objects = [this.box, this.text, this.icon, this.hit];
    this.show(false);
  }

  /** A goal was met: tick it before the next one shows. */
  cheer(title: string): void {
    this.met.push(title);
  }

  /** Place the box's top left corner, in HUD units. */
  place(x: number, y: number): void {
    this.box.setPosition(x, y);
    this.text.setPosition(x + PAD_X, y + PAD_Y);
    this.placeIcon();
    this.hit.setPosition(x, y);
  }

  /** The line for this frame: `goal` is the current goal's words, or empty for none; `item` the good it is about. */
  tick(goal: string, shown: boolean, delta: number, item?: string): void {
    this.goal = goal;
    this.item = item;
    // The tick of a met goal waits while a menu or a cutscene hides the line.
    if (shown) this.left = Math.max(0, this.left - delta);
    if (shown && this.left === 0 && this.met.length > 0) {
      // Several at once read as the last one: no queue to sit through.
      this.write(`Done: ${this.met.pop()!}`, INK.good);
      this.met.length = 0;
      this.left = DONE_MS;
    } else if (this.left === 0 && this.words !== this.goal)
      this.write(this.goal, INK.ink);
    this.show(shown && this.words !== "");
    if (this.alpha < 1) {
      this.alpha = Math.min(1, this.alpha + delta / FADE_MS);
      this.box.setAlpha(this.alpha);
      this.text.setAlpha(this.alpha);
      this.icon.setAlpha(this.alpha);
    }
  }

  hide(): void {
    this.show(false);
  }

  /** The box on the HUD while it shows, in HUD units. */
  bounds(): Phaser.Geom.Rectangle | undefined {
    return this.on ? this.hit.getBounds() : undefined;
  }

  /** True on the box, which owns its clicks and touches. In HUD units. */
  covers(x: number, y: number): boolean {
    return !this.through && this.on && this.hit.getBounds().contains(x, y);
  }

  /** Whether the box lies, or would lie, over this spot of the HUD. */
  over(x: number, y: number): boolean {
    return this.hit.getBounds().contains(x, y);
  }

  private write(words: string, color: string): void {
    this.words = words;
    const key = this.item && words === this.goal && iconKey(this.item);
    this.iconOn = !!key;
    if (key) fitIcon(this.icon.setTexture(key), key, ICON);
    this.text
      .setWordWrapWidth(this.width - 2 * PAD_X - (this.iconOn ? ICON : 0))
      .setText(words)
      .setColor(color);
    const h = Math.ceil((this.text.height + 2 * PAD_Y) / 4) * 4;
    resizeBox(this.box, this.width, h);
    this.hit.setSize(this.width, h);
    this.hit.input?.hitArea.setTo(0, 0, this.width, h);
    this.placeIcon();
    this.alpha = 0;
  }

  /** At the right end of the box, in its middle. */
  private placeIcon(): void {
    this.icon.setPosition(
      this.box.x + this.width - PAD_X - ICON / 2 + 6,
      this.box.y + this.hit.height / 2,
    );
  }

  private show(on: boolean): void {
    this.on = on;
    for (const o of [this.box, this.text, this.hit]) o.setVisible(on);
    this.icon.setVisible(on && this.iconOn);
    if (this.hit.input) this.hit.input.enabled = on && !this.through;
  }
}
