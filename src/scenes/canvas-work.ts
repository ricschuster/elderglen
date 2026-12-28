import { type Work } from "../core/work";

/**
 * Makes a canvas do the draws it has put off, so the time of a slice of work is counted in
 * that slice and they do not all land on one later frame (note 150).
 */
export function flush(ctx: CanvasRenderingContext2D): void {
  ctx.getImageData(0, 0, 1, 1);
}

/** Drawing work that flushes its canvas before each pause. */
export function* flushed(
  ctx: CanvasRenderingContext2D,
  work: Work<void>,
): Work<void> {
  for (let step = work.next(); !step.done;) {
    flush(ctx);
    step = work.next(yield step.value);
  }
}

/** A new canvas: one off the page in a worker, where there is no page. */
export function newCanvas(width: number, height: number): HTMLCanvasElement {
  if (typeof document === "undefined")
    return new OffscreenCanvas(width, height) as unknown as HTMLCanvasElement;
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  return canvas;
}

/** Gives a finished canvas's memory back now, not at the next big collection (note 150). */
export function dropCanvas(canvas: HTMLCanvasElement): void {
  canvas.width = canvas.height = 0;
}
