import { layWayside } from "./wayside";
import { noteCarried } from "./wear";
import { DAY_END } from "./clock";
import { litterEdge } from "./litterbunch";
import { dateOf, type Season } from "./calendar";
import { divorceMorning, type DivorceNews } from "./divorce";
import { childAskDue, childMorning, type ChildNews } from "./children";
import { spouseMorning, type SpouseNews } from "./spouse";
import { FARM_STORE } from "./mapstore";
import { growPots, rainOnPots } from "./gardenpot";
import { clearMineLights } from "./lights";
import { festivalDayToday } from "./festivals";
import { growthRate } from "./professions";
import { chargeRods } from "./lightning";
import { isRaining, rollWeather, type Weather } from "./weather";
import type { Spot } from "./forage";
import type { GameState } from "./save";
import type { FarmMap } from "./map";
import { stockCellar } from "./cask";
import { advanceBuild } from "./house";
import { giveBedroomBeds } from "./bedroombed";
import { horseEndDay } from "./horse";
import {
  advanceBuilding,
  advanceSilo,
  endDay as animalsEndDay,
  passAnimalTime,
  type AnimalNews,
} from "./animals";
import { endDayPet } from "./pet";
import { advancePonds, pondNews, pondNight } from "./pond";
import { checkAchievements } from "./achievements";
import { SUMMIT_ACHIEVEMENT } from "./summit";
import { ringProgress, valleyPercent } from "./completion";
import { deliverAll } from "./mail";
import { queueFeastLetter } from "./feastexchange";
import { endDayQuests } from "./quests";
import { deliverFurnace } from "./smith";
import { orderReady, type Upgradable } from "./upgrades";
import type { Settlement } from "./shipping";
import { fruitTreeById } from "./fruittrees";
import { CAVE_MAP } from "./cave";
import { returnDebris } from "./debris";
import { farmTypeById } from "./farmtypes";
import { fillBins } from "./machines";
import { endDayOrders, type OrdersNews } from "./orders";
import { ENERGY_FLOOR } from "./energy";
import { loseItems, type Lost } from "./combat";
import { maps } from "../content/maps";
import { leavesWaysOpen, litterKeepsWays } from "./treeways";
import { storeOf } from "./mapstore";
import { areasEndDay, leaveArea } from "./areas";
import { quarryBridgeNews } from "./quarry";
import { fillCan } from "./canwater";
import { ferryNews } from "./cove";
import { cartNews, payGuestsBoard } from "./roomrewards";
import { syncMealHealth } from "./meals";

/**
 * True when something stands in the 3x3 around a tile that stops a young fruit
 * tree growing: a weed, rock, tree, another fruit tree, sprinkler, machine,
 * crop or forage item. Grass and bare or tilled soil do not count, and nor does
 * the tile's own tree (`docs/design/31_farm_growth.md`).
 */
export function blocksGrowth(
  g: GameState,
  x: number,
  y: number,
  /** True for the greenhouse: only its own trees, sprinklers and crops count (`mapstore.ts`). */
  indoors = false,
): boolean {
  if (indoors) return blocksGrowthIndoors(g, x, y);
  for (let dy = -1; dy <= 1; dy++)
    for (let dx = -1; dx <= 1; dx++) {
      const [tx, ty] = [x + dx, y + dy];
      const self = dx === 0 && dy === 0;
      if (
        g.weeds.at(tx, ty) ||
        g.twigs.at(tx, ty) ||
        g.rocks.at(tx, ty) ||
        g.trees.at(tx, ty) ||
        (!self && g.fruitTrees.at(tx, ty)) ||
        g.sprinklers.at(tx, ty) ||
        g.machines.at(tx, ty) ||
        g.placed.covering(FARM_STORE, tx, ty) ||
        g.chests.onFarm(tx, ty) ||
        g.farm.plotAt(tx, ty)?.crop ||
        g.forage.itemAt(tx, ty)
      )
        return true;
    }
  return false;
}

function blocksGrowthIndoors(g: GameState, x: number, y: number): boolean {
  const here = storeOf(g, true);
  for (let dy = -1; dy <= 1; dy++)
    for (let dx = -1; dx <= 1; dx++) {
      const [tx, ty] = [x + dx, y + dy];
      if (
        (!(dx === 0 && dy === 0) && here.fruitTrees.at(tx, ty)) ||
        here.sprinklers.at(tx, ty) ||
        here.soil.plotAt(tx, ty)?.crop
      )
        return true;
    }
  return false;
}

/** True when a fruit tree stands in the 3x3 around a tile. */
function nearFruitTree(g: GameState, x: number, y: number): boolean {
  for (let dy = -1; dy <= 1; dy++)
    for (let dx = -1; dx <= 1; dx++)
      if (g.fruitTrees.at(x + dx, y + dy)) return true;
  return false;
}

export interface SleepReport {
  passedOut: boolean;
  /** Why the player passed out, if they did. */
  reason?: "energy" | "time";
  moneyLost: number;
  /** Set when the new day starts a different season. */
  newSeason?: Season;
  /** Weather for the new day. */
  weather: Weather;
  /** The new day's season, for the words of a windy day (note 166). */
  season?: Season;
  /** Crops that died overnight because their season ended. */
  withered: number;
  /** True when the carpenter finished the house upgrade this morning. */
  houseFinished: boolean;
  /** The tier that opened, when `houseFinished` is true. */
  houseTier?: number;
  /** True when the carpenter finished the coop this morning. */
  coopFinished: boolean;
  /** True when the carpenter finished the barn this morning. */
  barnFinished: boolean;
  /** True when the carpenter finished the stable this morning. */
  stableFinished: boolean;
  /** True when the horse was left outside and is back at the stable. */
  horseWasOut: boolean;
  /** True when the carpenter finished the silo this morning. */
  siloFinished: boolean;
  /** Fish ponds the carpenter opened this morning (note 93). */
  pondsFinished?: number;
  /** Ponds with something to take, and ponds with a fish asking for an item (note 93). */
  pondNews?: { ready: number; quests: number };
  /** Set when the player was knocked out in a fight: what the defeat took (note 22). */
  defeat?: { lost: Lost[]; posted: boolean };
  /** What the night did to the animals. */
  animals: AnimalNews;
  /** True when the smith left the furnace this morning. */
  furnaceGifted: boolean;
  /** Achievements earned by tonight's check, whose hats are now on sale. */
  achievements: string[];
  /** True when the hall steward has walked over this morning to call the player in (note 39). */
  summitCall: boolean;
  /** The year 3 evaluation scene is owed this morning (note 83). */
  shrineCall: boolean;
  /** The valley completion total after tonight's recheck, in whole percent (note 39). */
  completion: number;
  /** Whole percent the total rose by tonight, zero when it did not. */
  completionGain: number;
  /** Letters that arrived this morning. */
  newMail: number;
  /** The tool the smith has finished, if it is ready to collect this morning. */
  toolReady: Upgradable | undefined;
  /** What the shipping bin paid tonight. */
  shipped: Settlement;
  /** True when tonight's sales passed the earnings mark and the villager will ask about the cave. */
  caveOffer: boolean;
  /** Special Orders filled or run out overnight. */
  orders: OrdersNews;
  /** Board requests that ran out overnight, as report lines. */
  requestsLapsed: string[];
  /** True on the first morning after the Foragers' Shelf is done: the Quarry bridge is mended (note 78). */
  quarryBridge: boolean;
  /** True on the first morning after the Water room is done: the ferry is repaired (note 76). */
  ferryMended: boolean;
  /** True on the first morning after the Hearth room is done: the carts run (note 16). */
  cartsRunning: boolean;
  /** Ids paid the Guests' Board bonus tonight (a catch-up: the hall pays it on hand-in). */
  guestsBonus: string[];
  /** Names of young fruit trees that could not grow, since something stood in their 3x3. */
  stuckTrees: string[];
  /** What the spouse did this morning, from the day after the wedding (note 12). */
  spouse?: SpouseNews;
  /** A filed divorce took effect this morning (note 12, slice 4). */
  divorce?: DivorceNews;
  /** A child arrived in the nursery this morning (note 12, slice 5). */
  child?: ChildNews;
  /** The spouse will ask about a child: the scene puts the yes or not now question (note 12, slice 5). */
  childAsk?: boolean;
  /** What the spouse said to the answer. Set by the ask scene, for the report that follows it. */
  childReply?: string;
}

/**
 * End the day and start the next: pass-out cost, crop growth, season change,
 * tree growth and spread on `map` (none spread without it), and fresh forage
 * on `spots`. Call it from the sleep action or when the day
 * is over. Saving is the caller's job, after this returns.
 */
export function sleep(
  g: GameState,
  spots: Spot[],
  random: () => number,
  map?: FarmMap,
  /** True when the player falls asleep inside the farmhouse: a pass-out costs no money (note 07). */
  safe = false,
): SleepReport {
  // Passing out away from the farm: the night works on the farm's world first.
  leaveArea(g);
  // The animals walk home for the night first, while the clock and the weather are still today's (note 140).
  passAnimalTime(g, g.day.clock.minutes, DAY_END);
  const before = dateOf(g.day.clock.day).season;
  const cropsBefore = g.farm.cropCount;
  const completionBefore = valleyPercent(ringProgress(g));
  // A defeat is the pass-out rule with the item loss on top (note 22): money
  // goes by the same code, and the player wakes with the pass-out energy.
  const defeated = g.combat.defeatPending;
  if (defeated) g.day.energy.spend(g.day.energy.current - ENERGY_FLOOR);
  const end = g.day.end(g.money, safe && !defeated, g.skills.levelledToday);
  g.skills.levelledToday = false;
  const moneyLost = end.passedOut ? end.moneyLost : 0;
  g.money -= moneyLost;
  const lost = defeated ? loseItems(g, random, g.combat.assist) : [];
  g.combat.defeatPending = false;
  // Any night's sleep restores health.
  // Food and drink effects end with the day they began, and the health they added goes too.
  for (const p of g.players.each()) syncMealHealth(p, g.day.clock);
  g.combat.health.fill();
  g.combat.effects.clear();
  fillCan(g);
  // The bin pays after the pass-out cost, which takes cash carried only.
  const shipped = g.bin.settle(g.players);
  const orders = endDayOrders(g, shipped.lines, g.day.clock.day);
  const requestsLapsed = endDayQuests(g, g.day.clock.day);
  const caveOffer = g.cave.addEarnings(shipped.total, g.day.clock.day);

  const { season } = dateOf(g.day.clock.day);
  g.farm.endDay(season, growthRate(g.skills), random, season !== before);
  // The greenhouse grows in every season and rain does not reach it.
  g.greenhouse.endDay(season, growthRate(g.skills), random, season !== before);
  growPots(
    g,
    growthRate(g.skills),
    season,
    dateOf(g.day.clock.day).dayOfSeason,
    random,
    season !== before,
  );
  g.weather = g.tomorrow;
  const next = dateOf(g.day.clock.day + 1);
  g.tomorrow = rollWeather(next.season, next.dayOfSeason, random);
  // The pet: bowl points for a dry morning, the bowl empties or rain fills it (note 122).
  endDayPet(g);
  if (isRaining(g.weather)) {
    g.farm.waterAll();
    rainOnPots(g);
  }
  // The new day: last week's gifts pay the weekly friendship bonus (note 61).
  for (const p of g.players.each()) {
    p.friendship.startDay(g.day.clock.day);
    p.heartEvents.startDay(g.day.clock.day, (v) => p.friendship.hearts(v));
  }
  clearMineLights(g);
  g.sprinklers.water(g.farm);
  chargeRods(g);
  g.greenhouseSprinklers.water(g.greenhouse);
  fillBins(g, random);
  g.trees.endDay(
    season,
    random,
    (x, y) =>
      !!map &&
      map.canPlantTree(x, y) &&
      !g.farm.plotAt(x, y) &&
      !g.forage.itemAt(x, y) &&
      !g.weeds.at(x, y) &&
      !g.twigs.at(x, y) &&
      !g.rocks.at(x, y) &&
      !g.sprinklers.at(x, y) &&
      !g.machines.at(x, y) &&
      !g.placed.covering(FARM_STORE, x, y) &&
      !g.chests.onFarm(x, y) &&
      !g.fruitTrees.at(x, y) &&
      g.ground.at(x, y).length === 0 &&
      leavesWaysOpen(g, map, x, y),
  );
  if (map?.hasSoil) {
    const today = dateOf(g.day.clock.day);
    g.weeds.endDay(
      season,
      today.dayOfSeason,
      g.weather,
      random,
      (x, y) =>
        map.isTillable(x, y) &&
        !map.isBlocked(x, y) &&
        !g.grass.at(x, y) &&
        !g.trees.at(x, y) &&
        !g.fruitTrees.at(x, y) &&
        !g.rocks.at(x, y) &&
        !g.twigs.at(x, y) &&
        !g.sprinklers.at(x, y) &&
        !g.machines.at(x, y) &&
        !g.placed.covering(FARM_STORE, x, y) &&
        !g.farm.plotAt(x, y)?.crop &&
        !g.forage.itemAt(x, y) &&
        g.ground.at(x, y).length === 0,
      () => map.tillableTiles(),
    );
    g.grass.endDay(
      season,
      today.dayOfSeason,
      random,
      (x, y) => grassFree(g, map, x, y),
      () => map.tillableTiles(),
    );
    // Rocks, twigs and the odd stump return, a few at a time (note 65).
    returnDebris(
      season,
      today.dayOfSeason,
      g.rocks,
      g.twigs,
      g.trees,
      random,
      (x, y) =>
        map.isTillable(x, y) &&
        !map.isBlocked(x, y) &&
        !map.serviceAt(x, y) &&
        !g.weeds.at(x, y) &&
        !g.twigs.at(x, y) &&
        !g.rocks.at(x, y) &&
        !g.trees.at(x, y) &&
        !g.sprinklers.at(x, y) &&
        !g.machines.at(x, y) &&
        !g.placed.covering(FARM_STORE, x, y) &&
        !g.chests.onFarm(x, y) &&
        !g.farm.plotAt(x, y) &&
        !g.forage.itemAt(x, y) &&
        g.ground.at(x, y).length === 0 &&
        !nearFruitTree(g, x, y),
      () => map.tillableTiles(),
      litterEdge(map),
      (x, y) => litterKeepsWays(g, g, map, farmTypeById(g.farmType).map, x, y),
    );
  }
  const stuck = g.fruitTrees.endDay(season, (x, y) => !blocksGrowth(g, x, y));
  // Greenhouse trees grow and bear in any season.
  stuck.push(
    ...g.greenhouseFruitTrees.endDay(
      season,
      (x, y) => !blocksGrowth(g, x, y, true),
      true,
    ),
  );
  const dayOfSeason = dateOf(g.day.clock.day).dayOfSeason;
  g.teaBushes.endDay(season, dayOfSeason);
  g.greenhouseTeaBushes.endDay(season, dayOfSeason, true);
  g.forage.respawn(
    season,
    spots.filter(
      (s) =>
        !g.trees.at(s.x, s.y) &&
        !g.fruitTrees.at(s.x, s.y) &&
        !g.weeds.at(s.x, s.y) &&
        !g.sprinklers.at(s.x, s.y) &&
        !g.machines.at(s.x, s.y) &&
        !g.placed.covering(FARM_STORE, s.x, s.y) &&
        !g.chests.onFarm(s.x, s.y),
    ),
    random,
  );
  if (map) layWayside(g, map);
  // The Forest and the other area maps have their own night.
  areasEndDay(g, random);
  g.berries.endDay(g.day.clock.day, random);
  g.cave.endDay(maps.get(CAVE_MAP).forageSpots, random);
  // Baited pots hold a catch by morning.
  g.pots.endDay(random, {
    noBait: g.skills.has("luremaster"),
    noJunk: g.skills.has("mariner"),
  });
  const houseFinished = advanceBuild(g);
  if (houseFinished) stockCellar(g);
  // The first upgrade brings the bedroom its bed (note 134).
  giveBedroomBeds(g);
  const animalJob = advanceBuilding(g);
  const siloFinished = advanceSilo(g);
  const pondsFinished = advancePonds(g);
  // The lever's flip takes effect with the new day (note 109, rule 9).
  g.mines.endDay();
  // Built ponds breed, make roe and tick their quests (note 93).
  pondNight(g, random);
  const pondReport = pondNews(g);
  const animals = animalsEndDay(g, random);
  const horseWasOut = horseEndDay(g);
  const furnaceGifted = deliverFurnace(g);
  // A filed divorce takes effect first, so the ex-spouse does no chores today (note 12).
  const divorce = divorceMorning(g);
  // The spouse feeds the animals and waters a few crops, after the night's own work (note 12).
  const spouse = spouseMorning(g, random);
  // A child that was said yes to arrives, and the ask is put again once it is due (never pressed).
  const child = childMorning(g);
  const childAsk = childAskDue(g);

  noteCarried(g);
  const achievements = checkAchievements(g).map((a) => a.name);
  // The summit: tonight's check arms the call; the steward comes this morning
  // unless it is a festival day (note 39, "Summit build decisions").
  if (g.achievements.has(SUMMIT_ACHIEVEMENT)) g.summit.arm();
  const summitCall = g.summit.callToday(
    festivalDayToday(g.day.clock.day) !== undefined,
  );
  // The ancestors' evaluation is owed from the start of year 3 (note 83).
  const shrineCall = g.shrine.callToday(g);
  // The completion total is rechecked with the achievements (note 39).
  const completion = valleyPercent(ringProgress(g));
  // Tonight's triggers arrive on the morning of the next day, which has begun.
  queueFeastLetter(g, g.day.clock.day);
  const newMail = deliverAll(g, g.day.clock.day);

  return {
    passedOut: end.passedOut,
    reason: end.passedOut ? end.reason : undefined,
    moneyLost,
    ...(defeated ? { defeat: { lost, posted: lost.length > 0 } } : {}),
    weather: g.weather,
    season,
    newSeason: season !== before ? season : undefined,
    withered: cropsBefore - g.farm.cropCount,
    houseFinished,
    houseTier: houseFinished ? g.houseTier : undefined,
    coopFinished: animalJob === "coop",
    barnFinished: animalJob === "barn",
    stableFinished: animalJob === "stable",
    horseWasOut,
    siloFinished,
    pondsFinished,
    ...(pondReport.ready + pondReport.quests > 0
      ? { pondNews: pondReport }
      : {}),
    animals,
    furnaceGifted,
    achievements,
    summitCall,
    shrineCall,
    completion,
    completionGain: Math.max(0, completion - completionBefore),
    newMail,
    toolReady: g.toolOrder && orderReady(g) ? g.toolOrder.tool : undefined,
    shipped,
    caveOffer,
    orders,
    requestsLapsed,
    stuckTrees: stuck.map((t) => fruitTreeById(t.id)?.name ?? t.id),
    quarryBridge: quarryBridgeNews(g),
    ferryMended: ferryNews(g),
    cartsRunning: cartNews(g),
    guestsBonus: payGuestsBoard(g),
    ...(spouse ? { spouse } : {}),
    ...(divorce ? { divorce } : {}),
    ...(child ? { child } : {}),
    ...(childAsk ? { childAsk } : {}),
  };
}

/** True once all bundles are done: show the end screen. */
export function finished(g: GameState): boolean {
  return g.hall.allComplete;
}

/** True when the end screen is due: all bundles done and not shown yet. */
export function endDue(g: GameState): boolean {
  return finished(g) && !g.endSeen;
}

/** Whether a farm tile can take grass: free tillable ground, not dug and with nothing on it. */
export function grassFree(
  g: GameState,
  map: FarmMap,
  x: number,
  y: number,
): boolean {
  return (
    map.isTillable(x, y) &&
    !map.isBlocked(x, y) &&
    !map.serviceAt(x, y) &&
    !g.weeds.at(x, y) &&
    !g.twigs.at(x, y) &&
    !g.rocks.at(x, y) &&
    !g.trees.at(x, y) &&
    !g.fruitTrees.at(x, y) &&
    !g.teaBushes.at(x, y) &&
    !g.sprinklers.at(x, y) &&
    !g.machines.at(x, y) &&
    !g.placed.covering(FARM_STORE, x, y) &&
    !g.chests.onFarm(x, y) &&
    !g.farm.plotAt(x, y) &&
    !g.forage.itemAt(x, y) &&
    g.ground.at(x, y).length === 0
  );
}
