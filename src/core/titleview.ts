/** The size of the title picture, in its own pixels. */
export const TITLE_W = 640;
export const TITLE_H = 360;

/**
 * How large each pixel of the title picture is drawn: the smallest whole step
 * that covers the window. `index.html` does the same sum for the loading view.
 */
export function coverStep(width: number, height: number): number {
  return Math.max(
    1,
    Math.ceil(Math.max(width / TITLE_W, height / TITLE_H) - 1e-6),
  );
}

/**
 * The title's few buttons grow with a big window by whole steps, where a menu keeps
 * its size: `zoom` is what a menu has. `index.html` does the same sum for the name.
 */
export function titleZoom(zoom: number, width: number, height: number): number {
  return Math.max(zoom, Math.floor(Math.min(width / 960, height / 540)));
}
