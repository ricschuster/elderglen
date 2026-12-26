/**
 * Work that can be done a little at a time (note 147 W3): a generator that yields between
 * short pieces, so the painter of a map can be run at once when the map is needed, or ahead
 * of time in the slack of the frames before it. Free of Phaser and the DOM.
 */
export type Work<T> = Generator<void, T, void>;

/** Does all of a piece of work now. */
export function finish<T>(work: Work<T>): T {
  for (;;) {
    const step = work.next();
    if (step.done) return step.value;
  }
}

/** The same function, done at once. */
export const atOnce =
  <A extends unknown[], T>(work: (...args: A) => Work<T>) =>
  (...args: A): T =>
    finish(work(...args));

/** Goes on with a piece of work for about `ms`; true once it is done. */
export function spend(
  work: Work<unknown>,
  ms: number,
  now: () => number = () => performance.now(),
): boolean {
  const end = now() + ms;
  do if (work.next().done) return true;
  while (now() < end);
  return false;
}
