import Phaser from "phaser";

/**
 * A row picture of a building, made from its in-game art (note 60): the layers put together, cut to
 * what is drawn (the sheet cells are padded) and shrunk smoothly, so a whole house fits a 32 unit
 * icon without dropped rows. No new art.
 */

/** A sheet picture, its top left in the shared space the layers are put together in. */
export interface IconPart {
  key: string;
  x: number;
  y: number;
}

/** The longest side of the made picture: a little over its size on a large screen. */
const SIDE = 64;

/** The texture key of the made picture, or undefined when the first layer's art is not loaded. */
export function buildingIcon(
  scene: Phaser.Scene,
  parts: readonly IconPart[],
  side = SIDE,
): string | undefined {
  const { textures } = scene;
  const first = parts[0];
  if (!first || !textures.exists(first.key)) return undefined;
  const made = `icon-building-${side}-${parts.map((p) => `${p.key}@${p.x},${p.y}`).join("+")}`;
  if (textures.exists(made)) return made;
  const layers = parts
    .filter((p) => textures.exists(p.key))
    .map((p) => ({ ...p, f: textures.getFrame(p.key) }));
  const left = Math.min(...layers.map((l) => l.x));
  const top = Math.min(...layers.map((l) => l.y));
  const w = Math.max(...layers.map((l) => l.x + l.f.cutWidth)) - left;
  const h = Math.max(...layers.map((l) => l.y + l.f.cutHeight)) - top;
  const whole = document.createElement("canvas");
  whole.width = w;
  whole.height = h;
  const ctx = whole.getContext("2d", { willReadFrequently: true })!;
  for (const { f, x, y } of layers)
    ctx.drawImage(
      f.source.image as CanvasImageSource,
      f.cutX,
      f.cutY,
      f.cutWidth,
      f.cutHeight,
      x - left,
      y - top,
      f.cutWidth,
      f.cutHeight,
    );
  const data = ctx.getImageData(0, 0, w, h).data;
  let [x0, y0, x1, y1] = [w, h, 0, 0];
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++)
      if (data[(y * w + x) * 4 + 3]! > 0) {
        x0 = Math.min(x0, x);
        y0 = Math.min(y0, y);
        x1 = Math.max(x1, x + 1);
        y1 = Math.max(y1, y + 1);
      }
  if (x1 <= x0) return undefined;
  const scale = Math.min(1, side / Math.max(x1 - x0, y1 - y0));
  const out = textures.createCanvas(
    made,
    Math.max(1, Math.round((x1 - x0) * scale)),
    Math.max(1, Math.round((y1 - y0) * scale)),
  );
  if (!out) return undefined;
  const to = out.getContext();
  to.imageSmoothingEnabled = true;
  to.imageSmoothingQuality = "high";
  to.drawImage(whole, x0, y0, x1 - x0, y1 - y0, 0, 0, out.width, out.height);
  out.refresh();
  out.setFilter(Phaser.Textures.FilterMode.LINEAR);
  return made;
}
