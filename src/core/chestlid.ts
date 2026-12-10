// The lid swing of a placed chest (note 115, ID7g): frame 0 is the closed still, 1 to 6 the
// in-betweens (ID7f), 7 the open still. Pure, so it is unit tested; the scene only draws.

import lidData from "../content/chest-lid.json";

/** Milliseconds each in-between is shown, opening order (closing plays them backwards). */
export const LID_MS: readonly number[] = lidData.ms;
/** The open still's frame number: one past the last in-between. */
export const LID_OPEN = LID_MS.length + 1;
/** The whole swing, in ms. */
export const LID_TOTAL = LID_MS.reduce((a, b) => a + b, 0);

/**
 * The frame to show `elapsed` ms after the chest opened (`open`) or closed. Opening shows
 * 1..6 then holds the open still; closing shows 6..1 then the closed still, same timings.
 */
export function lidFrame(open: boolean, elapsed: number): number {
  const rest = open ? LID_OPEN : 0;
  if (elapsed < 0) return open ? 0 : LID_OPEN;
  let t = 0;
  for (let i = 0; i < LID_MS.length; i++) {
    t += LID_MS[open ? i : LID_MS.length - 1 - i]!;
    if (elapsed < t) return open ? i + 1 : LID_MS.length - i;
  }
  return rest;
}

/** The texture keys of one lid frame: the whole still, or the paint and trim layers. */
export function lidKeys(
  id: string,
  frame: number,
): { still: string; paint: string; trim: string } {
  const base =
    frame <= 0
      ? `chest-${id}`
      : frame >= LID_OPEN
        ? `chest-open-${id}`
        : `chest-lid-${id}-${frame}`;
  return { still: base, paint: `${base}-paint`, trim: `${base}-trim` };
}
