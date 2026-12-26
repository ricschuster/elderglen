/**
 * Work that can be done a little at a time (note 147 W3): a generator that yields between
 * short pieces, so the painter of a map can be run at once when the map is needed, or ahead
 * of time in the slack of the frames before it. It yields `WAIT` while it needs something
 * that is made elsewhere; whoever cannot wait goes on with `true`, and it makes that itself.
 * Free of Phaser and the DOM.
 */
export const WAIT = "wait";
export type Work<T> = Generator<void | typeof WAIT, T, boolean | void>;

/** Does all of a piece of work now. */
export function finish<T>(work: Work<T>): T {
  for (;;) {
    const step = work.next(true);
    if (step.done) return step.value;
  }
}

/** The same function, done at once. */
export const atOnce =
  <A extends unknown[], T>(work: (...args: A) => Work<T>) =>
  (...args: A): T =>
    finish(work(...args));

/** Goes on with a piece of work until it is done, has to wait, or `end` is past ("more"). */
export function spend(
  work: Work<unknown>,
  end: number,
  now: () => number = () => performance.now(),
): "done" | "more" | typeof WAIT {
  do {
    const step = work.next(false);
    if (step.done) return "done";
    if (step.value === WAIT) return WAIT;
  } while (now() < end);
  return "more";
}
