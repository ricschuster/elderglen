// Money bookkeeping for the headless sim: where gold came from and where it
// went, per season. Reporting only: nothing here draws random numbers or
// changes a decision.
import { itemById } from "../../src/core/items";
import { STONE } from "../../src/core/ore";

/** Income buckets, in print order. "other" collects everything not named. */
export const INCOME_BUCKETS = [
  "crops",
  "forage",
  "gathered",
  "fish",
  "animal",
  "artisan",
  "mining",
  "dishes",
  "other",
] as const;

/** Sink buckets, in print order. */
export const SINK_BUCKETS = [
  "seeds",
  "saplings",
  "buildings",
  "animals",
  "sprinklers",
  "fishing gear",
  "ore and coal",
  "pass-out",
  "other",
] as const;

/** The income bucket of a shipped item, from the item's category (its `group`). */
export function incomeBucket(id: string): string {
  if (id === STONE) return "gathered";
  switch (itemById(id)?.group) {
    case "Crops":
    case "Fruit":
      return "crops";
    case "Forage":
      return "forage";
    case "Wood and fibre":
      return "gathered";
    case "Fish and rods":
      return "fish";
    case "Animal goods":
      return "animal";
    case "Artisan goods":
      return "artisan";
    case "Mining":
    case "Weapons and creature drops":
      return "mining";
    case "Dishes":
      return "dishes";
    default:
      return "other";
  }
}

/** The sink bucket of an item bought in a shop. */
export function purchaseSink(id: string): string {
  const group = itemById(id)?.group;
  if (group === "Seeds and saplings")
    return id.includes("sapling") ? "saplings" : "seeds";
  if (group === "Mining") return "ore and coal";
  if (group === "Fish and rods") return "fishing gear";
  if (group === "Machines, sprinklers and chests") return "sprinklers";
  return "other";
}

/** The sink for money a bot task spent beyond item purchases (herd, builders, backpack). */
export function taskSink(task: string): string {
  switch (task) {
    case "herd":
    case "animals":
      return "animals";
    case "carpenter":
    case "pack":
      return "buildings";
    default:
      return `other (${task})`;
  }
}

export type Flows = Record<string, number>;

/** Gold in and out since the last reset, by bucket. */
export class Ledger {
  income: Flows = {};
  spend: Flows = {};
  earn(bucket: string, n: number): void {
    if (n !== 0) this.income[bucket] = (this.income[bucket] ?? 0) + n;
  }

  pay(bucket: string, n: number): void {
    if (n !== 0) this.spend[bucket] = (this.spend[bucket] ?? 0) + n;
  }

  /** Close a season: hand back the flows and start empty ones. */
  take(): { income: Flows; spend: Flows } {
    const out = { income: this.income, spend: this.spend };
    this.income = {};
    this.spend = {};
    return out;
  }
}

/** Fold detailed buckets ("other (task)") into the named ones, for printing. */
export function collapse(flows: Flows): Flows {
  const out: Flows = {};
  for (const [k, v] of Object.entries(flows)) {
    const key = k.startsWith("other") ? "other" : k;
    out[key] = (out[key] ?? 0) + v;
  }
  return out;
}

export const sumOf = (f: Flows): number =>
  Object.values(f).reduce((a, b) => a + b, 0);

/** The p-th quantile (0 to 1), lower rank, so p = 0.5 matches the sim's median. */
export function quantile(xs: number[], p: number): number {
  const s = [...xs].sort((a, b) => a - b);
  return s.length === 0 ? NaN : (s[Math.floor((s.length - 1) * p)] as number);
}
