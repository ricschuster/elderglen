import { CROPS } from "./crops";
import { dateOf, DAYS_PER_SEASON } from "./calendar";
import { festivalToday } from "./festivals";
import { isFarmMap } from "./farmtypes";
import { RODS } from "./fishing";
import { itemById, seedId } from "./items";
import type { LetterDef } from "./mail";
import { MINES_OPEN_DAY } from "./mines";
import { petArrivesNow } from "./pet";
import type { GameState } from "./save";
import { dayContext, parseTime, villagerById, whereAt } from "./villagers";
import { isRaining } from "./weather";

/**
 * The guides' visits (`docs/design/148_new_player_experience.md`, Guides): a fitting
 * person shows a new farmer each main system in a short story scene, once. The scenes
 * are data (`content/story-scenes/guides.json`); this says when each one is due and
 * what it brings. Only a farm begun on the new game screen has them (`story.guides`).
 * Nothing is lost by missing one: it waits, and what the player has clearly done
 * already is not explained. Pure rules.
 */
export interface GuidesState {
  /** The day somebody last called on the farm, the pet's arrival counted. */
  farmDay: number;
}

export const newGuides = (): GuidesState => ({ farmDay: 0 });

interface Gift {
  id: string;
  count: number;
}

interface Guide {
  /** Its story scene. */
  id: string;
  who: string;
  /** "farm" is either farm. */
  map: string;
  /** True when it is time for it, on a day that suits. */
  when: (g: GameState) => boolean;
  /** The player has no more need of it. */
  known: (g: GameState) => boolean;
  gift?: (g: GameState) => Gift;
}

export const GUIDE_ALDER = "guide-alder";
export const GUIDE_RUSHIE = "guide-rushie";
export const GUIDE_TILDA = "guide-tilda";
export const GUIDE_MAREN = "guide-maren";
export const GUIDE_CUTHBERT = "guide-cuthbert";

/** Farm visits end by late morning, when the player is off about the day. */
export const VISIT_UNTIL = parseTime("11:00");
/** Three or four felled trees: a first week's clearing reaches it. */
export const TILDA_WOOD = 30;
/** Tilda comes from here on, wood or none. */
export const TILDA_LATEST = 12;
/** The seed Alder brings: The Larder's Spring Crops wants it, and it ripens in six days. */
const ALDER_CROP = "potato";

const wood = (g: GameState): number =>
  [...g.chests.all()].reduce(
    (n, c) => n + c.items.count("wood"),
    g.inventory.count("wood"),
  );
const ownsRod = (g: GameState): boolean =>
  RODS.some((r) => g.inventory.count(r.id) > 0 || g.guide.has(r.id));
const hasChest = (g: GameState): boolean =>
  !g.chests.all().next().done || g.achievements.hasCrafted("chest");
const builtWithTilda = (g: GameState): boolean =>
  g.animals.build !== undefined ||
  g.animals.coopBuilt ||
  g.animals.barnBuilt ||
  g.houseBuild !== undefined ||
  g.houseTier > 0;
/** Awake, and in her rooms at the mine: not on a Friday, when she goes down to the village. */
const marenIn = (g: GameState): boolean => {
  const { day, minutes } = g.day.clock;
  const at = whereAt(
    villagerById("maren")!,
    dayContext(day, g.weather),
    minutes,
  );
  return !at.asleep && at.place.startsWith("mines:");
};
/** The potatoes still have time to ripen, with a day or two in hand. */
const timeToGrow = (g: GameState): boolean => {
  const { season, dayOfSeason } = dateOf(g.day.clock.day);
  const { growDays } = CROPS.find((c) => c.id === ALDER_CROP)!;
  return season === "spring" && dayOfSeason + growDays + 2 <= DAYS_PER_SEASON;
};

/** In the order they are offered when two are due. */
export const GUIDES: readonly Guide[] = [
  {
    id: GUIDE_ALDER,
    who: "alder",
    map: "farm",
    when: timeToGrow,
    known: () => false,
    gift: () => ({ id: seedId(ALDER_CROP), count: 4 }),
  },
  {
    id: GUIDE_RUSHIE,
    who: "rushie",
    map: "farm",
    when: (g) => g.day.clock.day >= 4,
    known: (g) => g.fishing.kinds > 0,
    gift: (g) =>
      ownsRod(g) ? { id: "bread", count: 2 } : { id: "reed-pole", count: 1 },
  },
  {
    id: GUIDE_TILDA,
    who: "tilda",
    map: "farm",
    when: (g) =>
      g.day.clock.day >= TILDA_LATEST || wood(g) >= TILDA_WOOD || hasChest(g),
    known: builtWithTilda,
    gift: () => ({ id: "wood", count: 50 }),
  },
  {
    // She hands over the weapon at her counter, as ever (`takeStarter`).
    id: GUIDE_MAREN,
    who: "maren",
    map: "mine",
    when: marenIn,
    known: (g) => g.mines.deepest >= 5,
  },
  {
    id: GUIDE_CUTHBERT,
    who: "cuthbert",
    map: "hall",
    // From when he is up: a keen new player is at the hall well before 9:00 (note 148).
    when: (g) =>
      g.day.clock.minutes >= parseTime("6:30") &&
      g.day.clock.minutes < parseTime("20:00"),
    known: (g) => g.hall.bundles.some((b) => g.hall.complete(b.id)),
  },
];

export const isGuideScene = (id: string): boolean =>
  GUIDES.some((v) => v.id === id);

/** What a guide's scene may ask with `if`. */
export const GUIDE_FLAGS: Record<string, (g: GameState) => boolean> = {
  "guide:rod": ownsRod,
  "guide:chest": hasChest,
  "guide:weapon": (g) => g.combat.trainerMet,
};

const played = (g: GameState, id: string): boolean =>
  g.story.played.includes(id);

/** A morning on which somebody may call: dry, no festival, no pet, and a free day since the last. */
function goodMorning(g: GameState, guides: GuidesState): boolean {
  const { day, minutes } = g.day.clock;
  return (
    day > 1 &&
    minutes < VISIT_UNTIL &&
    day > guides.farmDay + 1 &&
    !isRaining(g.weather) &&
    !festivalToday(day) &&
    // Old Greencoat is at the door with the mine's news.
    day !== MINES_OPEN_DAY &&
    // Nor on a morning somebody asks about the cave, or the Orders Board is shown.
    !g.cave.due(day) &&
    g.cave.shownDay !== day &&
    !g.orders.introDue(day) &&
    !petArrivesNow(g)
  );
}

/**
 * The guide due on this map now. `seen`: the day has had its scene. The caller puts
 * the hall's and the bridge's scenes first.
 */
export function dueGuide(
  g: GameState,
  mapId: string,
  seen: boolean,
): string | undefined {
  const { guides } = g.story;
  // Somebody calling at the farm, the pet's arrival too, is that day's one scene.
  if (!guides || seen || guides.farmDay === g.day.clock.day) return undefined;
  const farm = isFarmMap(mapId);
  if (farm && !goodMorning(g, guides)) return undefined;
  return GUIDES.find(
    (v) =>
      v.map === (farm ? "farm" : mapId) &&
      !played(g, v.id) &&
      !v.known(g) &&
      v.when(g),
  )?.id;
}

/** Somebody has called on the farm today: a guide, or Dilly with the pet. */
export function noteFarmCall(g: GameState): void {
  if (g.story.guides) g.story.guides.farmDay = g.day.clock.day;
}

/**
 * The end of a guide's scene, watched or skipped: the gift goes to the pack, or to the
 * mailbox by the door when the pack is full. Then it returns the words that say so.
 */
export function finishGuide(g: GameState, id: string): string | undefined {
  const v = GUIDES.find((d) => d.id === id);
  if (!v) return undefined;
  if (v.map === "farm") noteFarmCall(g);
  g.friendship.meet(v.who);
  const gift = v.gift?.(g);
  if (!gift) return undefined;
  const { name } = villagerById(v.who)!;
  const words = `${gift.count} x ${itemById(gift.id)!.name}`;
  // The pack says what it was given.
  if (g.inventory.add(gift.id, gift.count)) return undefined;
  const { day } = g.day.clock;
  const letter: LetterDef = {
    id: `${id}-gift`,
    sender: name,
    title: "Left in your mailbox",
    body: "Your pack was full, so I put this in here for you.",
    trigger: { kind: "year", year: 0 },
    attachment: { items: [gift] },
  };
  g.mail.queue(letter.id, day, letter);
  g.mail.deliver(day);
  return `Your pack is full. ${name} left ${words} in your mailbox.`;
}

/** Maren asks a new farmer up by post the day after the mines open, if they have not been. */
export const marenInvites = (g: GameState): boolean =>
  g.story.guides !== undefined &&
  g.day.clock.day > MINES_OPEN_DAY &&
  !g.guide.visited("mine") &&
  !played(g, GUIDE_MAREN);
