import { barById, COAL, coalFor, orePerBatch } from "./ore";
import type { GameState } from "./save";

/** What is in the furnace: batches of one bar, smelted one after another. */
export interface Job {
  bar: string;
  /** When the last batch is done, in minutes since day 1 at midnight. */
  doneAt: number;
  /** Bars in the furnace, done or not. */
  count: number;
}

/** Batches of one bar the furnace holds: a bundle's worth, so it takes one visit and not five (note 148). */
export const FURNACE_HOLDS = 5;

export interface FurnaceSave {
  gifted: boolean;
  job?: Job;
}

/** Minutes since the start of day 1, so a batch can finish overnight. */
export function absoluteMinutes(g: GameState): number {
  return (g.day.clock.day - 1) * 24 * 60 + g.day.clock.minutes;
}

/**
 * The smith's furnace (note 22): 5 ore and 1 coal make one bar after a wait
 * in game time. Up to `FURNACE_HOLDS` batches of the same bar go in together and
 * are smelted one after another. Done bars wait in the furnace until collected. More furnaces (crafted at mining level 4) are not built yet.
 */
export class Furnace {
  gifted = false;
  job: Job | undefined;

  save(): FurnaceSave {
    return { gifted: this.gifted, job: this.job ? { ...this.job } : undefined };
  }

  load(saved: FurnaceSave): void {
    this.gifted = saved.gifted;
    this.job = saved.job ? { ...saved.job } : undefined;
  }
}

/** Put a batch in. Returns a reason if it cannot start, otherwise undefined. */
export function smelt(g: GameState, barId: string): string | undefined {
  const bar = barById(barId);
  if (!bar) return "not a bar";
  if (!g.furnace.gifted) return "no furnace";
  const job = g.furnace.job;
  if (job && job.bar !== bar.id) return "furnace busy";
  if (job && job.count >= FURNACE_HOLDS) return "furnace full";
  const n = orePerBatch(bar);
  if (g.inventory.count(bar.ore) < n) return "not enough ore";
  if (g.inventory.count(COAL) < coalFor(bar)) return "not enough coal";
  g.inventory.remove(bar.ore, n);
  g.inventory.remove(COAL, coalFor(bar));
  const from = Math.max(job?.doneAt ?? 0, absoluteMinutes(g));
  g.furnace.job = {
    bar: bar.id,
    doneAt: from + bar.minutes,
    count: (job?.count ?? 0) + 1,
  };
  return undefined;
}

/** Bars that are done and wait to be taken. */
export function barsReady(g: GameState): number {
  const job = g.furnace.job;
  if (!job) return 0;
  const waiting = Math.ceil((minutesLeft(g) ?? 0) / minutesOf(job));
  return Math.max(0, job.count - waiting);
}

const minutesOf = (job: Job): number => barById(job.bar)?.minutes || 1;

/** Game minutes until the next bar is done, or undefined when none is being made. */
export function nextBarIn(g: GameState): number | undefined {
  const job = g.furnace.job;
  const left = minutesLeft(g);
  if (!job || !left) return undefined;
  // One bar's wait at most hides behind each bar still to come, so the time never jumps back up (note 148).
  const waiting = Math.min(job.count, Math.ceil(left / minutesOf(job)));
  return left - (waiting - 1) * minutesOf(job);
}

/** Game minutes left until every bar is done, or undefined with none. 0 when done. */
export function minutesLeft(g: GameState): number | undefined {
  const job = g.furnace.job;
  return job === undefined
    ? undefined
    : Math.max(job.doneAt - absoluteMinutes(g), 0);
}

/** Take the finished bars. Returns the bar and how many, or a reason it could not. */
export function collect(
  g: GameState,
): { ok: true; bar: string; count: number } | { ok: false; reason: string } {
  const job = g.furnace.job;
  if (!job) return { ok: false, reason: "nothing smelting" };
  const count = barsReady(g);
  if (count === 0) return { ok: false, reason: "not done" };
  if (!g.inventory.add(job.bar, count))
    return { ok: false, reason: "backpack full" };
  g.furnace.job =
    job.count > count ? { ...job, count: job.count - count } : undefined;
  return { ok: true, bar: job.bar, count };
}
