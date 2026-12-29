import { dateOf } from "./calendar";
import { FORAGE } from "./forage";
import { cleanName } from "./guards";
import { noteFarmCall } from "./guides";
import type { PetKind } from "./look";
import type { GameState } from "./save";
import type { FarmMap } from "./map";
import { isRaining } from "./weather";
import giftData from "../content/pet-gifts.json";

/**
 * The pet (`docs/design/122_pet.md`, numbers in note 07). Rules only: the
 * arrival scene, the walking keeper, the bowl object and dropping a gift on
 * the ground at the pet's tile are scene matters for a later package.
 */

/** Friendship runs 0 to this (Stardew's 1,000 points). */
export const PET_MAX_FRIENDSHIP = 1000;
/** Points for the first petting of a day. */
export const PET_PET_POINTS = 12;
/** Points the next morning for a bowl filled the day before (not on a rainy morning). */
export const PET_BOWL_POINTS = 6;
/** Chance of a gift on the first petting of a day, at full friendship only. */
export const PET_GIFT_CHANCE = 0.2;
/** The first day the pet can arrive (the first dry morning from this day). */
export const PET_ARRIVAL_DAY = 3;
export const PET_NAME_MAX = 12;
export const DEFAULT_PET_NAMES: Record<PetKind, string> = {
  cat: "Biscuit",
  dog: "Rusty",
  fox: "Ember",
  beaver: "Chip",
};

export interface PetState {
  arrived: boolean;
  name: string;
  /** 0 to PET_MAX_FRIENDSHIP. Never falls. */
  friendship: number;
  pettedToday: boolean;
  /** Full now: filled with the can today, or by rain. Counted overnight, then it empties. */
  bowlFull: boolean;
}

export function newPet(): PetState {
  return {
    arrived: false,
    name: "",
    friendship: 0,
    pettedToday: false,
    bowlFull: false,
  };
}

export function savePet(p: PetState): PetState {
  return { ...p };
}

export function loadPet(raw: unknown): PetState {
  const out = newPet();
  if (typeof raw !== "object" || raw === null) return out;
  const r = raw as Record<string, unknown>;
  out.arrived = r.arrived === true;
  if (!out.arrived) return out;
  out.name = typeof r.name === "string" ? cleanName(r.name, PET_NAME_MAX) : "";
  const f = typeof r.friendship === "number" ? Math.floor(r.friendship) : 0;
  out.friendship = Number.isFinite(f)
    ? Math.min(PET_MAX_FRIENDSHIP, Math.max(0, f))
    : 0;
  out.pettedToday = r.pettedToday === true;
  out.bowlFull = r.bowlFull === true;
  return out;
}

/** True on the first morning without rain from day 3, while the pet has not arrived (ruling 4). */
export function petArrivesNow(g: GameState): boolean {
  return (
    !g.pet.arrived &&
    g.day.clock.day >= PET_ARRIVAL_DAY &&
    // One caller a morning: the cave's question and the Orders Board go first (note 148, player m2).
    !g.cave.due(g.day.clock.day) &&
    !g.orders.introDue(g.day.clock.day) &&
    g.story.guides?.farmDay !== g.day.clock.day &&
    !isRaining(g.weather)
  );
}

/** The name a pet gets when the player gives none: another where an animal on the farm has it (note 148). */
export function petNameOffer(g: GameState): string {
  const taken = g.animals.animals.map((a) => a.name);
  const own = DEFAULT_PET_NAMES[g.look.pet.kind];
  return (
    [own, ...Object.values(DEFAULT_PET_NAMES), "Pip"].find(
      (n) => !taken.includes(n),
    ) ?? own
  );
}

/** The player names the pet. Blank gets the kind's default; the name is trimmed to 12 characters. */
export function adoptPet(g: GameState, name: string): void {
  if (g.pet.arrived) return;
  g.pet.arrived = true;
  g.pet.name = cleanName(name, PET_NAME_MAX) || petNameOffer(g);
  noteFarmCall(g);
}

export interface PetResult {
  /** False when it was already petted today (no points, no gift roll). */
  first: boolean;
  gained: number;
  /** An item id to drop at the pet's feet (the caller places it). */
  gift?: string;
}

interface GiftEntry {
  item: string;
  weight: number;
}

/** Pick one gift id for a kind from its weighted list; "@season-forage" means a forage item in season. */
export function pickGift(
  kind: PetKind,
  season: string,
  random: () => number,
): string | undefined {
  const list = (giftData as Record<string, GiftEntry[]>)[kind] ?? [];
  const total = list.reduce((s, e) => s + e.weight, 0);
  if (total <= 0) return undefined;
  let roll = random() * total;
  let chosen = list[list.length - 1]!;
  for (const e of list) {
    roll -= e.weight;
    if (roll < 0) {
      chosen = e;
      break;
    }
  }
  if (chosen.item !== "@season-forage") return chosen.item;
  const pool = FORAGE.filter(
    (f) => f.seasons.includes(season as never) && !f.bush,
  );
  if (pool.length === 0) return undefined;
  return pool[Math.min(pool.length - 1, Math.floor(random() * pool.length))]!
    .id;
}

/** Pet the pet: points and a gift chance on the first petting of the day only (rulings 5 and 6). */
export function petPet(
  g: GameState,
  random: () => number,
): PetResult | undefined {
  const p = g.pet;
  if (!p.arrived) return undefined;
  if (p.pettedToday) return { first: false, gained: 0 };
  p.pettedToday = true;
  const wasMax = p.friendship >= PET_MAX_FRIENDSHIP;
  const before = p.friendship;
  p.friendship = Math.min(PET_MAX_FRIENDSHIP, before + PET_PET_POINTS);
  const res: PetResult = { first: true, gained: p.friendship - before };
  if (wasMax && random() < PET_GIFT_CHANCE) {
    const gift = pickGift(
      g.look.pet.kind,
      dateOf(g.day.clock.day).season,
      random,
    );
    if (gift) res.gift = gift;
  }
  return res;
}

/** The watering can on the bowl. Returns false when there is no pet or the bowl was full. */
export function fillBowl(g: GameState): boolean {
  if (!g.pet.arrived || g.pet.bowlFull) return false;
  g.pet.bowlFull = true;
  return true;
}

/**
 * The night, called once the new day's weather is set (`g.weather`): +6 for a
 * full bowl when the morning is dry, the bowl empties (rain refills it), and
 * the petting resets. No loss for neglect.
 */
export function endDayPet(g: GameState): void {
  const p = g.pet;
  if (!p.arrived) return;
  const rainy = isRaining(g.weather);
  if (p.bowlFull && !rainy)
    p.friendship = Math.min(PET_MAX_FRIENDSHIP, p.friendship + PET_BOWL_POINTS);
  p.bowlFull = rainy;
  p.pettedToday = false;
}

/**
 * The tile of the water bowl (note 122): one tile right of the tile outside the farmhouse door
 * (the `from_house` entry), else the first free tile beside it. Undefined on a map with no
 * farmhouse door, so only the home farm has a bowl.
 */
export function bowlTile(map: FarmMap): { x: number; y: number } | undefined {
  const e = map.entry("from_house");
  if (!e) return undefined;
  const tx = Math.floor(e.x);
  const ty = Math.floor(e.y);
  for (const [dx, dy] of [
    [1, 0],
    [-1, 0],
    [1, 1],
    [-1, 1],
    [2, 0],
  ] as const) {
    if (!map.isBlocked(tx + dx, ty + dy)) return { x: tx + dx, y: ty + dy };
  }
  return undefined;
}
