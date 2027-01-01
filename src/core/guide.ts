import guideText from "../content/guide-text.json";
import guidePlaces from "../content/guide-places.json";
import guideHowto from "../content/guide-howto.json";
import { SPECIES, type Species } from "./animals";
import {
  defaultBindings,
  keyLabel,
  type Bindings,
  type Profile,
} from "./bindings";
import { DAYS_PER_SEASON, SEASONS } from "./calendar";
import { FESTIVALS } from "./festivals";
import { BUNDLES, HALL_ROOMS, rewardText } from "./bundles";
import {
  dishKnown,
  cookable,
  dishIngredientText,
  dishSourceText,
} from "./cooking";
import { DISHES } from "./dishes";
import {
  RECIPES,
  buildable,
  known as recipeKnown,
  sourceText,
} from "./crafting";
import { ALL_CROPS, type CropDef } from "./crops";
import { FISH, type FishDef } from "./fishing";
import { berryDaysOf } from "./berrybushes";
import { FORAGE } from "./forage";
import { shippedOf } from "./achievements";
import { seedFacts } from "./seedfacts";
import { seedId, itemById, itemLabel } from "./items";
import { splitQuality } from "./quality";
import { clockText } from "./clock";
import {
  shownName,
  SHOPS,
  VILLAGERS,
  type ShopHours,
  type Villager,
} from "./villagers";
import type { Taste } from "./friendship";
import type { GameState } from "./save";

/**
 * The in-game Guide (`docs/design/101_in_game_guide.md`). A reference built
 * from the same data as the wiki, showing only what the player has found. An
 * entry is hidden until seen, and `known` once the player has done the thing.
 * Cards hold no facts of their own: every line is read from the content data.
 * Pure rules, free of Phaser.
 */

/** Items the player has ever held, noted by `sweep`. The one save field the Guide adds. */
export class Guide {
  private held = new Set<string>();
  private places = new Set<string>();
  private shops = new Set<string>();

  /** Note a shop visited during its hours (note 101: hours are learned on the first such visit). */
  visitShop(shopId: string): void {
    this.shops.add(shopId);
  }

  shopSeen(shopId: string): boolean {
    return this.shops.has(shopId);
  }

  /** Note a map the player has stood on. Only places in the Guide's list show. */
  visit(mapId: string): void {
    this.places.add(mapId);
  }

  visited(mapId: string): boolean {
    return this.places.has(mapId);
  }

  has(base: string): boolean {
    return this.held.has(base);
  }

  note(id: string): void {
    this.held.add(splitQuality(id).base);
  }

  /** Note everything in the backpack. Called when the game saves and when the Guide opens. */
  sweep(g: GameState): void {
    for (const s of g.inventory.save()) if (s) this.note(s.id);
  }

  save(): string[] {
    return [...this.held].sort();
  }

  savePlaces(): string[] {
    return [...this.places].sort();
  }

  saveShops(): string[] {
    return [...this.shops].sort();
  }

  load(raw: unknown, places?: unknown, shops?: unknown): void {
    this.held = new Set();
    this.places = new Set();
    this.shops = new Set();
    if (Array.isArray(shops))
      for (const id of shops) if (typeof id === "string") this.shops.add(id);
    if (Array.isArray(raw))
      for (const id of raw) if (typeof id === "string") this.held.add(id);
    if (Array.isArray(places))
      for (const id of places) if (typeof id === "string") this.places.add(id);
  }
}

export type GuideState = "seen" | "known";

export interface GuideEntry {
  id: string;
  name: string;
  state: GuideState;
  /** The cleared one-line blurb, when the wiki text has one that is not a draft. */
  blurb?: string;
  /** The facts the player has earned, one per line. */
  lines: string[];
  /** The same lines, each with the pictures it talks about, where the card has them. */
  steps?: GuideStep[];
  /** The item pictured beside the entry. */
  icon?: string;
  /** The villager pictured beside the entry, in place of an item. */
  portrait?: string;
}

/**
 * One line of a card and its pictures. A picture is an item or tool id, or `mark:` (the marks
 * sheet), `ui:` (a kit picture), `key:` (a key cap), `who:` (a villager) or `building:house-1`.
 */
export interface GuideStep {
  text: string;
  pics: string[];
}

export interface GuideCategory {
  id: string;
  name: string;
  /** The item pictured beside the category. */
  icon: string;
  /** What the category holds, for the panel. */
  about: string;
  entries: GuideEntry[];
}

/** How this device is played, so the how-to lines name the right keys. */
export interface GuideControls {
  profile: Profile;
  bindings: Bindings;
}

type TextBook = Record<string, Record<string, string>>;
const TEXT = guideText as TextBook;
const blurbOf = (cat: string, id: string): string | undefined =>
  TEXT[cat]?.[id];

const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);
const seasons = (s: readonly string[]) =>
  s.length === 4 ? "Every season" : s.map(cap).join(", ");

const WATERS: Record<string, string> = {
  river: "River",
  "forest-lake": "Forest lake",
  "mountain-lake": "Mountain lake",
  "marsh-lake": "Delta marsh lake",
  sea: "Sea",
  "woods-pond": "Secret Woods pond",
  cove: "Lake cove",
};
const TIMES: Record<string, string> = {
  dawn: "Dawn",
  day: "Daytime",
  dusk: "Dusk",
  night: "Night",
  rain: "Rain",
  any: "Any time",
};

function cropEntry(g: GameState, c: CropDef): GuideEntry | undefined {
  const grown = g.guide.has(c.id) || shippedOf(g, c.id) > 0;
  const seed = g.guide.has(seedId(c.id));
  if (!grown && !seed) return undefined;
  const lines = [`Grows in: ${seasons(c.seasons)}`];
  if (!grown) {
    // A seed in hand already says what it will do (note 148).
    lines.push(...seedFacts(c.id, g.day.clock.day)!.lines.slice(1));
  } else {
    lines.push(`Takes ${c.growDays} days to grow`);
    if (c.regrowDays) lines.push(`Gives more every ${c.regrowDays} days`);
    lines.push(`Sells for ${c.sellPrice} g`);
  }
  return {
    id: c.id,
    name: c.name,
    state: grown ? "known" : "seen",
    lines,
    icon: grown ? c.id : seedId(c.id),
  };
}

function fishEntry(g: GameState, f: FishDef): GuideEntry | undefined {
  const rec = g.fishing.record(f.id);
  if (!rec) return undefined;
  const lines = [
    `Found in: ${WATERS[f.water] ?? f.water}`,
    `Season: ${seasons(f.seasons)}`,
    `Time: ${TIMES[f.time] ?? f.time}`,
  ];
  if (f.weather)
    lines.push(`Weather: ${f.weather === "rain" ? "Rain" : "Clear sky"}`);
  lines.push(`Sells for ${f.sellPrice} g`, `Longest caught: ${rec.longest} cm`);
  return {
    id: f.id,
    name: f.name,
    state: "known",
    icon: f.id,
    blurb: blurbOf("fish", f.id),
    lines,
  };
}

function forageEntries(g: GameState): GuideEntry[] {
  const out: GuideEntry[] = [];
  for (const f of FORAGE) {
    if (!g.guide.has(f.id)) continue;
    const berries = berryDaysOf(f.id);
    const lines = [
      ...(f.bush ? [] : [`Found in: ${seasons(f.seasons)}`]),
      ...(berries
        ? [`On bushes: ${berries.season} ${berries.from} to ${berries.to}`]
        : []),
      `Sells for ${f.sellPrice} g`,
    ];
    if (f.energy) lines.push(`Eating it gives ${f.energy} energy`);
    out.push({
      id: f.id,
      name: f.name,
      state: "known",
      icon: f.id,
      blurb: blurbOf("forage", f.id),
      lines,
    });
  }
  return out;
}

const TASTE_WORDS: Record<Taste, string> = {
  love: "Loves",
  like: "Likes",
  neutral: "Neither likes nor dislikes",
  dislike: "Dislikes",
  hate: "Hates",
};
const TASTE_ORDER: Taste[] = ["love", "like", "neutral", "dislike", "hate"];

const WEEKDAYS: Record<string, string> = {
  Mon: "Monday",
  Tue: "Tuesday",
  Wed: "Wednesday",
  Thu: "Thursday",
  Fri: "Friday",
  Sat: "Saturday",
  Sun: "Sunday",
};

/** A shop's hours as card lines, read from the shop data (note 79). Pure. */
export function shopHoursLines(shop: ShopHours): string[] {
  const out = [`Open ${clockText(shop.open)} to ${clockText(shop.close)}`];
  if (shop.doorClose !== null && shop.doorClose > shop.close)
    out.push(`The door stays open until ${clockText(shop.doorClose)}`);
  if (shop.closedDay) {
    const extra = [
      ...(shop.rainOpen ? ["open on rainy days"] : []),
      ...(shop.dailyAfterHall
        ? ["open daily once the hall's last project is done"]
        : []),
    ];
    out.push(
      `Shut on ${WEEKDAYS[shop.closedDay] ?? shop.closedDay}s${extra.length ? ` (${extra.join(", ")})` : ""}`,
    );
  } else out.push("Open every day");
  return out;
}

function personEntry(g: GameState, v: Villager): GuideEntry | undefined {
  if (!g.friendship.met(v.id)) return undefined;
  const lines = [
    `${cap(v.role)}`,
    `Birthday: ${cap(v.birthday.season)} ${v.birthday.day}`,
  ];
  // A gift taste is learned only by giving that item (note 101). The list is never shown whole.
  const log = g.friendship.giftLog(v.id);
  for (const t of TASTE_ORDER) {
    const names = Object.entries(log)
      .filter(([, taste]) => taste === t)
      .map(([item]) => itemById(item)?.name ?? item);
    if (names.length) lines.push(`${TASTE_WORDS[t]}: ${names.join(", ")}`);
  }
  const shop = SHOPS.find((s) => s.id === v.shop);
  if (shop) {
    lines.push(`Shop: ${shop.name}`);
    if (g.guide.shopSeen(shop.id)) lines.push(...shopHoursLines(shop));
  }
  return {
    id: v.id,
    name: shownName(v),
    state: "known",
    portrait: v.id,
    blurb: blurbOf("people", v.id),
    lines,
  };
}

function itemEntries(g: GameState): GuideEntry[] {
  const out: GuideEntry[] = [];
  const crop = new Set(ALL_CROPS.map((c) => c.id));
  const forage = new Set(FORAGE.map((f) => f.id));
  const fish = new Set(FISH.map((f) => f.id));
  for (const id of g.guide.save()) {
    if (crop.has(id) || forage.has(id) || fish.has(id)) continue;
    if (id.endsWith("-seed")) continue;
    const def = itemById(id);
    if (!def) continue;
    const lines = [
      def.keep ? "Cannot be sold" : `Sells for ${def.sellPrice} g`,
    ];
    if (def.energy) lines.push(`Eating it gives ${def.energy} energy`);
    out.push({
      id,
      name: def.name,
      state: "known",
      icon: id,
      blurb: blurbOf("items", id),
      lines,
    });
  }
  return out;
}

/** Recipes: seen once learned, known once made. The how-to-learn text is shown only for what is known. */
function recipeEntries(g: GameState): GuideEntry[] {
  const out: GuideEntry[] = [];
  const add = (
    id: string,
    resultId: string,
    made: boolean,
    ingredients: GuideStep[],
    source: string,
  ) => {
    const name = itemById(resultId)?.name ?? id;
    const lines = [`Needs: ${ingredients.map((i) => i.text).join(", ")}`];
    const steps = [...ingredients];
    if (made) {
      lines.push(source);
      steps.push({ text: source, pics: [] });
    }
    out.push({
      id,
      name,
      state: made ? "known" : "seen",
      lines,
      steps: [{ text: "Needs:", pics: [] }, ...steps],
      icon: resultId,
    });
  };
  for (const r of RECIPES) {
    if (!buildable(r) || !recipeKnown(g, r)) continue;
    const ing = r.ingredients.map((i) => ({
      text: `${i.count} ${itemLabel(i.item)}`,
      pics: itemById(i.item) ? [i.item] : [],
    }));
    add(
      `craft-${r.id}`,
      r.result.item,
      g.achievements.hasCrafted(r.id),
      ing,
      sourceText(r),
    );
  }
  for (const d of DISHES) {
    if (!cookable(d) || !dishKnown(g, d)) continue;
    add(
      `dish-${d.id}`,
      d.id,
      g.achievements.hasCooked(d.id),
      d.ingredients.map((i) => ({
        text: dishIngredientText({ ...d, ingredients: [i] }),
        pics: itemById(i.item) ? [i.item] : [],
      })),
      dishSourceText(d),
    );
  }
  return out;
}

/** Bundles of rooms that have opened. A finished bundle lists what it took and gave. */
function bundleEntries(g: GameState): GuideEntry[] {
  const out: GuideEntry[] = [];
  const hall = g.hall;
  for (const b of BUNDLES) {
    if (!hall.roomOpen(b.room)) continue;
    const room = HALL_ROOMS.find((r) => r.id === b.room);
    const done = hall.complete(b.id);
    const lines = [`Room: ${room?.name ?? b.room}`, b.hint];
    const steps: GuideStep[] = lines.map((text) => ({ text, pics: [] }));
    const say = (text: string) => {
      lines.push(text);
      steps.push({ text, pics: [] });
    };
    for (const it of b.items) {
      const have = hall.have(b.id, it.id);
      const label = it.name ?? itemById(it.id)?.name ?? it.id;
      const words = `${label}${it.count > 1 ? ` x${it.count}` : ""}`;
      const full = have >= it.count;
      lines.push(`${full ? "[x]" : "[ ]"} ${words}`);
      // The tick says what "[x]" did.
      steps.push({
        text: words,
        pics: [
          ...(itemById(it.id) ? [it.id] : []),
          ...(full ? ["mark:tick"] : []),
        ],
      });
    }
    if (b.required < b.items.length)
      say(`Fill ${b.required} of ${b.items.length}.`);
    if (done) say(`Reward: ${rewardText(b)}`);
    out.push({
      id: b.id,
      name: b.name,
      state: done ? "known" : "seen",
      lines,
      steps,
      icon: b.items[0]?.id,
    });
  }
  return out;
}

interface PlaceRow {
  id: string;
  name: string;
  line: string;
  icon: string;
}

/** Shops no villager keeps have no People card, so their hours show here once seen (note 101). */
export function keeperlessShops(g: GameState): ShopHours[] {
  return SHOPS.filter(
    (s) => !VILLAGERS.some((v) => v.shop === s.id) && g.guide.shopSeen(s.id),
  );
}

function placeEntries(g: GameState): GuideEntry[] {
  const shops: GuideEntry[] = keeperlessShops(g).map((s) => ({
    id: `shop-${s.id}`,
    name: s.name,
    state: "known",
    lines: shopHoursLines(s),
    icon: "cloth",
  }));
  return [
    ...(guidePlaces as PlaceRow[])
      .filter((p) => g.guide.visited(p.id))
      .map((p) => ({
        id: p.id,
        name: p.name,
        state: "known" as const,
        lines: [p.line],
        icon: p.icon,
      })),
    ...shops,
  ];
}

interface HowtoLine {
  /** The words for both devices, or one each in `desktop` and `touch`. */
  text?: string;
  desktop?: string;
  touch?: string;
  pics?: string[];
  /** In place of `pics` on a touch screen, which has no keys. */
  touchPics?: string[];
}

interface HowtoRow {
  id: string;
  name: string;
  icon: string;
  lines: (string | HowtoLine)[];
}

/** A line of help in the words of this device: `{use}` and the like become the player's own keys. */
export function deviceWords(
  line: string | HowtoLine,
  c: GuideControls = DEFAULT_CONTROLS,
): string {
  const words =
    typeof line === "string" ? line : (line.text ?? line[c.profile] ?? "");
  return words.replace(/\{(\w+)\}/g, (_, id: string) =>
    keyLabel(c.bindings[id] ?? id),
  );
}

function howtoStep(line: string | HowtoLine, c: GuideControls): GuideStep {
  const l = typeof line === "string" ? { text: line } : line;
  const pics = (c.profile === "touch" && l.touchPics) || l.pics || [];
  return {
    text: deviceWords(line, c),
    pics: pics.map((p) =>
      p.startsWith("key:") ? deviceWords(p, c) : String(p),
    ),
  };
}

/** The how-to pages, worded for this device and its own keys. They are open from the first day. */
function howtoEntries(c: GuideControls): GuideEntry[] {
  return (guideHowto as HowtoRow[]).map((h) => {
    const steps = h.lines.map((l) => howtoStep(l, c));
    return {
      id: h.id,
      name: h.name,
      state: "known",
      icon: h.icon,
      lines: steps.map((s) => s.text),
      steps,
    };
  });
}

/** Festivals of the seasons the player has reached: a season's dates are known as it starts. */
function festivalEntries(g: GameState): GuideEntry[] {
  const day = g.day.clock.day;
  const places = guidePlaces as PlaceRow[];
  return FESTIVALS.filter(
    (f) => SEASONS.indexOf(f.season) * DAYS_PER_SEASON < day,
  ).map((f) => {
    const place = places.find((p) => p.id === f.place?.map);
    const when = f.lastDay ? `${f.day} to ${f.lastDay}` : `${f.day}`;
    return {
      id: f.id,
      name: f.name,
      state: "known",
      icon: place?.icon ?? "tulip",
      blurb: f.blurb,
      lines: [
        `${cap(f.season)} ${when}`,
        `${clockText(f.opens)} to ${clockText(f.closes)}`,
        ...(place ? [`At: ${place.name}`] : []),
      ],
    };
  });
}

/** The kinds of animal the player has kept. */
function animalEntries(g: GameState): GuideEntry[] {
  const kept = new Set<Species>(g.animals.animals.map((a) => a.species));
  return [...kept].map((id) => {
    const s = SPECIES[id];
    const product = itemById(s.item)?.name ?? s.item;
    return {
      id,
      name: s.name,
      state: "known",
      icon: s.item,
      lines: [
        `Lives in the ${s.building}`,
        `Gives: ${product}`,
        s.days === 1 ? "Every day when fed" : `Every ${s.days} fed days`,
        ...(s.outdoors ? ["Only on a day it has been outside"] : []),
      ],
    };
  });
}

const byName = (a: GuideEntry, b: GuideEntry) => a.name.localeCompare(b.name);

const DEFAULT_CONTROLS: GuideControls = {
  profile: "desktop",
  bindings: defaultBindings(),
};

/** Every category with the entries the player has earned. Empty categories are kept so the page shows them. */
export function guideCategories(
  g: GameState,
  controls: GuideControls = DEFAULT_CONTROLS,
): GuideCategory[] {
  g.guide.sweep(g);
  const some = <T>(xs: (T | undefined)[]) => xs.filter((x): x is T => !!x);
  const cat = (
    id: string,
    name: string,
    icon: string,
    about: string,
    entries: GuideEntry[],
  ): GuideCategory => ({ id, name, icon, about, entries });
  return [
    cat(
      "howto",
      "How to",
      "tool:hoe",
      "How things are done in the valley.",
      howtoEntries(controls),
    ),
    cat(
      "crops",
      "Crops",
      "parsnip",
      "Seeds you have held and crops you have grown.",
      some(ALL_CROPS.map((c) => cropEntry(g, c))).sort(byName),
    ),
    cat(
      "fish",
      "Fish",
      "reedling",
      "The fish you have caught.",
      some(FISH.map((f) => fishEntry(g, f))).sort(byName),
    ),
    cat(
      "forage",
      "Forage",
      "field-mushroom",
      "The wild things you have picked.",
      forageEntries(g).sort(byName),
    ),
    cat(
      "animals",
      "Animals",
      "egg",
      "The animals you have kept.",
      animalEntries(g).sort(byName),
    ),
    cat(
      "people",
      "People",
      "tulip",
      "The people you have met.",
      some(VILLAGERS.map((v) => personEntry(g, v))).sort(byName),
    ),
    cat("places", "Places", "stone", "Where you have been.", placeEntries(g)),
    cat(
      "festivals",
      "Festivals",
      "sunflower",
      "The festivals of the seasons you have seen.",
      festivalEntries(g),
    ),
    cat(
      "items",
      "Items",
      "wood",
      "Other things you have held.",
      itemEntries(g).sort(byName),
    ),
    cat(
      "recipes",
      "Recipes",
      "mushroom-stew",
      "What you know how to make and cook.",
      recipeEntries(g).sort(byName),
    ),
    cat(
      "bundles",
      "Bundles",
      "bread",
      "The hall's projects that are open to you.",
      bundleEntries(g),
    ),
  ];
}
