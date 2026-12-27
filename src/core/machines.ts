import type { Outcome } from "./actions";
import { rngOf } from "./rng";
import { DAY_START } from "./clock";
import { dateOf } from "./calendar";
import { FLOWER_HONEY_PRICE, flowerHoneyId, HONEY } from "./artisan";
import { isFlowerCrop } from "./crops";
import { itemById, WAX } from "./items";
import type { FarmMap } from "./map";
import {
  BEE_MINUTES,
  machineById,
  MINUTES_PER_DAY,
  processFor,
  WAX_CHANCE,
} from "./processing";
import type { GameState } from "./save";
import { isClear } from "./actions";
import { canStand } from "./furniture";
import { isIndoorMachineMap, mayPlaceOn, placeTag } from "./placeables";
import { tileKey } from "./tilekey";

/** A batch in a machine: what it makes and when it is done, in machine minutes. */
export interface MachineJob {
  output: string;
  count: number;
  doneAt: number;
  /** What was put in, given back if the machine is picked up while working. */
  input?: { item: string; use: number; also?: { item: string; use: number } };
}

export interface PlacedMachine {
  x: number;
  y: number;
  id: string;
  /** Indoor machines only: the house or shed map it stands on. Absent on the farm. */
  map?: string;
  job?: MachineJob;
}

/**
 * Machine time: 1,600 minutes a day, the 1,200 awake plus 400 overnight
 * (`07_tuning_numbers.md`). A batch finishes overnight and while the player
 * is away.
 */
export function machineMinutes(g: GameState): number {
  return (
    (g.day.clock.day - 1) * MINUTES_PER_DAY + (g.day.clock.minutes - DAY_START)
  );
}

/** The machines standing on the farm, or (the indoor list) on house and shed floors, keyed by map and tile. */
export class Machines {
  private placed = new Map<string, PlacedMachine>();

  private key(x: number, y: number, mapId?: string): string {
    return mapId === undefined ? tileKey(x, y) : `${mapId}|${tileKey(x, y)}`;
  }

  save(): PlacedMachine[] {
    return [...this.placed.values()].map((m) => ({
      ...m,
      job: m.job ? { ...m.job } : undefined,
    }));
  }

  load(saved: PlacedMachine[]): void {
    this.placed = new Map(
      saved.map((m) => [
        this.key(m.x, m.y, m.map),
        { ...m, job: m.job ? { ...m.job } : undefined },
      ]),
    );
  }

  *each(): Generator<PlacedMachine> {
    yield* this.placed.values();
  }

  /** The machine on a tile, if any. */
  get(x: number, y: number, mapId?: string): PlacedMachine | undefined {
    return this.placed.get(this.key(x, y, mapId));
  }

  /** The machine id on a tile, if any. */
  at(x: number, y: number, mapId?: string): string | undefined {
    return this.get(x, y, mapId)?.id;
  }

  get count(): number {
    return this.placed.size;
  }

  add(m: PlacedMachine): boolean {
    const k = this.key(m.x, m.y, m.map);
    if (!machineById(m.id) || this.placed.has(k)) return false;
    this.placed.set(k, m);
    return true;
  }

  remove(x: number, y: number, mapId?: string): PlacedMachine | undefined {
    const m = this.get(x, y, mapId);
    this.placed.delete(this.key(x, y, mapId));
    return m;
  }
}

const fail = (reason: string): Outcome => ({ ok: false, reason });

/**
 * The list a map's machines live in: the indoor list for a house or shed floor (owner 2026-11-25, as
 * Stardew), the farm world's list for everything else.
 */
export function machinesOn(g: GameState, mapId?: string): Machines {
  return mapId !== undefined && isIndoorMachineMap(mapId)
    ? g.indoorMachines
    : g.machines;
}

const nameOf = (id: string) => itemById(id)?.name ?? id;

/** How far a bee house reaches for a flower, in tiles (note 91, placeholder). */
export const BEE_RANGE = 5;

/**
 * The honey a bee house makes now (note 91): the flower honey of the nearest
 * flower crop within `BEE_RANGE` tiles, growing or ripe (a flower pot would
 * count too, but there are none yet), else plain honey. Nearest by tile
 * distance, ties to the first by id.
 */
export function honeyFor(g: GameState, m: PlacedMachine): string {
  let best: { flower: string; d: number } | undefined;
  for (const { x, y, plot } of g.farm.each()) {
    const id = plot.crop?.id;
    if (!id || !isFlowerCrop(id) || !(id in FLOWER_HONEY_PRICE)) continue;
    const d = Math.max(Math.abs(x - m.x), Math.abs(y - m.y));
    if (d > BEE_RANGE) continue;
    if (!best || d < best.d || (d === best.d && id < best.flower))
      best = { flower: id, d };
  }
  return best ? flowerHoneyId(best.flower) : HONEY;
}

/** The item a job gives now: a bee house's honey takes the flower in reach at that moment. */
const outputOf = (g: GameState, m: PlacedMachine, output: string): string =>
  m.id === "bee-house" && output === HONEY ? honeyFor(g, m) : output;

/** True in winter, when a bee house keeps its timer but makes no honey (SC-50). */
export function restingBees(g: GameState, m: PlacedMachine): boolean {
  return m.id === "bee-house" && dateOf(g.day.clock.day).season === "winter";
}

/** True when a job is in and finished. A bee house is not ready in winter. */
export function jobDone(g: GameState, m: PlacedMachine): boolean {
  if (machineById(m.id)?.bin) return (m.job?.count ?? 0) > 0;
  return (
    m.job !== undefined &&
    machineMinutes(g) >= m.job.doneAt &&
    !restingBees(g, m)
  );
}

/** Machine minutes left, or undefined with no job. 0 when done. */
export function minutesLeft(
  g: GameState,
  m: PlacedMachine,
): number | undefined {
  return m.job ? Math.max(m.job.doneAt - machineMinutes(g), 0) : undefined;
}

/** Words for how long a batch has left: "about 2 days", "about 3 hours". */
export function waitText(minutes: number): string {
  if (minutes <= 0) return "done";
  if (minutes >= MINUTES_PER_DAY)
    return `about ${Math.round(minutes / MINUTES_PER_DAY)} day${minutes >= 1.5 * MINUTES_PER_DAY ? "s" : ""}`;
  if (minutes >= 60) return `about ${Math.round(minutes / 60)} hours`;
  return "under an hour";
}

/** What a machine is doing, for the message when the player uses it. */
export function statusText(
  g: GameState,
  x: number,
  y: number,
  mapId?: string,
): string {
  const m = machinesOn(g, mapId).get(x, y, mapId);
  if (!m) return "";
  const name = nameOf(m.id);
  if (!m.job || (machineById(m.id)?.bin && m.job.count === 0))
    return `The ${name.toLowerCase()} is empty.`;
  if (machineById(m.id)?.bin)
    return `${m.job.count} ${nameOf(m.job.output).toLowerCase()} inside.`;
  if (restingBees(g, m)) return "The bees rest until spring.";
  const left = minutesLeft(g, m) ?? 0;
  const output = outputOf(g, m, m.job.output);
  return left <= 0
    ? `The ${nameOf(output).toLowerCase()} is ready.`
    : `${nameOf(output)}: ${waitText(left)}.`;
}

/**
 * Stand a machine from the backpack on clear, diggable ground. Free, like a
 * sprinkler. A bee house starts its first batch at once.
 */
export function placeMachine(
  g: GameState,
  map: FarmMap,
  x: number,
  y: number,
  id: string,
  mapId?: string,
): Outcome {
  if (g.day.over) return fail("exhausted");
  const def = machineById(id);
  if (!def) return fail("not a machine");
  if (def.cellar) return fail("not a machine");
  if (g.inventory.count(id) < 1) return fail("no machine");
  const indoor =
    mapId !== undefined && isIndoorMachineMap(mapId) ? mapId : undefined;
  // Indoors the tile is open floor (the furniture rule); outdoors it is clear ground.
  const free =
    indoor !== undefined
      ? canStand(g, map, indoor, x, y)
      : isClear(g, map, x, y);
  if (!mayPlaceOn(id, placeTag(map, mapId)) || !free)
    return fail("cannot place here");
  g.inventory.remove(id);
  machinesOn(g, mapId).add({
    x,
    y,
    ...(indoor !== undefined ? { map: indoor } : {}),
    id,
    job: def.bin
      ? { output: def.bin.output, count: 0, doneAt: 0 }
      : def.auto
        ? {
            output: HONEY,
            count: 1,
            doneAt: machineMinutes(g) + BEE_MINUTES,
          }
        : undefined,
  });
  return { ok: true };
}

/** Put the held item into the machine on a tile and start a batch. */
export function loadMachine(
  g: GameState,
  x: number,
  y: number,
  item: string,
  random: () => number = rngOf(g),
  mapId?: string,
): Outcome {
  if (g.day.over) return fail("exhausted");
  const m = machinesOn(g, mapId).get(x, y, mapId);
  if (!m) return fail("no machine here");
  const def = machineById(m.id);
  if (def?.auto || def?.bin) return fail("takes nothing");
  if (m.job) return fail("machine busy");
  const p = processFor(m.id, item, random, g.mines.deepest);
  if (!p) return fail("machine will not take that");
  if (g.inventory.count(item) < p.use) return fail(`takes ${p.use} at once`);
  if (p.also && g.inventory.count(p.also.item) < p.also.use)
    return fail(`needs ${p.also.use} ${nameOf(p.also.item).toLowerCase()}`);
  g.inventory.remove(item, p.use);
  if (p.also) g.inventory.remove(p.also.item, p.also.use);
  m.job = {
    output: p.output,
    count: p.count,
    doneAt: machineMinutes(g) + p.minutes,
    input: { item, use: p.use, also: p.also && { ...p.also } },
  };
  return {
    ok: true,
    note: `${nameOf(p.output)}: ${waitText(p.minutes)}.`,
  };
}

/** Morning: each worm bin makes its day's goods, up to what it holds. */
export function fillBins(g: GameState, random: () => number): void {
  for (const m of [...g.machines.each(), ...g.indoorMachines.each()]) {
    const bin = machineById(m.id)?.bin;
    if (!bin) continue;
    const made = bin.min + Math.floor(random() * (bin.max - bin.min + 1));
    const had = m.job?.count ?? 0;
    m.job = {
      output: bin.output,
      count: Math.min(had + made, bin.cap),
      doneAt: 0,
    };
  }
}

/** Take a finished batch. A bee house starts the next one. */
export function collectMachine(
  g: GameState,
  x: number,
  y: number,
  random: () => number = rngOf(g),
  mapId?: string,
): Outcome {
  if (g.day.over) return fail("exhausted");
  const m = machinesOn(g, mapId).get(x, y, mapId);
  if (!m) return fail("no machine here");
  if (!m.job) return fail("machine empty");
  if (!jobDone(g, m)) return fail("machine busy");
  if (machineById(m.id)?.bin) {
    // A bin gives what the backpack holds and keeps the rest.
    const take = Math.min(m.job.count, g.inventory.room(m.job.output));
    if (take < 1 || !g.inventory.add(m.job.output, take))
      return fail("backpack full");
    m.job.count -= take;
    return { ok: true, item: m.job.output };
  }
  const made = m.job.output;
  const output = outputOf(g, m, made);
  const { count } = m.job;
  if (g.inventory.room(output) < count) return fail("backpack full");
  g.inventory.add(output, count);
  // A bee house sometimes gives beeswax too, if there is room for it.
  if (
    machineById(m.id)?.auto &&
    random() < WAX_CHANCE &&
    g.inventory.room(WAX) >= 1
  )
    g.inventory.add(WAX, 1);
  const def = machineById(m.id);
  const again =
    def?.repeats && m.job.input
      ? processFor(m.id, m.job.input.item)
      : undefined;
  m.job = def?.auto
    ? { output: made, count: 1, doneAt: machineMinutes(g) + BEE_MINUTES }
    : again
      ? {
          output: made,
          count: 1,
          doneAt: machineMinutes(g) + again.minutes,
          input: m.job.input,
        }
      : undefined;
  return { ok: true, item: output };
}

/**
 * The hand on a machine: collect a done batch, else take the machine up. A
 * working machine can be picked up too: the batch is cancelled and the input
 * comes back (SC-50, SC-66). A bee house loses its batch. If the backpack
 * cannot hold the machine and its input, nothing changes.
 */
export function handOnMachine(
  g: GameState,
  x: number,
  y: number,
  mapId?: string,
): Outcome {
  const m = machinesOn(g, mapId).get(x, y, mapId);
  if (!m) return fail("no machine here");
  if (jobDone(g, m)) return collectMachine(g, x, y, undefined, mapId);
  if (g.day.over) return fail("exhausted");
  const counts: Record<string, number> = { [m.id]: 1 };
  const input = m.job?.input;
  if (input) {
    counts[input.item] = (counts[input.item] ?? 0) + input.use;
    if (input.also)
      counts[input.also.item] = (counts[input.also.item] ?? 0) + input.also.use;
  }
  // Try the lot, and undo if any of it does not fit.
  const added: [string, number][] = [];
  for (const [id, n] of Object.entries(counts)) {
    if (g.inventory.room(id) < n || !g.inventory.add(id, n)) {
      for (const [a, k] of added) g.inventory.remove(a, k);
      return fail("backpack full");
    }
    added.push([id, n]);
  }
  machinesOn(g, mapId).remove(x, y, mapId);
  return { ok: true, item: m.id };
}
