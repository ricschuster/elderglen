import {
  runAway,
  type AwayAnswers,
  type AwayJobs,
  type AwayKind,
} from "../core/awayjobs";
import { WAIT, type Work } from "../core/work";

/**
 * Work done away from the game's own thread (note 147 W3): the painter's slow sums go to a
 * few workers, so they cost no frame. Without workers, or when an answer is wanted before it
 * is there, the job is done here and now, so nothing depends on them.
 */

interface Ticket {
  kind: AwayKind;
  job: AwayJobs[AwayKind];
  owner: object;
  answer?: AwayAnswers[AwayKind];
}

/** The tickets of a map's bake, one of a kind, until the bake is done. */
const tickets = new WeakMap<object, Map<AwayKind, Ticket>>();
/** Asked, and not yet with a worker. */
let queue: Ticket[] = [];
/** Whose jobs go first. */
let first: object | undefined;

const idle: Worker[] = [];
/** How many workers there are, idle or not. */
let alive = 0;
let started = false;
let makeWorker: (() => Worker) | undefined;

/** Where the workers come from. A worker is not told, so it does every job itself. */
export function setWorkers(make: () => Worker): void {
  makeWorker = make;
}

function start(): void {
  if (started) return;
  started = true;
  if (!makeWorker) return;
  // Leave a core to the game.
  const cores = navigator.hardwareConcurrency || 2;
  const n = Math.max(1, Math.min(3, cores - 2));
  try {
    for (; alive < n; alive++) {
      const worker = makeWorker();
      // One that never starts (a shell that forbids workers) tells so later, without a job.
      worker.onerror = () => {
        const at = idle.indexOf(worker);
        if (at < 0) return;
        idle.splice(at, 1);
        alive--;
      };
      idle.push(worker);
    }
  } catch {
    // No workers here: `away` does every job itself.
  }
}

function deal(): void {
  while (idle.length > 0 && queue.length > 0) {
    const mine = queue.findIndex((t) => t.owner === first);
    const [ticket] = queue.splice(Math.max(0, mine), 1);
    if (!ticket) return;
    const worker = idle.pop()!;
    worker.onmessage = (e: MessageEvent<AwayAnswers[AwayKind]>) => {
      ticket.answer ??= e.data;
      idle.push(worker);
      deal();
    };
    // A worker that breaks is not used again; its job is done here.
    worker.onerror = () => {
      worker.terminate();
      alive--;
      ticket.answer ??= runAway(ticket.kind, ticket.job);
      deal();
    };
    worker.postMessage([ticket.kind, ticket.job]);
  }
}

/** Has a job of `owner` done, for `away` to fetch later. Asked twice it is done once. */
export function askAway<K extends AwayKind>(
  owner: object,
  kind: K,
  job: () => AwayJobs[K],
  hurry = false,
): void {
  let mine = tickets.get(owner);
  if (!mine) tickets.set(owner, (mine = new Map()));
  if (mine.has(kind)) return;
  const ticket: Ticket = { kind, job: job(), owner };
  mine.set(kind, ticket);
  if (hurry) {
    ticket.answer = runAway(kind, ticket.job as AwayJobs[K]);
    return;
  }
  start();
  queue.push(ticket);
  deal();
}

/** The answer to a job of `owner`: waits for it, or does it here when there is no time. */
export function* away<K extends AwayKind>(
  owner: object,
  kind: K,
  job: () => AwayJobs[K],
): Work<AwayAnswers[K]> {
  // No time from the start: no worker is troubled.
  const hurry = !tickets.get(owner)?.has(kind) && (yield) === true;
  askAway(owner, kind, job, hurry);
  const ticket = tickets.get(owner)!.get(kind)!;
  while (!ticket.answer) {
    const now = alive === 0 || (yield WAIT);
    if (ticket.answer || !now) continue;
    queue = queue.filter((t) => t !== ticket);
    ticket.answer = runAway(ticket.kind, ticket.job);
  }
  return ticket.answer as AwayAnswers[K];
}

/** The jobs of `owner` go before the others'. */
export function firstAway(owner: object): void {
  first = owner;
}

/** `owner` is done with its answers. */
export function dropAway(owner: object): void {
  tickets.delete(owner);
  queue = queue.filter((t) => t.owner !== owner);
}
