import {
  BUILDINGS,
  GROW_DAYS,
  MAX_FRIENDSHIP,
  MAX_MOOD,
  SPECIES,
  animalsIn,
  buyAnimal,
  capacityOf,
  isBuilt,
  rollCoat,
  siteOf,
  tierOf,
  type Building,
  type Species,
} from "./animals";
import {
  CABIN_PRICE,
  buyCabin,
  cabinRect,
  demolishCabin,
  freeCabins,
  newCabinBook,
  type CabinStyle,
} from "./cabins";
import { cabinBlockers } from "./cabinmove";
import { stockCellar } from "./cask";
import { farmMapOf, farmTypeById } from "./farmtypes";
import { newHorse } from "./horse";
import { MAX_HOUSE_TIER } from "./house";
import { itemById } from "./items";
import { BUILT_FLOORS, CAMP_EVERY, bandOf, isCampFloor } from "./mines";
import {
  buildingRects,
  clearSoilUnder,
  footprintAt,
  placementBlockers,
} from "./placement";
import type { GameState } from "./save";
import type { Skill } from "./skills";
import { applyStatePatch } from "./statepatch";
import { giveBedroomBeds } from "./bedroombed";
import type { Weather } from "./weather";

/**
 * Edits for the dev-only debug menu and console hooks (`42_debug_menu.md`).
 * They set state directly but keep the game's own limits: stack size, slot
 * count and the skill levels. Nothing here is a game feature.
 */

/** Add or take money. Never goes below zero. */
export function giveMoney(g: GameState, amount: number): void {
  g.money = Math.max(0, g.money + amount);
}

/** Add items to the backpack. Fails for an unknown id or if they do not fit. */
export function giveItem(
  g: GameState,
  id: string,
  n: number,
): "ok" | "unknown" | "full" {
  if (!itemById(id)) return "unknown";
  return g.inventory.add(id, n) ? "ok" : "full";
}

/** Add skill XP. Returns the new level if it rose, so the caller can react. */
export function giveXp(
  g: GameState,
  skill: Skill,
  amount: number,
): number | undefined {
  return g.skills.gain(skill, amount);
}

/** Set today's weather. Tomorrow's forecast is left alone. */
export function setWeather(g: GameState, weather: Weather): void {
  g.weather = weather;
}

/** Move the house tier up or down, within range. Any build is left as is. */
export function stepHouseTier(g: GameState, step: number): void {
  g.houseTier = Math.min(Math.max(g.houseTier + step, 0), MAX_HOUSE_TIER);
  stockCellar(g);
  giveBedroomBeds(g);
}

/** Finish the carpenter's build now. Returns false if none was under way. */
export function finishBuild(g: GameState): boolean {
  if (!g.houseBuild) return false;
  g.houseTier = g.houseBuild.tier;
  stockCellar(g);
  giveBedroomBeds(g);
  g.houseBuild = undefined;
  return true;
}

/** The free tile nearest to `from` on the farm, or undefined when `free` says no everywhere. */
function nearestTile(
  g: GameState,
  from: { x: number; y: number },
  free: (x: number, y: number) => boolean,
): { x: number; y: number } | undefined {
  const map = farmMapOf(g);
  const tiles: { x: number; y: number; d: number }[] = [];
  for (let y = 0; y < map.height; y++)
    for (let x = 0; x < map.width; x++)
      tiles.push({ x, y, d: (x - from.x) ** 2 + (y - from.y) ** 2 });
  tiles.sort((a, b) => a.d - b.d);
  return tiles.find((t) => free(t.x, t.y));
}

/** The tier of a coop, barn or stable, 0 when it is not built. */
export function debugBuildingTier(g: GameState, b: Building): number {
  return isBuilt(g.animals, b) ? tierOf(g.animals, b) : 0;
}

/**
 * Set a coop, barn or stable to a tier at once and free, 0 for none (note 42). A new one stands on its
 * usual site, or the nearest free spot by the placement rules. Returns why not, or undefined when done.
 */
export function setBuildingTier(
  g: GameState,
  b: Building,
  tier: number,
): string | undefined {
  const a = g.animals;
  const { noun, maxTier, capacities } = BUILDINGS[b];
  if (tier < 0 || tier > maxTier) return `The ${noun} has no tier ${tier}.`;
  const living = animalsIn(g, b);
  if (
    living.length > (tier === 0 ? 0 : capacities[tier - 1]!) ||
    living.some((x) => SPECIES[x.species].tier > tier)
  )
    return `The ${noun} has animals that need this tier. Sell them first.`;
  if (b === "coop" && a.incubator && tier < tierOf(a, b))
    return "There is an egg in the incubator. Wait for it to hatch.";
  const ordered = a.build?.building === b;
  if (tier > 0 && !isBuilt(a, b) && !ordered) {
    const map = farmMapOf(g);
    const mapId = farmTypeById(g.farmType).map;
    const usual = siteOf(g, b, mapId);
    const spot =
      usual &&
      nearestTile(
        g,
        usual,
        (x, y) => placementBlockers(g, map, mapId, b, x, y).length === 0,
      );
    if (!spot) return `There is no free spot for a ${noun}. Clear some ground.`;
    a.sites[b] = { x: spot.x, y: spot.y };
    clearSoilUnder(g, footprintAt(b, spot.x, spot.y));
  }
  if (ordered) a.build = undefined;
  if (b === "coop") {
    a.coopBuilt = tier > 0;
    a.tier = Math.max(1, tier);
    if (tier === 0) {
      a.heaters.coop = false;
      a.bench.coop = 0;
    }
  } else if (b === "barn") {
    a.barnBuilt = tier > 0;
    a.barnTier = Math.max(1, tier);
    if (tier === 0) {
      a.heaters.barn = false;
      a.bench.barn = 0;
    }
  } else {
    a.stableBuilt = tier > 0;
    if (tier === 0) {
      a.horse = newHorse();
      a.mounted = false;
    }
  }
  if (tier === 0) delete a.sites[b];
  return undefined;
}

/**
 * Add an animal free of charge, young or grown (note 42). Its coop or barn is built, or raised a tier, when
 * the animal needs it. Returns why not, or undefined when done.
 */
export function addAnimal(
  g: GameState,
  species: Species,
  grown: boolean,
  random: () => number = Math.random,
): string | undefined {
  const { building, tier: needs, price, name } = SPECIES[species];
  const { noun, maxTier } = BUILDINGS[building];
  const living = animalsIn(g, building).length;
  let tier = Math.max(needs, debugBuildingTier(g, building));
  while (tier <= maxTier && capacityOf(building, tier) <= living) tier++;
  if (tier > maxTier) return `The ${noun} is full.`;
  if (tier !== debugBuildingTier(g, building)) {
    const problem = setBuildingTier(g, building, tier);
    if (problem !== undefined) return problem;
  }
  const money = g.money;
  g.money = money + price;
  const a = buyAnimal(g, species, "", rollCoat(species, random));
  g.money = money;
  if (!a) return `${name} could not be added.`;
  if (grown) {
    a.age = GROW_DAYS;
    a.fresh = false;
  }
  return undefined;
}

/** Take away the newest animal of a species. False if there is none. */
export function removeAnimal(g: GameState, species: Species): boolean {
  const list = g.animals.animals;
  const at = list.map((a) => a.species).lastIndexOf(species);
  if (at < 0) return false;
  list.splice(at, 1);
  return true;
}

/** Make every animal hungry and not petted today, with empty benches, to try both again. */
export function resetAnimalDay(g: GameState): void {
  for (const a of g.animals.animals) a.fed = a.petted = a.fresh = false;
  g.animals.bench = { coop: 0, barn: 0 };
}

/** Give every animal full hearts and the best mood. */
export function gladAnimals(g: GameState): void {
  for (const a of g.animals.animals) {
    a.friendship = MAX_FRIENDSHIP;
    a.mood = MAX_MOOD;
  }
}

/** Put the silo up on the free spot nearest its usual one, or take it down with its hay. */
export function setSilo(g: GameState, built: boolean): string | undefined {
  const a = g.animals;
  if (built && !a.silo && a.siloDays <= 0) {
    const map = farmMapOf(g);
    const mapId = farmTypeById(g.farmType).map;
    const usual = siteOf(g, "silo", mapId);
    const spot =
      usual &&
      nearestTile(
        g,
        usual,
        (x, y) => placementBlockers(g, map, mapId, "silo", x, y).length === 0,
      );
    if (!spot) return "There is no free spot for a silo. Clear some ground.";
    a.sites.silo = { x: spot.x, y: spot.y };
    clearSoilUnder(g, footprintAt("silo", spot.x, spot.y));
  }
  a.silo = built;
  a.siloDays = 0;
  if (!built) {
    a.hay = 0;
    delete a.sites.silo;
  }
  return undefined;
}

/** Repair the greenhouse by filling the Larder, and the room before it that opens it. Returns why not, or undefined. */
export function repairGreenhouse(g: GameState): string | undefined {
  return applyStatePatch(g, { hallRooms: ["foragers-shelf", "larder"] })
    .problems[0];
}

/** Stand a free cabin of a style at the free spot nearest the coop's usual site. Returns why not, or undefined. */
export function addCabin(g: GameState, style: CabinStyle): string | undefined {
  const map = farmMapOf(g);
  const mapId = farmTypeById(g.farmType).map;
  // Two clear tiles around every building and cabin, so no door is shut in.
  const taken = [
    ...buildingRects(g, mapId),
    ...(g.cabins?.cabins ?? []).map((c) => cabinRect(c)),
  ];
  type Box = ReturnType<typeof cabinRect>;
  const near = (a: Box, b: Box) =>
    a.x < b.x + b.w + 2 &&
    b.x < a.x + a.w + 2 &&
    a.y < b.y + b.h + 2 &&
    b.y < a.y + a.h + 2;
  const spot = nearestTile(
    g,
    siteOf(g, "coop", mapId) ?? { x: 0, y: 0 },
    (x, y) =>
      !taken.some((r) => near(r, cabinRect({ x, y }))) &&
      cabinBlockers(g, map, mapId, -1, x, y).length === 0,
  );
  if (!spot) return "There is no free spot for a cabin. Clear some ground.";
  const book = g.cabins ?? newCabinBook("converted");
  const site = { x: spot.x, y: spot.y };
  const r = buyCabin(book, CABIN_PRICE, site, () => false, style);
  if (!r.ok)
    return r.reason === "cap"
      ? "The farm has all the cabins it can hold."
      : "The cabin will not go there.";
  g.cabins = r.book;
  clearSoilUnder(g, cabinRect(site));
  return undefined;
}

/** Take down the newest cabin nobody lives in. False if there is none. */
export function removeFreeCabin(g: GameState): boolean {
  const last = g.cabins && freeCabins(g.cabins).at(-1);
  if (!g.cabins || !last) return false;
  g.cabins = demolishCabin(g.cabins, last.id)?.book ?? g.cabins;
  return true;
}

/** Fill energy to the maximum. */
export function refillEnergy(g: GameState): void {
  g.day.energy.restore(g.day.energy.max);
}

/** A map the debug menu can jump to, with its ways in (note 42, Go to). */
export interface DebugPlace {
  map: string;
  /** Indoors: the map has a "door" entry (houses, shops, rooms); else outdoors. */
  group: "Indoors" | "Outdoors";
  /** Entry names, "door" first, then the rest in map order, each once. */
  entries: string[];
}

/** Every map by id with its entries, grouped indoors and outdoors, sorted by id. Maps with no entry are left out. */
export function debugPlaces(maps: {
  ids: readonly string[];
  get(id: string): { entries: readonly { name: string }[] };
}): DebugPlace[] {
  return [...maps.ids]
    .sort()
    .map((map): DebugPlace => {
      const names = [...new Set(maps.get(map).entries.map((e) => e.name))];
      const door = names.includes("door");
      return {
        map,
        group: door ? "Indoors" : "Outdoors",
        entries: door ? ["door", ...names.filter((n) => n !== "door")] : names,
      };
    })
    .filter((p) => p.entries.length > 0);
}

/** The jumps with a button of their own on the top list (note 42, Quick go). */
export const DEBUG_QUICK_GO: readonly {
  text: string;
  map: string;
  entry: string;
}[] = [
  { text: "Secret Woods", map: "secret-woods", entry: "from_forest" },
  { text: "Mine, outside", map: "mountain", entry: "from_mine" },
  { text: "Mine, inside", map: "mine", entry: "door" },
];

/** Ten mine floors on one row of the debug menu's Mine level list. */
export interface DebugFloors {
  label: string;
  band: string;
  floors: { floor: number; camp: boolean }[];
}

/** Every built mine floor in tens, with its band's name (note 42, Mine level). */
export function debugFloors(): DebugFloors[] {
  const out: DebugFloors[] = [];
  for (let from = 1; from <= BUILT_FLOORS; from += CAMP_EVERY) {
    const to = Math.min(from + CAMP_EVERY - 1, BUILT_FLOORS);
    out.push({
      label: `Floors ${from} to ${to}`,
      band: bandOf(from).name,
      floors: Array.from({ length: to - from + 1 }, (_, i) => ({
        floor: from + i,
        camp: isCampFloor(from + i),
      })),
    });
  }
  return out;
}

/** The whole hours the debug menu offers, in minutes since midnight: 6:00 to 1:00 (the day ends at 2:00). */
export function debugHours(): number[] {
  return Array.from({ length: 20 }, (_, i) => (6 + i) * 60);
}
