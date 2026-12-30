import { barById, COAL, coalFor, orePerBatch } from "./ore";
import { smeltMinutes } from "./professions";
import type { GameState } from "./save";

/** What is in the furnace: batches of one bar, smelted one after another. */
export interface Job {
  bar: string;
  /** When the last batch is done, in minutes since day 1 at midnight. */
  doneAt: number;
  /** Bars in the furnace, done or not. */
  count: number;
  /**
   * Minutes each of those bars takes, first in first. Set only when one is
   * faster than usual (Coalseeker), so each keeps the speed it went in with.
   */
  times?: number[];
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
  const minutes = smeltMinutes(g.skills, bar.minutes);
  const times = [...(job ? timesOf(job) : []), minutes];
  g.furnace.job = {
    bar: bar.id,
    doneAt: from + minutes,
    count: times.length,
    ...(times.some((t) => t !== bar.minutes) ? { times } : {}),
  };
  return undefined;
}

/** When each bar in the furnace is done, first in first. */
function endsOf(job: Job): number[] {
  let end = job.doneAt;
  return timesOf(job)
    .reverse()
    .map((t) => {
      const at = end;
      end -= t;
      return at;
    })
    .reverse();
}

function timesOf(job: Job): number[] {
  const usual = barById(job.bar)?.minutes || 1;
  return Array.from({ length: job.count }, (_, i) => job.times?.[i] ?? usual);
}

/** Bars that are done and wait to be taken. */
export function barsReady(g: GameState): number {
  const job = g.furnace.job;
  if (!job) return 0;
  const now = absoluteMinutes(g);
  return endsOf(job).filter((end) => end <= now).length;
}

/** Game minutes until the next bar is done, or undefined when none is being made. */
export function nextBarIn(g: GameState): number | undefined {
  const job = g.furnace.job;
  if (!job) return undefined;
  const now = absoluteMinutes(g);
  const next = endsOf(job).find((end) => end > now);
  return next === undefined ? undefined : next - now;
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
    job.count > count
      ? {
          ...job,
          count: job.count - count,
          ...(job.times ? { times: job.times.slice(count) } : {}),
        }
      : undefined;
  return { ok: true, bar: job.bar, count };
}
