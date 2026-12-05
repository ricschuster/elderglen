import type Phaser from "phaser";

/**
 * The UI kit's text (note 124). One pixel font, Jersey 10 (OFL, `public/fonts/`), drawn
 * only at whole multiples of its 10 pixel design grid so glyph pixels land on whole canvas
 * pixels at UI size 100. A failed font load falls back to monospace.
 *
 * Mapping from the old literal sizes (px) to styles:
 *
 *   6 to 12   small   10 (tiny captions and slot labels)
 *   13 to 22  body    20 (hints, lists, labels, buttons, paragraphs)
 *   23 to 38  title   30 (headings, big buttons)
 *   44        fontPx(4), 40
 *   96        fontPx(10), 100
 *   number    20 (stack counts, gold); same size as body, a name for later restyling
 */
export const FONT = '"Jersey 10", monospace';
/** The font's design pixel size. */
export const FONT_GRID = 10;

type Style = Phaser.Types.GameObjects.Text.TextStyle;

/** A style at a whole multiple of the font's design size. */
export function fontPx(multiple: number): Style {
  return { fontFamily: FONT, fontSize: `${FONT_GRID * multiple}px` };
}

export const TEXT = {
  title: fontPx(3),
  body: fontPx(2),
  small: fontPx(1),
  number: fontPx(2),
} as const satisfies Record<string, Style>;

/** The style for an old literal pixel size, by the mapping above. */
export function textAt(px: number): Style {
  if (px <= 12) return TEXT.small;
  if (px <= 22) return TEXT.body;
  if (px <= 38) return TEXT.title;
  return fontPx(Math.round(px / FONT_GRID));
}

/** Loads the UI font before the game starts. Never rejects: a failure keeps monospace. */
export async function loadUiFont(): Promise<void> {
  try {
    const face = new FontFace(
      "Jersey 10",
      `url(${import.meta.env.BASE_URL}fonts/Jersey10-Regular.ttf)`,
    );
    document.fonts.add(await face.load());
  } catch {
    // Fall back to monospace.
  }
}
