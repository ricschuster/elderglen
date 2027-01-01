import Phaser from "phaser";
import { parseHint, type MarkName } from "../core/marks";
import { keyboardLast, onInputMode } from "./input-mode";
import { COLOR, INK, TEXT } from "./ui-kit";

/** What a blank box says while the marks sheet has no picture for a key. */
const FALLBACK: Partial<Record<MarkName, string>> = {
  "key-arrows": "<>",
  "key-enter": "Ent",
  "key-esc": "Esc",
  "key-space": "___",
  "key-updown": "^v",
  "key-leftright": "<>",
};

/**
 * A picture from the marks sheet, centred on (x, y), `size` units high (16, 32, 48 or 64 keeps it
 * sharp). A plain box stands in when the sheet has no such picture.
 */
export function markImage(
  scene: Phaser.Scene,
  x: number,
  y: number,
  name: MarkName,
  size = 32,
): Phaser.GameObjects.Image | Phaser.GameObjects.Rectangle {
  if (scene.textures.exists(name))
    return scene.add.image(x, y, name).setScale(size / 16);
  const w = name === "key-wide" ? size * 2 : size;
  return scene.add
    .rectangle(x, y, w - 4, size - 4)
    .setStrokeStyle(2, COLOR.inkSoft);
}

const CAP = 32;
/** Room a wide cap keeps at each side of its word. */
const CAP_PAD = 10;
const GAP = 16;

/**
 * The line of keys at the foot of a screen, drawn as key caps with a word each. The caps show only
 * while the keyboard was the last input; parts with no keys are plain words and always show.
 * `x`, `y` is the left of the line's words (their top), or the middle of it with `centre`.
 */
export class KeyHelp extends Phaser.GameObjects.Container {
  private line = "";

  constructor(
    scene: Phaser.Scene,
    x: number,
    y: number,
    private readonly opts: { centre?: boolean; maxWidth?: number } = {},
  ) {
    super(scene, x, y);
    scene.add.existing(this);
    const off = onInputMode(() => this.draw());
    this.once(Phaser.GameObjects.Events.DESTROY, off);
    // A stopped scene does not destroy its objects through us, so let go there too.
    scene.events.once(Phaser.Scenes.Events.SHUTDOWN, off);
  }

  /** The words as written for keys: "Arrows: move   Enter: wear   Esc: close". */
  setText(text: string): this {
    this.line = text;
    this.draw();
    return this;
  }

  private draw(): void {
    const scene = this.scene;
    if (!scene) return;
    this.removeAll(true);
    const keys = keyboardLast();
    const mid = 14;
    const rows: { items: Phaser.GameObjects.GameObject[]; w: number }[] = [
      { items: [], w: 0 },
    ];
    let row = rows[0]!;
    for (const part of parseHint(this.line)) {
      if (part.keys.length > 0 && !keys) continue;
      const items: Phaser.GameObjects.GameObject[] = [];
      const labels: Phaser.GameObjects.Text[] = [];
      let w = 0;
      for (const cap of part.keys) {
        const label =
          cap.label ??
          (scene.textures.exists(cap.mark) ? undefined : FALLBACK[cap.mark]);
        const words = label
          ? scene.add.text(0, mid - 2, label, TEXT.body).setOrigin(0.5)
          : undefined;
        let wide = CAP;
        if (cap.mark === "key-wide")
          // In whole art pixels, two units each.
          wide = Math.max(
            CAP * 2,
            Math.ceil(((words?.width ?? 0) + 2 * CAP_PAD) / 4) * 4,
          );
        items.push(
          wide > CAP * 2 && scene.textures.exists(cap.mark)
            ? // A long word ("Backspace") stretches the cap's flat middle.
              scene.add
                .nineslice(
                  w + wide / 2,
                  mid,
                  cap.mark,
                  undefined,
                  wide / 2,
                  16,
                  4,
                  4,
                  0,
                  0,
                )
                .setScale(2)
            : markImage(scene, w + wide / 2, mid, cap.mark, CAP),
        );
        if (words) labels.push(words.setX(w + wide / 2));
        w += wide + 2;
      }
      if (part.words) {
        const words = scene.add
          .text(w ? w + 4 : 0, mid, part.words, {
            ...TEXT.body,
            color: INK.inkSoft,
          })
          .setOrigin(0, 0.5);
        labels.push(words);
        w += (w ? 4 : 0) + words.width;
      }
      const max = this.opts.maxWidth;
      if (max && row.w > 0 && row.w + GAP + w > max)
        rows.push((row = { items: [], w: 0 }));
      const start = row.w > 0 ? row.w + GAP : 0;
      for (const o of [...items, ...labels] as Phaser.GameObjects.Image[]) {
        o.x += start;
        row.items.push(o);
      }
      row.w = start + w;
    }
    rows.forEach((r, i) => {
      for (const o of r.items as Phaser.GameObjects.Image[]) {
        o.x -= this.opts.centre ? Math.round(r.w / 2) : 0;
        o.y += i * (CAP + 2);
        this.add(o);
      }
    });
  }
}
