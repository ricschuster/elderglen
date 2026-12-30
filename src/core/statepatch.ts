import { berryOn } from "./berrybushes";
import { TRAIL_DONE } from "./ending";
import { giveBedroomBeds } from "./bedroombed";
import { DAYS_PER_SEASON, SEASONS, type Season } from "./calendar";
import { DAY_START } from "./clock";
import { plantTeaBush } from "./actions";
import { stockCellar } from "./cask";
import { giveItem } from "./debug";
import { allItems, itemById } from "./items";
import { BUILT_FLOORS, minesOpen } from "./mines";
import { NURSERY_TIER } from "./children";
import { MAX_HOUSE_TIER } from "./house";
import {
  COURT_HEARTS,
  MARRIAGE_HOUSE_TIER,
  MAX_CHILDREN,
  PROPOSE_HEARTS,
  WEDDING_DELAY_DAYS,
} from "./marriage";
import { eventById } from "./heartevents";
import { HEART, heartCap, isCandidate } from "./friendship";
import { farmMapOf } from "./farmtypes";
import { Inventory } from "./inventory";
import { placeLight, setFire } from "./lights";
import { FARM_STORE } from "./mapstore";
import { pondAt, pondable, putFish } from "./pond";
import { FISH_POND } from "./pondsite";
import { PAGE_TOTAL } from "./lore";
import {
  BRIDGE_SCENE,
  finishStory,
  LAST_SEAT_SCENE,
  markFinishedPlayed,
  noteRooms,
  storySceneById,
} from "./storyscenes";
import { LEVEL_XP, MAX_LEVEL, SKILLS, type Skill } from "./skills";
import type { GameState } from "./save";
import { TEA_SAPLING } from "./teabush";
import { setFlag } from "./worldflags";
import { VILLAGERS, villagerById } from "./villagers";
import { choose, optionsFor, pendingChoice } from "./professions";
import type { Weather } from "./weather";
import { WEATHERS } from "./weather";
import type { Quality } from "./quality";
import { withQuality } from "./quality";

/**
 * A state patch for the dev-only `window.farmState(patch)` hook, so a playtest
 * can jump to "day 40, hall rooms done, 5000g" in one call instead of playing
 * there (`42_debug_menu.md`). Every key is optional. It goes through the
 * game's own rules (the Hall's hand-in, Skills XP, Friendship points) rather
 * than writing fields other code derives. Nothing here is a game feature.
 */
export interface StatePatch {
  /** Jump to this absolute day (1 based), at the morning time, energy full. */
  day?: number;
  /** Jump to the start of a season instead (`dayOfSeason` default 1, `year` default 1). Ignored if `day` is set. */
  season?: Season;
  dayOfSeason?: number;
  year?: number;
  /** Set the clock to this many minutes since midnight, a multiple of 10 (after `day`/`season`, so it wins over the morning time). */
  minutes?: number;
  /** Set today's weather. */
  weather?: Weather;
  /** Mark these heart events as seen (a story that needs an order, `after`). */
  eventsSeen?: string[];
  /** The map to stand on after the jump (read by the `farmState` hook, not here). Default: stay. */
  map?: string;
  /** The entry on that map (read by the hook). Default "door". */
  entry?: string;
  /** Set the money to exactly this. */
  money?: number;
  /** Add items to the backpack: id to count. Stops with a problem when it is full. */
  items?: Record<string, number>;
  /** Raise a skill to at least this level (1 to 10). Never lowers one. */
  skills?: Partial<Record<Skill, number>>;
  /** The hall story scene left to play (note 144); every other finished room's counts as seen. */
  story?: string;
  /** Story scenes already played (note 144), dated yesterday: the Last Seat mends the bridge. */
  storyPlayed?: string[];
  /** Put Aldreth's note trail at this step (0 to 7, `core/ending.ts`), dated yesterday. */
  trail?: number;
  /** Finish every bundle in these hall rooms (rooms they depend on are not filled for you). */
  hallRooms?: string[];
  /** Finish these bundles by id. */
  hallBundles?: string[];
  /** Raise these world flags (`core/worldflags.ts`). */
  flags?: string[];
  /** Set the library pages found (0 to 20, note 144), none of them read. */
  pages?: number;
  /** Raise a villager's friendship to at least this many hearts (capped by their heart limit). */
  hearts?: Record<string, number>;
  /** Raise the house to at least this tier (0 to 3). Never lowers it. */
  houseTier?: number;
  /** Mark this mine floor as reached (it is dug for today), so the lift stops there. Needs the mines open (day 5). */
  minesDeepest?: number;
  /**
   * Take a candidate through the courtship rules to this stage (default "married"), then add
   * `children` (0 to 2, married only; the nursery tier is raised for them). The villager's hearts
   * are raised through Friendship first. Only on a game that is not already courting.
   */
  marriage?: {
    spouse: string;
    stage?: "courting" | "engaged" | "married";
    children?: number;
  };
  /**
   * A finished fish pond with its top left at `x`, `y` (the farm map; the spot must be clear), stocked with
   * `count` of `species` (default none). The fish go in through `putFish`, so the breeding clock and cap
   * are the game's own. Not a carpenter job: the pond stands built. `out` is a product waiting to be taken
   * (item and count) and `quest` an open capacity quest (the item wanted and how many); both need fish in the pond.
   */
  pond?: {
    x: number;
    y: number;
    species?: string;
    count?: number;
    out?: { item: string; count: number };
    quest?: { item: string; need: number };
  };
  /**
   * Lights standing on the farm, placed through `placeLight` (the spot must be clear). `lit` lights a
   * campfire or brazier, which otherwise stands unlit.
   */
  lights?: { id: string; x: number; y: number; lit?: boolean }[];
  /** A tea bush on the farm, planted through the game's own rule (the spot must be clear), `age` days grown. */
  teaBush?: { x: number; y: number; age: number };
  /** Fill every berry bush of the valley (note 152); the day must be one of the berry days. */
  berries?: boolean;
  /** Meet everyone in the roster, so the Social tab shows names instead of "???". */
  meetAll?: boolean;
  /** Take the first option of every pending profession choice, so no prompt queues up on load. */
  autoProfessions?: boolean;
  /** Fill the backpack with one of every item until it is full (after `items`). */
  fillPack?: boolean;
}

export interface PatchResult {
  /** Things that could not be applied (unknown id, full pack). Empty when all went in. */
  problems: string[];
}

const QUALITY_BY_RANK: Quality[] = ["hearthsilver", "gold", "silver", "normal"];

/** Fill a bundle through the hall's own hand-in, with a throwaway pack and wallet (no reward is paid). */
function fillBundle(g: GameState, bundleId: string, problems: string[]): void {
  const def = g.hall.bundles.find((b) => b.id === bundleId);
  if (!def) {
    problems.push(`unknown bundle ${bundleId}`);
    return;
  }
  const wallet = { money: 0 };
  for (const slot of def.items) {
    // The Hall only takes a room's goods once the room is open: that stays a rule.
    const good = slot.anyOf?.[0] ?? slot.id;
    const stack = withQuality(
      good,
      QUALITY_BY_RANK.find((q) => q === slot.minQuality) ?? "normal",
    );
    for (let i = g.hall.have(bundleId, slot.id); i < slot.count; i++) {
      if (g.hall.complete(bundleId)) return;
      // Room for the goods a finished bundle pays, or the last hand-in is refused.
      const inv = new Inventory(3);
      inv.add(stack, 1);
      if (g.hall.handIn(inv, wallet, bundleId, stack) === "rejected") {
        problems.push(
          `bundle ${bundleId}: ${g.hall.problem(inv, bundleId, stack) ?? "rejected"}`,
        );
        return;
      }
    }
  }
}

/** Apply a patch to a game state. Order: day, minutes, weather, seen events, money, skills, hall, flags, hearts, items. */
export function applyStatePatch(g: GameState, p: StatePatch): PatchResult {
  const problems: string[] = [];

  let day = p.day;
  if (day === undefined && p.season) {
    const s = SEASONS.indexOf(p.season);
    const year = p.year ?? 1;
    day =
      (year - 1) * SEASONS.length * DAYS_PER_SEASON +
      s * DAYS_PER_SEASON +
      (p.dayOfSeason ?? 1);
  }
  if (day !== undefined) {
    if (!Number.isInteger(day) || day < 1) problems.push(`bad day ${day}`);
    else g.day.restore(day, g.day.energy.max, DAY_START);
  }

  if (p.minutes !== undefined) {
    // The game clock ticks in 10 minute steps, so only those times are valid.
    if (
      !Number.isInteger(p.minutes) ||
      p.minutes < 0 ||
      p.minutes > 1559 ||
      p.minutes % 10 !== 0
    )
      problems.push(`bad minutes ${p.minutes}`);
    else g.day.restore(g.day.clock.day, g.day.energy.max, p.minutes);
  }

  if (p.weather !== undefined) {
    if (!WEATHERS.includes(p.weather))
      problems.push(`bad weather ${p.weather}`);
    else g.weather = p.weather;
  }

  for (const id of p.eventsSeen ?? []) {
    if (!eventById(id)) problems.push(`unknown event ${id}`);
    else g.heartEvents.mark(id, 0);
  }

  if (p.money !== undefined) g.money = Math.max(0, Math.floor(p.money));

  for (const [skill, level] of Object.entries(p.skills ?? {})) {
    if (!SKILLS.includes(skill as Skill) || !(level >= 1 && level <= MAX_LEVEL))
      problems.push(`bad skill ${skill}=${level}`);
    else {
      const need = LEVEL_XP[level - 1]! - g.skills.xpOf(skill as Skill);
      if (need > 0) g.skills.gain(skill as Skill, need);
    }
  }

  if (p.autoProfessions) {
    for (
      let s = pendingChoice(g.skills);
      s !== undefined;
      s = pendingChoice(g.skills)
    ) {
      const first = optionsFor(s, g.skills)[0];
      if (!first || !choose(g.skills, s, first.id)) break;
    }
  }

  // Raising combat or mining levels (or taking Steady) lifts the health ceiling, and
  // `sync` never heals, so a staged farmer would start part-full. A new game starts
  // full, so top the bar up to the new ceiling.
  if (p.skills || p.autoProfessions) {
    g.combat.sync(g.skills);
    g.combat.health.current = g.combat.health.max;
  }

  // A room only takes hand-ins once it is open, so go round until nothing more fits.
  const rooms = new Set(p.hallRooms ?? []);
  for (const r of rooms)
    if (!g.hall.rooms.some((x) => x.id === r)) {
      problems.push(`unknown room ${r}`);
      rooms.delete(r);
    }
  const ids = [
    ...(p.hallBundles ?? []),
    ...g.hall.bundles.filter((b) => rooms.has(b.room)).map((b) => b.id),
  ];
  let pending = ids.filter((id) => !g.hall.complete(id));
  let guard = pending.length + 1;
  while (pending.length > 0 && guard-- > 0) {
    const before = pending.length;
    const quiet: string[] = [];
    for (const id of pending) fillBundle(g, id, quiet);
    pending = pending.filter((id) => !g.hall.complete(id));
    if (pending.length === before) {
      problems.push(...quiet);
      break;
    }
  }

  // Rooms a patch fills count as finished yesterday with their scenes seen, so a stage does not
  // open one unasked; `story` names the one still owed (note 144).
  if (ids.length > 0 || p.story !== undefined) {
    noteRooms(g, g.day.clock.day - 1);
    if (p.story !== undefined && !storySceneById(p.story))
      problems.push(`unknown story scene ${p.story}`);
    else markFinishedPlayed(g, p.story === undefined ? [] : [p.story]);
  }

  for (const id of p.storyPlayed ?? []) {
    if (!storySceneById(id)) {
      problems.push(`unknown story scene ${id}`);
      continue;
    }
    const today = g.day.clock.day;
    finishStory(g, id);
    g.story.day = today - 1;
    if (id === LAST_SEAT_SCENE) g.story.lastSeatDay = today - 1;
    if (id === BRIDGE_SCENE) g.story.bridgeDay = today - 1;
  }

  if (p.trail !== undefined) {
    if (!Number.isInteger(p.trail) || p.trail < 0 || p.trail > TRAIL_DONE)
      problems.push(`trail: ${p.trail} is not 0 to ${TRAIL_DONE}`);
    else
      g.story.trail[g.players.localId] = {
        step: p.trail,
        day: g.day.clock.day - 1,
      };
  }

  for (const f of p.flags ?? []) setFlag(g, f);
  if (p.pages !== undefined) {
    if (!Number.isInteger(p.pages) || p.pages < 0 || p.pages > PAGE_TOTAL)
      problems.push(`pages: ${p.pages} is not 0 to ${PAGE_TOTAL}`);
    else {
      delete g.loreReadBy;
      // The last find counts as yesterday, so no pity is owed and today is free.
      if (p.pages === 0) delete g.lore;
      else g.lore = { found: p.pages, day: g.day.clock.day - 1 };
    }
  }

  if (p.meetAll) for (const v of VILLAGERS) g.friendship.meet(v.id);

  for (const [id, hearts] of Object.entries(p.hearts ?? {})) {
    if (!villagerById(id)) {
      problems.push(`unknown villager ${id}`);
      continue;
    }
    g.friendship.meet(id);
    const need = hearts * HEART - g.friendship.points(id);
    if (need > 0) g.friendship.award(id, need);
    // A candidate stops at 8 hearts until the bouquet (note 61): give it for the 9th and 10th.
    if (isCandidate(id) && hearts > heartCap(id, false)) {
      g.friendship.giveBouquet(id);
      const more = hearts * HEART - g.friendship.points(id);
      if (more > 0) g.friendship.award(id, more);
    }
  }

  if (p.houseTier !== undefined) {
    if (
      !Number.isInteger(p.houseTier) ||
      p.houseTier < 0 ||
      p.houseTier > MAX_HOUSE_TIER
    )
      problems.push(`bad houseTier ${p.houseTier}`);
    else {
      g.houseTier = Math.max(g.houseTier, p.houseTier);
      stockCellar(g);
    }
  }

  if (p.minesDeepest !== undefined) {
    if (
      !minesOpen(g.day.clock.day) ||
      !Number.isInteger(p.minesDeepest) ||
      p.minesDeepest < 1 ||
      p.minesDeepest > BUILT_FLOORS
    )
      problems.push(`bad minesDeepest ${p.minesDeepest}`);
    else g.mines.visit(p.minesDeepest, g.day.clock.day);
  }

  if (p.marriage) applyMarriage(g, p.marriage, problems);

  if (p.pond) applyPond(g, p.pond, problems);

  for (const l of p.lights ?? []) applyLight(g, l, problems);

  if (p.teaBush) applyTeaBush(g, p.teaBush, problems);

  if (p.berries) {
    if (berryOn(g.day.clock.day)) g.berries.endDay(g.day.clock.day, () => 0);
    else problems.push("berries: not one of the berry days");
  }

  for (const [id, n] of Object.entries(p.items ?? {})) {
    const r = giveItem(g, id, n);
    if (r !== "ok") problems.push(`item ${id}: ${r}`);
  }

  if (p.fillPack)
    for (const item of allItems())
      if (giveItem(g, item.id, 1) === "full") break;

  // A patched house tier brings its bedroom bed, as the carpenter's morning does (note 134).
  giveBedroomBeds(g);
  return { problems };
}

/** One light from the pack onto the farm, then lit if asked. */
function applyLight(
  g: GameState,
  { id, x, y, lit }: NonNullable<StatePatch["lights"]>[number],
  problems: string[],
): void {
  const given = giveItem(g, id, 1);
  if (given !== "ok") {
    problems.push(`light ${id}: ${given}`);
    return;
  }
  const placed = placeLight(g, farmMapOf(g), FARM_STORE, x, y, id);
  if (!placed.ok) {
    g.inventory.remove(id);
    problems.push(`light ${id} at ${x},${y}: ${placed.reason}`);
    return;
  }
  if (lit && !setFire(g, FARM_STORE, x, y, true).ok)
    problems.push(`light ${id} at ${x},${y}: cannot be lit`);
}

function applyTeaBush(
  g: GameState,
  { x, y, age }: NonNullable<StatePatch["teaBush"]>,
  problems: string[],
): void {
  if (!Number.isInteger(age) || age < 0) {
    problems.push(`tea bush: bad age ${age}`);
    return;
  }
  if (giveItem(g, TEA_SAPLING, 1) !== "ok") {
    problems.push("tea bush: no room for the sapling");
    return;
  }
  const planted = plantTeaBush(g, farmMapOf(g), x, y);
  if (!planted.ok) {
    g.inventory.remove(TEA_SAPLING);
    problems.push(`tea bush at ${x},${y}: ${planted.reason}`);
    return;
  }
  g.teaBushes.at(x, y)!.age = age;
}

/** A built pond, then its fish through the pond's own `putFish` (a throwaway fish each, so the pack is untouched). */
function applyPond(
  g: GameState,
  want: NonNullable<StatePatch["pond"]>,
  problems: string[],
): void {
  const { x, y, species, count = 0, out, quest } = want;
  if (!Number.isInteger(x) || !Number.isInteger(y) || x < 0 || y < 0) {
    problems.push(`bad pond spot ${x},${y}`);
    return;
  }
  if (species !== undefined && !pondable(species)) {
    problems.push(`pond: ${species} cannot live in a pond`);
    return;
  }
  if ((out || quest) && (species === undefined || count < 1)) {
    problems.push("pond: a waiting product or a quest needs fish in the pond");
    return;
  }
  if (
    out &&
    (!itemById(out.item) || !Number.isInteger(out.count) || out.count < 1)
  ) {
    problems.push(`pond: bad waiting product ${out.item} x${out.count}`);
    return;
  }
  if (
    quest &&
    (!itemById(quest.item) || !Number.isInteger(quest.need) || quest.need < 1)
  ) {
    problems.push(`pond: bad quest ${quest.item} x${quest.need}`);
    return;
  }
  if (
    !g.placed.add(FARM_STORE, {
      x,
      y,
      id: FISH_POND,
      state: { building: 0, count: 0, capLevel: 0 },
    })
  ) {
    problems.push(`pond: cannot place at ${x},${y}`);
    return;
  }
  if (species === undefined) return;
  for (let i = 0; i < count; i++) {
    const given = giveItem(g, species, 1);
    if (given !== "ok") {
      problems.push(`pond: ${species}: ${given}`);
      return;
    }
    const r = putFish(g, x, y, species);
    if (!r.ok) {
      problems.push(`pond: ${r.reason}`);
      return;
    }
  }
  const placed = pondAt(g, x, y);
  if (!placed) {
    problems.push("pond: lost");
    return;
  }
  // Set straight on the state the pond keeps (`PondState`: `out`, `quest`).
  if (out) placed.state = { ...placed.state, out: { ...out } };
  if (quest)
    placed.state = {
      ...placed.state,
      quest: { item: quest.item, need: quest.need, given: 0 },
    };
}

/** Courtship, engagement and wedding through the game's own rules (`marriage.ts`), then the children. */
function applyMarriage(
  g: GameState,
  want: NonNullable<StatePatch["marriage"]>,
  problems: string[],
): void {
  const { spouse } = want;
  const stage = want.stage ?? "married";
  const kids = want.children ?? 0;
  const m = g.marriage;
  // The token needs the first house upgrade (courtship.ts), so a patched marriage has it too.
  g.houseTier = Math.max(g.houseTier, MARRIAGE_HOUSE_TIER);
  stockCellar(g);
  if (!isCandidate(spouse) || m.stage !== "none") {
    problems.push(`marriage: cannot court ${spouse}`);
    return;
  }
  if (kids < 0 || kids > MAX_CHILDREN || (kids > 0 && stage !== "married")) {
    problems.push(`marriage: bad children ${kids}`);
    return;
  }
  const today = g.day.clock.day;
  const raise = (hearts: number): number => {
    g.friendship.meet(spouse);
    const need = hearts * HEART - g.friendship.points(spouse);
    if (need > 0) g.friendship.award(spouse, need);
    return g.friendship.points(spouse);
  };
  if (
    !m.court(spouse, raise(COURT_HEARTS)) ||
    !g.friendship.giveBouquet(spouse)
  ) {
    problems.push(`marriage: ${spouse} will not be courted`);
    return;
  }
  setFlag(g, `bouquet-${spouse}`);
  if (stage === "courting") return;
  // A married stage is the day after the wedding, so the spouse already keeps their married
  // route (spouse.ts needs day > weddingDay); an engaged one proposed today.
  const proposed = stage === "engaged" ? today : today - WEDDING_DELAY_DAYS - 1;
  if (!m.engage(spouse, raise(PROPOSE_HEARTS), proposed)) {
    problems.push(`marriage: ${spouse} will not be engaged`);
    return;
  }
  if (stage === "engaged") return;
  m.marry(m.weddingDay);
  g.friendship.setSpouse(spouse);
  if (kids > 0) {
    g.houseTier = Math.max(g.houseTier, NURSERY_TIER);
    stockCellar(g);
    for (let i = 0; i < kids; i++) m.addChild(today);
  }
}
