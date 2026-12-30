import { withArticle } from "./itemwords";
import letterData from "../content/letters.json";
import {
  BUILDINGS,
  HAY_PRICE,
  SPECIES,
  isAdult,
  type SpeciesInfo,
} from "./animals";
import { ARTIFACTS } from "./artifacts";
import { categoryOf } from "./artisan";
import { BUNDLES, type BundleItem } from "./bundles";
import { DAYS_PER_SEASON, SEASONS, dateOf, type Season } from "./calendar";
import { dishKnown, kitchenOpen } from "./cooking";
import { known, recipeById, type Recipe, type RecipeSource } from "./crafting";
import { cropById, type CropDef } from "./crops";
import { dishById, type Dish } from "./dishes";
import { RODS, fishById, type FishDef, type Time, type Water } from "./fishing";
import { forageById, type ForageDef, type ForageField } from "./forage";
import { homeWorld } from "./areas";
import { areaOf } from "./valleymap";
import { FORAGE_AREAS } from "./forageareas";
import { MATURE_DAYS, fruitTreeById, type FruitTreeDef } from "./fruittrees";
import { furnitureById } from "./furniture";
import { greenhouseRepaired } from "./greenhouse";
import { itemById, seedId } from "./items";
import { BANDS } from "./mines";
import { BARS, COAL, ORES, coalFor, orePerBatch, type BarDef } from "./ore";
import { POT_ITEM, POT_PRICE, shellfishById, type ShellfishDef } from "./pots";
import type { GameState } from "./save";
import { rowOpen } from "./yeartwo";
import { shownNameOf } from "./villagers";

/**
 * Where goods come from (note 148, Goals). `whereFrom` says it in plain words for
 * every good a bundle can ask for, and `prospect` says whether a player can go after
 * it today. Both read the content data; the few facts that are in no data file are
 * the small table `BY_HAND`. Pure rules, free of Phaser.
 *
 * Places the player has to find alone (the Secret Woods, the cove) are never named.
 */

const SEASON_WORDS: Record<Season, string> = {
  spring: "spring",
  summer: "summer",
  fall: "fall",
  winter: "winter",
};

/** "spring, summer and fall" from a list. */
export function listWords(words: readonly string[], last = "and"): string {
  if (words.length < 2) return words[0] ?? "";
  return `${words.slice(0, -1).join(", ")} ${last} ${words[words.length - 1]}`;
}

const seasonWords = (s: readonly Season[]): string =>
  s.length >= SEASONS.length
    ? "every season"
    : listWords(s.map((x) => SEASON_WORDS[x]));

/** Names that take no "a" and no plural. */
const MASS = new Set([
  "garlic",
  "corn",
  "wheat",
  "kale",
  "horseradish",
  "winter-cress",
  "wild-ginger",
  "milk",
  "goat-milk",
  "wool",
  "honey",
  "cheese",
  "cloth",
  "oil",
  "hay",
  "wood",
  "stone",
  "fiber",
  "bread",
  "herb-tea",
  "green-tea",
  "pumpkin-soup",
  "mushroom-stew",
  "inn-custard",
  "harvest-hotpot",
  "fisher-stew",
  "innkeepers-roast",
  "garden-salad",
  "mayo-slaw",
]);

/** A good's name as it reads in a sentence. Fish are named creatures and keep their capital. */
export function goodWord(id: string): string {
  const name = itemById(id)?.name ?? id;
  return fishById(id) || shellfishById(id) ? name : name.toLowerCase();
}

function plural(word: string): string {
  if (/(ch|sh|s|x)$/.test(word)) return `${word}es`;
  if (/[^aeiou]y$/.test(word)) return `${word.slice(0, -1)}ies`;
  if (/(potato|tomato)$/.test(word)) return `${word}es`;
  return `${word}s`;
}

/** "1 egg", "2 eggs", "1 milk". */
const numbered = (id: string, n: number): string =>
  n > 1 ? countWord(id, n) : `1 ${goodWord(id)}`;

/** "a cauliflower", "an egg", "milk", "5 parsnips". */
export function countWord(id: string, n = 1): string {
  const word = goodWord(id);
  if (n > 1) return `${n} ${MASS.has(id) ? word : plural(word)}`;
  if (MASS.has(id)) return word;
  return `${/^[aeiou]/i.test(word) ? "an" : "a"} ${word}`;
}

// ---- learning a recipe ------------------------------------------------------

/**
 * How a recipe is learned, reading on from "You learn it". A letter names the friend
 * who writes it. Orders are named only when there is no other way.
 */
function learned(sources: RecipeSource[]): string {
  const ways = sources.flatMap((s): string[] => {
    if (s.kind === "level") return [`at ${s.skill} level ${s.level}`];
    if (s.kind === "glass") return ["from the weather glass"];
    if (s.kind === "bundle") {
      const name = BUNDLES.find((b) => b.id === s.bundle)?.name;
      return name ? [`from the ${name} bundle`] : [];
    }
    if (s.kind === "letter") {
      const t = letterData.find((l) => l.id === s.letter)?.trigger as
        { kind: string; villager?: string; hearts?: number } | undefined;
      return t?.kind === "hearts" && t.villager
        ? [
            `by letter from ${shownNameOf(t.villager) ?? "a friend"} at ${t.hearts} hearts`,
          ]
        : ["by letter from a friend"];
    }
    return [];
  });
  return ways.length ? listWords(ways, "or") : "as you go";
}

// ---- one sentence per kind of good ------------------------------------------

const lastBand = BANDS[BANDS.length - 1];

function cropText(c: CropDef): string {
  const seed = itemById(seedId(c.id))?.name.toLowerCase() ?? `${c.id} seeds`;
  const later = rowOpen(seedId(c.id), 1) ? "" : ", from your second year on";
  const sow = `Plant ${seed.endsWith("seed") ? `${seed}s` : seed} in ${listWords(c.seasons, "or")}.`;
  return `${sow} The general store in Hearthwell sells them for ${c.seedPrice}g${later}, and they take ${c.growDays} days to grow.`;
}

const AREA_WORDS: Record<string, string> = {
  forest: "in the Forest",
  mountain: "on the mountain",
  "delta:default": "on the Beach",
  "delta:marsh": "in the delta marsh",
};

const placesOf = new Map<string, { words: string[]; area: string }>();

/** The open places a wild good is found, the farm first. */
function foragePlaces(f: ForageDef): { words: string[]; area: string } {
  const had = placesOf.get(f.id);
  if (had) return had;
  const words = f.seasons.length ? ["on your farm"] : [];
  let area = "";
  for (const [id, a] of Object.entries(FORAGE_AREAS)) {
    const found = (rows: unknown): boolean =>
      JSON.stringify(rows ?? "").includes(`"${f.id}"`);
    for (const [table, rows] of Object.entries(a.tables)) {
      const word = AREA_WORDS[`${id}:${table}`] ?? AREA_WORDS[id];
      if (!word || (!found(rows) && !(table === "default" && found(a.patches))))
        continue;
      if (id === "delta" && !AREA_WORDS[`${id}:${table}`]) continue;
      words.push(word);
      area ||= id;
    }
  }
  const out = { words, area: area || "farm" };
  placesOf.set(f.id, out);
  return out;
}

/** A meadow flower is painted ground (note 148, player n6). */
export const PAINTED_FLOWER =
  "These only grow for looks. The wild things you can pick sparkle.";

/** Where a wild good lies today, the farm first: nobody is sent to look for a flower that is not there (note 148). */
function lyingOut(
  g: GameState,
  id: string,
): { place: string; outToday: true } | undefined {
  const here = (field: ForageField, map: string): string | undefined => {
    for (const s of field.each())
      if (s.id === id) return areaOf(map, s.x) ?? map;
    return undefined;
  };
  const home = here(homeWorld(g).forage, "farm");
  if (home) return { place: home, outToday: true };
  for (const [map, w] of Object.entries(g.areas)) {
    if (!AREA_WORDS[map] && map !== "delta") continue;
    const place = here(w.forage, map);
    if (place) return { place, outToday: true };
  }
  return undefined;
}

function forageText(f: ForageDef): string {
  const { words } = foragePlaces(f);
  const when =
    f.seasons.length === SEASONS.length
      ? "in every season"
      : `in ${seasonWords(f.seasons)}`;
  return f.rare
    ? `It is a rare find ${when}. Look ${listWords(words)}, and keep looking.`
    : `It grows wild ${when}. Look ${listWords(words, "or")}: what you can pick sparkles.`;
}

const WATER_WORDS: Partial<Record<Water, string>> = {
  river: "in the river at Hearthwell",
  "forest-lake": "in the Forest lake or your own farm pond",
  "mountain-lake": "in the mountain lake",
  "marsh-lake": "in the marsh lake in the delta",
  sea: "in the sea at the Beach",
};
const WATER_AREAS: Partial<Record<Water, string>> = {
  river: "hearthwell",
  "forest-lake": "forest",
  "mountain-lake": "mountain",
  "marsh-lake": "delta",
  sea: "beach",
};
const TIME_WORDS: Record<Time, string> = {
  any: "at any hour",
  dawn: "early, before 8:00",
  day: "by day",
  dusk: "at dusk, in the two hours before dark",
  night: "after dark",
  rain: "while it rains",
};
/** The same, short, for a goal's title. */
const TIME_SHORT: Record<Time, string> = {
  any: "",
  dawn: " before 8:00",
  day: "",
  dusk: " at dusk",
  night: " after dark",
  rain: " in the rain",
};

function fishText(f: FishDef): string {
  const rare = f.rarity === "rare" ? " It is rare, so give it time." : "";
  return `Fish ${WATER_WORDS[f.water] ?? "in the valley's waters"} in ${seasonWords(f.seasons)}, ${TIME_WORDS[f.time]}.${rare}`;
}

function shellText(s: ShellfishDef): string {
  const where =
    s.water === "fresh"
      ? "fresh water, a river or a lake,"
      : "the sea at the Beach";
  return `Set a baited shellfish pot in ${where} and look in it the next day. Rushie at the delta sells the pots for ${POT_PRICE}g, and the bait.`;
}

const animalsOf = (item: string): SpeciesInfo[] =>
  Object.values(SPECIES).filter((s) => s.item === item);

const houseOf = (s: SpeciesInfo): string =>
  (s.tier === 1
    ? BUILDINGS[s.building].name
    : BUILDINGS[s.building].upgrades[s.tier]!.name
  ).toLowerCase();

function animalText(item: string): string {
  const from = animalsOf(item).map(
    (s) => `${withArticle(s.name.toLowerCase())} in a ${houseOf(s)}`,
  );
  return `It comes from ${listWords(from, "or")}. Tilda the carpenter builds those, and Dilly at the Forest farmstead sells the young animals.`;
}

const floorsOf = (ore: string): number =>
  Math.min(
    ...BANDS.flatMap((b) =>
      b.ores
        .filter((o) => `${o.kind}-ore` === ore && o.share >= 0.05)
        .map((o) => o.fromFloor ?? b.floors[0]),
    ),
    lastBand?.floors[1] ?? 1,
  );

const floorWords = (n: number): string =>
  n <= 1 ? "from the first floor down" : `from floor ${n} down`;

function barText(b: BarDef): string {
  const ore = ORES.find((o) => o.id === b.ore);
  const n = coalFor(b);
  return `Smelt ${orePerBatch(b)} ${goodWord(b.ore)} with ${n} ${COAL} in a furnace. The ore lies in the mines ${floorWords(floorsOf(b.ore))}${ore ? `, and Korvi's forge on the mountain sells it for ${ore.buyPrice}g` : ""}.`;
}

function dishText(d: Dish): string {
  const parts = d.ingredients.map((i) => numbered(i.item, i.count));
  const know = d.sources.some((s) => s.kind === "start")
    ? "You know this dish already"
    : `You learn the dish ${learned(d.sources)}`;
  return `Cook it on your own stove from ${listWords(parts)}. ${know}, and the stove comes with the first bigger house.`;
}

function treeText(t: FruitTreeDef): string {
  return `Plant ${countWord(t.id)} tree. The general store sells the sapling for ${t.saplingPrice}g, it takes ${MATURE_DAYS} days to grow, and it bears in ${SEASON_WORDS[t.season as Season]}.`;
}

/** Goods made in a machine: the machine, what goes in, and the words for it. */
const MADE: Record<string, { machine: string; text: string }> = {
  jam: { machine: "preserves-jar", text: "Put any fruit in a preserves jar." },
  pickles: {
    machine: "preserves-jar",
    text: "Put any vegetable in a preserves jar.",
  },
  honey: {
    machine: "bee-house",
    text: "Stand a bee house outside and take its honey every few days, except in winter.",
  },
  cheese: {
    machine: "cheese-press",
    text: "Put milk or goat milk in a cheese press.",
  },
  cloth: { machine: "loom", text: "Put wool in a loom." },
  oil: { machine: "oil-maker", text: "Put corn in an oil maker." },
  dye: {
    machine: "dye-vat",
    text: "Put a flower, a berry or another colorful good in a dye vat.",
  },
  tea: { machine: "keg", text: "Put a leaf of your own tea bush in a keg." },
};

const machineRecipe = (id: string): Recipe | undefined => recipeById(id);

function madeText(m: { machine: string; text: string }): string {
  const r = machineRecipe(m.machine);
  return `${m.text}${r ? ` You learn to build one ${learned(r.sources)}.` : ""}`;
}

/** The few goods whose source is in no data file, or needs saying another way. */
const BY_HAND: Record<string, string> = {
  wood: "Chop down trees with the axe, on your farm or in the Forest. Branches on the ground give some too.",
  stone:
    "Break rocks with the pickaxe, on your farm, on the mountain or in the mines.",
  fiber:
    "Cut the weeds on your farm with the scythe. About half of them give some.",
  hay: `Dilly at the Forest farmstead sells it for ${HAY_PRICE}g a bale, once you have a coop or a barn.`,
  "frost-root": "Turn over the soil with your hoe in winter.",
  "cave-mushroom":
    "The road trader at the Outpost has one now and then, on Wednesdays and Saturdays. Later on, mushroom boxes in your farm cave can grow it.",
  "carved-bead":
    "An old thing, and seldom found. The dirt floors of the upper mines hide a few, and so does soft ground far off the road. Dig with your hoe.",
  candle: `Make it from 1 wax and 1 fiber. A bee house gives wax with about every second batch of honey, so three or four of them bring it much sooner. You learn to make candles at farming level 3.`,
};

function artifactText(id: string): string | undefined {
  const a = ARTIFACTS.find((x) => x.id === id);
  if (!a?.areas) return undefined;
  const at = Object.keys(a.areas).flatMap((m) => AREA_WORDS[m] ?? []);
  if (at.length === 0) return undefined;
  return `Dig with your hoe where the ground is marked ${listWords(at, "or")}. A few new marks appear most mornings.`;
}

/** The slot of a bundle that takes any of several goods, by its key. */
const anyOfSlot = (id: string): BundleItem | undefined =>
  BUNDLES.flatMap((b) => b.items).find((i) => i.id === id && i.anyOf);

/**
 * How to get a good, in one or two plain sentences: for every good, category
 * ("jam") and mixed slot ("any-tea") a bundle can ask for. Falls back to an honest
 * line for a good no bundle wants.
 */
export function whereFrom(itemId: string): string {
  const hand = BY_HAND[itemId];
  if (hand) return hand;
  const crop = cropById(itemId);
  if (crop) return cropText(crop);
  const forage = forageById(itemId);
  if (forage && forage.seasons.length) return forageText(forage);
  const fish = fishById(itemId);
  if (fish) return fishText(fish);
  const shell = shellfishById(itemId);
  if (shell) return shellText(shell);
  if (animalsOf(itemId).length) return animalText(itemId);
  const bar = BARS.find((b) => b.id === itemId);
  if (bar) return barText(bar);
  const dish = dishById(itemId);
  if (dish) return dishText(dish);
  const tree = fruitTreeById(itemId);
  if (tree) return treeText(tree);
  const made = MADE[itemId] ?? MADE[categoryOf(itemId) ?? ""];
  if (made) return madeText(made);
  const lamp = furnitureById(itemId);
  if (lamp)
    return `The furniture corner of the general store in Hearthwell sells it for ${lamp.price}g.`;
  const old = artifactText(itemId);
  if (old) return old;
  const slot = anyOfSlot(itemId);
  if (slot) return slotText(slot);
  return "It turns up in the valley sooner or later.";
}

/** A mixed slot: what counts, then where the first of them comes from. */
function slotText(slot: BundleItem): string {
  const ids = slot.anyOf!;
  const names = ids.map((id) => goodWord(id));
  const shown =
    names.length > 6 ? [...names.slice(0, 5), "others like them"] : names;
  const first = ids[0]!;
  return `${listWords(shown, "or").replace(/^./, (c) => c.toUpperCase())} will do. For ${goodWord(first)}: ${lowerFirst(whereFrom(first))}`;
}

/** A sentence set after a colon: a small first letter, but not for a name. */
const lowerFirst = (s: string): string =>
  s.replace(/^(?!Dilly|Rushie|Tilda|Korvi)./, (c) => c.toLowerCase());

/** A bundle's slot in words: `whereFrom`, and what the quality asks. */
export function whereFromSlot(slot: BundleItem): string {
  // "Oil or honey": the slot carries the id of its first good, and either of the two is told.
  const either = slot.anyOf?.length === 2 && slot.anyOf.includes(slot.id);
  const text = either
    ? slot
        .anyOf!.map((id) => `For ${goodWord(id)}: ${lowerFirst(whereFrom(id))}`)
        .join(" ")
    : whereFrom(slot.id);
  if (slot.minQuality === "normal") return text;
  const fish = (slot.anyOf ?? [slot.id]).some((id) => fishById(id));
  return `${text} It must be ${slot.minQuality} quality or better: ${
    fish
      ? "a long cast and a higher fishing level help"
      : "fertilizer and a higher farming level help"
  }.`;
}

/**
 * The same for this player: a made good whose machine stands on the farm, or can be built, says so. "You learn to
 * build one at farming level 4" to somebody who has one read as if it was still out of reach (note 148, player m5).
 */
export function howFromSlot(g: GameState, slot: BundleItem): string {
  const kind = MADE[slot.id] ? slot.id : categoryOf(slot.id);
  const m = slot.anyOf || !kind ? undefined : MADE[kind];
  if (!m) return whereFromSlot(slot);
  const word = goodWord(m.machine);
  if (machineStands(g, m.machine))
    return `${m.text} You have ${countWord(m.machine)}.`;
  const r = machineRecipe(m.machine);
  return r && known(g, r)
    ? `${m.text} You know how to build the ${word}: look under Craft.`
    : whereFromSlot(slot);
}

// ---- what can be done about it today ----------------------------------------

/** `now`: go and get it. `growing`: it stands in the soil. `work`: something else comes first. `wait`: not in season. */
export type ProspectState = "now" | "growing" | "work" | "wait";

export interface Prospect {
  state: ProspectState;
  /** What to do, as an instruction in lower case: "plant a cauliflower". */
  todo: string;
  /** The place on the Map (`valley-areas.json`). */
  place: string;
  /** The last day this can be started before the season ends the chance (a day number). */
  until?: number;
  /** For `wait`: the first day of the season it comes in. */
  from?: number;
  /** A wild good that lies out today, at `place`. */
  outToday?: true;
  /** A crop to put in the ground, so `until` is its last day for that. */
  sow?: true;
  /** The shop to go to for it first. */
  shop?: string;
  /** A wild good that lies nowhere in the valley today, or a rare one: luck, not a plan for the day. */
  luck?: true;
}

const seasonStart = (day: number): number =>
  day - ((day - 1) % DAYS_PER_SEASON);

/** The last day of the unbroken run of `seasons` that `day` is in. */
function runEnd(day: number, seasons: readonly Season[]): number {
  let end = seasonStart(day) - 1;
  for (let i = 0; i < SEASONS.length; i++) {
    if (!seasons.includes(dateOf(end + 1).season)) break;
    end += DAYS_PER_SEASON;
  }
  return end;
}

/** The first day after `day`'s season of a season in the list. */
function nextStart(day: number, seasons: readonly Season[]): number {
  let at = seasonStart(day);
  do at += DAYS_PER_SEASON;
  while (!seasons.includes(dateOf(at).season));
  return at;
}

/** In season now, with its last day, or waiting for the next one. Undefined `until` for all year. */
function inSeason(
  day: number,
  seasons: readonly Season[],
): { until?: number; from?: number } {
  if (seasons.length >= SEASONS.length) return {};
  return seasons.includes(dateOf(day).season)
    ? { until: runEnd(day, seasons) }
    : { from: nextStart(day, seasons) };
}

function machineStands(g: GameState, id: string): boolean {
  if (g.inventory.count(id) > 0) return true;
  // The farm's own, wherever the player is: an area swaps in empty ones (note 148, player 29).
  for (const m of homeWorld(g).machines.each()) if (m.id === id) return true;
  for (const m of g.indoorMachines.each()) if (m.id === id) return true;
  return false;
}

/** The first and last day a crop's seed can still go in, or whether it grows already. */
function cropProspect(g: GameState, c: CropDef, n: number): Prospect {
  const day = g.day.clock.day;
  const what = countWord(c.id, n);
  let growing = 0;
  let ripe = 0;
  for (const soil of [homeWorld(g).farm, g.greenhouse])
    for (const { x, y, plot } of soil.each())
      if (plot.crop?.id === c.id) {
        growing++;
        if (soil.isRipe(x, y)) ripe++;
      }
  // Ripe ones come first: "keep the parsnips watered" stood over a field ready to pick.
  if (ripe > 0)
    return {
      state: "now",
      todo: `pick the ripe ${goodWord(c.id)}`,
      place: "farm",
    };
  if (growing >= n)
    return {
      state: "growing",
      todo: `keep the ${goodWord(c.id)} watered`,
      place: "farm",
    };
  const open =
    rowOpen(seedId(c.id), day) || g.inventory.count(seedId(c.id)) > 0;
  // No seed yet: the way is to the store. "Plant a cauliflower" led home from its door (note 148, player n7).
  const seed = seedId(c.id);
  const bare = g.inventory.count(seed) + growing < n;
  const todo = bare
    ? `buy ${itemById(seed)!.name.toLowerCase()}`
    : `plant ${what}`;
  const go = {
    todo,
    sow: true as const,
    ...(bare ? { place: "hearthwell", shop: "store" } : { place: "farm" }),
  };
  if (open && greenhouseRepaired(g)) return { state: "now", ...go };
  const { from, until } = inSeason(day, c.seasons);
  if (open && from === undefined) {
    if (until === undefined) return { state: "now", ...go };
    const last = until - c.growDays;
    if (day <= last) return { state: "now", ...go, until: last };
  }
  // Out of time or out of the shop: its next season, and the first one the shop has it in.
  let at = nextStart(day, c.seasons);
  while (!rowOpen(seedId(c.id), at)) at = nextStart(at, c.seasons);
  return { state: "wait", todo: `plant ${what}`, place: "farm", from: at };
}

const hasRod = (g: GameState): boolean =>
  RODS.some((r) => g.inventory.count(r.id) > 0 || g.guide.has(r.id));

function made(g: GameState, id: string, what: string): Prospect {
  const m = MADE[id]!;
  if (machineStands(g, m.machine)) {
    if (
      m.machine === "bee-house" &&
      dateOf(g.day.clock.day).season === "winter"
    )
      return {
        state: "wait",
        todo: `make ${what}`,
        place: "farm",
        from: nextStart(g.day.clock.day, ["spring"]),
      };
    return { state: "now", todo: `make ${what}`, place: "farm" };
  }
  const r = machineRecipe(m.machine);
  return r && known(g, r)
    ? { state: "now", todo: `build ${countWord(m.machine)}`, place: "farm" }
    : {
        state: "work",
        todo: `get ${countWord(m.machine)}`,
        place: "farm",
      };
}

/** What a player can do today about one good. `n` is how many are still wanted. */
export function prospect(g: GameState, id: string, n = 1): Prospect {
  const day = g.day.clock.day;
  const what = countWord(id, n);
  const crop = cropById(id);
  if (crop) return cropProspect(g, crop, n);
  if (id === "frost-root") {
    const when = inSeason(day, ["winter"]);
    return {
      state: when.from === undefined ? "now" : "wait",
      todo: `dig up ${what}`,
      place: "farm",
      ...when,
    };
  }
  if (id === "cave-mushroom")
    return { state: "work", todo: `find ${what}`, place: "hearthwell" };
  const forage = forageById(id);
  if (forage) {
    const when = inSeason(day, forage.seasons);
    const lies = lyingOut(g, id);
    return {
      state: when.from === undefined ? "now" : "wait",
      todo: `${forage.rare ? "look out for" : "find"} ${what}`,
      place: foragePlaces(forage).area,
      ...when,
      ...(forage.rare || !lies ? { luck: true as const } : {}),
      ...lies,
    };
  }
  const fish = fishById(id);
  if (fish) {
    const when = inSeason(day, fish.seasons);
    const state = when.from !== undefined ? "wait" : "now";
    return {
      state: state === "now" && !hasRod(g) ? "work" : state,
      todo: `catch ${what}${TIME_SHORT[fish.time]}`,
      place: WATER_AREAS[fish.water] ?? "farm",
      ...when,
    };
  }
  const shell = shellfishById(id);
  if (shell)
    return {
      state:
        g.inventory.count(POT_ITEM) > 0 || g.guide.has(POT_ITEM)
          ? "now"
          : "work",
      todo: `trap ${what} in a pot`,
      place: shell.water === "fresh" ? "delta" : "beach",
    };
  const animals = animalsOf(id);
  if (animals.length) {
    if (
      g.animals.animals.some(
        (a) => animals.some((s) => s.id === a.species) && isAdult(a),
      )
    )
      return { state: "now", todo: `gather ${what}`, place: "farm" };
    const s = animals[animals.length - 1]!;
    return {
      state: "work",
      todo: `get ${withArticle(s.name.toLowerCase())}`,
      place: "forest",
    };
  }
  if (BARS.some((b) => b.id === id))
    return {
      state: g.furnace.gifted ? "now" : "work",
      todo: `smelt ${what}`,
      place: "farm",
    };
  const dish = dishById(id);
  if (dish)
    return {
      state: kitchenOpen(g) && dishKnown(g, dish) ? "now" : "work",
      todo: `cook ${what}`,
      place: "farm",
    };
  const tree = fruitTreeById(id);
  if (tree) {
    for (const trees of [homeWorld(g).fruitTrees, g.greenhouseFruitTrees])
      for (const t of trees.each())
        if (t.id === id) {
          const when = inSeason(day, [tree.season as Season]);
          return {
            state: when.from === undefined ? "now" : "wait",
            todo: `pick ${what}`,
            place: "farm",
            ...when,
          };
        }
    return {
      state: "work",
      todo: `plant ${countWord(id)} tree`,
      place: "farm",
    };
  }
  const kind = MADE[id] ? id : categoryOf(id);
  if (kind && MADE[kind]) return made(g, kind, madeWord(kind, n));
  if (id === "hay")
    return {
      state: g.animals.coopBuilt || g.animals.barnBuilt ? "now" : "work",
      todo: `buy ${what}`,
      place: "forest",
    };
  if (id === "candle") {
    const r = recipeById(id);
    return {
      state: r && known(g, r) ? "now" : "work",
      todo: `make ${what}`,
      place: "farm",
    };
  }
  if (furnitureById(id))
    return { state: "now", todo: `buy ${what}`, place: "hearthwell" };
  if (id === "carved-bead")
    return { state: "work", todo: `dig up ${what}`, place: "mines" };
  if (ARTIFACTS.some((a) => a.id === id))
    return { state: "now", todo: `dig up ${what}`, place: "forest" };
  return { state: "now", todo: `gather ${what}`, place: "farm" };
}

const madeWord = (kind: string, n: number): string => {
  const word =
    kind === "dye" ? "dye" : kind === "tea" ? "green tea" : goodWord(kind);
  return n > 1 ? `${n} ${word}` : word;
};
