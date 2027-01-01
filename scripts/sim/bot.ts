// A persona playing the core rules for a whole game (note 98). It makes the
// same calls as the scene (actions, shop, hall, bin, sleep), and `Walker`
// charges the game minutes for walking and key presses.
import { maps } from "../../src/content/maps";
import { BRIDGE_MAP } from "../../src/core/bridge";
import {
  dueStoryScene,
  finishStory,
  noteRooms,
  scenePlayed,
  VISIT_SCENE,
} from "../../src/core/storyscenes";
import { dateOf, DAYS_PER_SEASON } from "../../src/core/calendar";
import {
  clearTwig,
  clearWeed,
  harvest,
  isClear,
  pickFruit,
  plant,
  pickUpSprinkler,
  placeSprinkler,
  plantFruitTree,
  till,
  water,
  forage,
} from "../../src/core/actions";
import { sprinklerById } from "../../src/core/sprinklers";
import { categoryOf, produceOf } from "../../src/core/artisan";
import { canCraft, craft, known, recipeById } from "../../src/core/crafting";
import { fillCan } from "../../src/core/canwater";
import { cropById, CROPS } from "../../src/core/crops";
import {
  FRUIT_TREES,
  MATURE_DAYS,
  fruitTreeById,
  saplingId,
} from "../../src/core/fruittrees";
import {
  collectMachine,
  jobDone,
  loadMachine,
  placeMachine,
} from "../../src/core/machines";
import { chop, eat } from "../../src/core/actions";
import {
  siloCapacity,
  siloProblem,
  SILO_COST,
  SILO_SITES,
} from "../../src/core/animals";
import { farmMapOf, farmTypeById } from "../../src/core/farmtypes";
import { orderBuildingAt } from "../../src/core/placement";
import { cutGrass } from "../../src/core/grass";
import { smelt, collect, barsReady } from "../../src/core/furnace";
import { mine } from "../../src/core/mining";
import { minesOpen } from "../../src/core/mines";
import { handOverCopper } from "../../src/core/smith";
import {
  BARS,
  COAL,
  COAL_BUY_PRICE,
  COPPER_ORE,
  ORES,
  ORE_PER_BAR,
  COAL_PER_BAR,
} from "../../src/core/ore";
import { MATURE_STAGE } from "../../src/core/trees";
import { itemById, seedId } from "../../src/core/items";
import { QUALITIES, splitQuality, type Quality } from "../../src/core/quality";
import {
  choose,
  optionsFor,
  pendingChoice,
  sellMultiplier,
} from "../../src/core/professions";
import { buy as shopBuy, seedStock } from "../../src/core/shop";
import { buyPriceOn } from "../../src/core/yeartwo";
import {
  incomeBucket,
  Ledger,
  purchaseSink,
  taskSink,
  type Flows,
} from "./money";
import { nextBackpack, upgradeBackpack } from "../../src/core/upgrades";
import { blocksGrowth, sleep } from "../../src/core/sleep";
import { startGame, TOOLS } from "../../src/core/toolbar";
import type { GameState } from "../../src/core/save";
import { START } from "../../src/core/maps";
import { isRaining } from "../../src/core/weather";
import { TIME, Walker, type Spot } from "./world";
import type { Persona } from "./personas";
import {
  bestCast,
  cashCropFor,
  cropFromList,
  fillsWant,
  nextHerdStep,
  pickiestFirst,
  playFight,
  rabbitTarget,
  WATER_MAPS,
  plannedHerdStep,
  dishEaseOf,
  potSitesFor,
  potsFor,
  type HerdPrices,
  type HerdState,
  type HerdStep,
  type Want,
} from "./plan";
import {
  BARN_UPGRADES,
  BARN_COST,
  COOP_COST,
  COOP_UPGRADES,
  HAY,
  SPECIES,
  animalsIn,
  buyAnimal,
  buyHay,
  capacityOf,
  collect as collectAnimal,
  depositHay,
  feedAll,
  animalProblem,
  buildingProblem,
  isBuilt,
  toggleGate,
  orderBuilding,
  orderBuildingUpgrade,
  pet,
  tierOf,
  upgradeProblem,
  type Species,
} from "../../src/core/animals";
import { cook, dishKnown, canCook, kitchenOpen } from "../../src/core/cooking";
import { dishById } from "../../src/core/dishes";
import {
  CAST_MINUTES,
  DAWN_END,
  FISH,
  barWidth,
  bite,
  castEnergy,
  distanceShare,
  landFish,
  legendGates,
  rodById,
  RODS,
  type FishDef,
  type PotKind,
  type Water,
} from "../../src/core/fishing";
import { ENERGY_FLOOR } from "../../src/core/energy";
import { BAITS, LURES, equipBait } from "../../src/core/tackle";
import {
  baitPot,
  collectPot,
  landLobster,
  landTrash,
  placePot,
  POT_ITEM,
  POT_PRICE,
  SHELLFISH,
} from "../../src/core/pots";
import { landFind } from "../../src/core/waterfinds";
import { ARTIFACTS, digSpot } from "../../src/core/artifacts";
import { FORAGE } from "../../src/core/forage";
import {
  HOUSE_UPGRADES,
  houseOrderProblem,
  houseOrderUpgrade,
} from "../../src/core/house";
import { buyFurniture } from "../../src/core/furniture";
import { openLetter } from "../../src/core/mail";
import { tasteOf } from "../../src/core/friendship";
import { DYE_INPUTS } from "../../src/core/artisan";
import { BUNDLES, LAST_ROOM, type BundleDef } from "../../src/core/bundles";

/** `SIM_ARTISAN`: "off" (default) leaves the bundle out, "parallel" crafts as soon as a recipe is known, "after" waits for Woodland and the Smith's. */
const ARTISAN_MODE =
  (
    globalThis as unknown as {
      process: { env: Record<string, string | undefined> };
    }
  ).process.env.SIM_ARTISAN ?? "parallel";

/** Gold the bot keeps back for seeds before it buys ore. */
const SEED_RESERVE = 1500;

/** Gold the bot must hold before it gathers for a silo, so the bundles and seeds come first (note 103). */
const SILO_MONEY = 8000;

/** The silo is gathered for from this day on: the expert usually finishes the hall by day 100 (note 98). */
const SILO_FROM_DAY = 100;

/** Young trees a day the bot cuts back. */
const TIDY_TREES = 8;
/** Grass tiles the bot scythes a day once it has a silo: free, but each swing costs time (note 103). */
const TIDY_GRASS = 14;

/** `SIM_ORCHARD_RESERVE`: gold kept back after buying an orchard tree (default 300). A high value buys the tree only when flush. */
const ORCHARD_RESERVE = Number(
  (
    globalThis as unknown as {
      process: { env: Record<string, string | undefined> };
    }
  ).process.env.SIM_ORCHARD_RESERVE ?? 300,
);

/** Gold the bot holds before it builds a sprinkler (the bars cost about 400g of ore and coal). */
const SPRINKLER_MONEY = 600;

/** Slots the bot wants free before a fishing trip: each quality of each fish is its own stack. */
const FREE_FOR_FISH = 8;

/** Ore and coal the bot keeps for the furnace; the rest goes in the bin. */
const ORE_KEPT = 200;

/** Sprinklers the bot stops at (about 80 watered tiles and up). */
const SPRINKLER_CAP = 20;

/** Machines the bot sets down on the farm as soon as it has crafted them. */
const MACHINES_TO_RUN = [
  "preserves-jar",
  "bee-house",
  "cheese-press",
  "loom",
  "oil-maker",
  "dye-vat",
];

/** Bee houses the bot sets down while the hall wants candles (note 148). */
const CANDLE_HIVES = 4;

/** Past this time of night a careful player heads for bed (midnight). */
const BED_TIME = 24 * 60;

/**
 * Bundles the bot does not play for: none now. Artisan Goods is played by
 * crafting a preserves jar and a bee house, running them for jam, pickles and
 * honey, and planting a fruit tree a month ahead (`tendArtisan`). Winter Foraging, Fall Crops and Quality Crops
 * are played now that the bot farms through fall and winter (it clears weeds
 * to find soil). Woodland is played by chopping trees, cutting weeds and
 * breaking rocks on the farm and on mine floor 1. The Smith's is played by
 * buying ore and coal from the smith and running the furnace. The sim finishes
 * when every played bundle is done, so `allDay` means "the played bundles",
 * not the whole hall. Real play of the whole hall is covered by
 * `tests/bundles.test.ts`.
 */
export const UNPLAYED_BUNDLES: readonly string[] = [
  ...(ARTISAN_MODE === "off" ? ["artisan-goods"] : []),
];

/** Share of a harvest that is silver or better at a farming level, with plain soil (`cropQuality`). Floored so early planning stays sane. */
const silverShare = (level: number) =>
  Math.max(0.1, 2 * ((0.2 * level) / 10 + 0.01));

/** The ledger of the run in play, and gold its shop purchases took inside the current task. Runs are sequential. */
let ledger: Ledger | undefined;
let boughtInTask = 0;

/** The day of the run in play, for the prices of the day. */
let today = 1;

/** The shop's buy, with the price booked to a sink by item (money bookkeeping only). */
function buy(...args: Parameters<typeof shopBuy>): ReturnType<typeof shopBuy> {
  const wallet = args[1];
  const before = wallet.money;
  const [inv, , id, n] = args;
  // Raw goods cost more from year two (note 112), as at the counter.
  const ok = shopBuy(inv, wallet, id, n, buyPriceOn(id, today));
  const paid = before - wallet.money;
  if (ledger && paid > 0) {
    ledger.pay(purchaseSink(args[2]), paid);
    boughtInTask += paid;
  }
  return ok;
}

export interface RunResult {
  /** Day each bundle was finished, by bundle id. */
  bundleDays: Record<string, number>;
  /** Day the last bundle was finished, if it was. */
  allDay?: number;
  passOuts: number;
  /** Clock minutes when each played day ended, before the bed. */
  dayEnds: number[];
  withered: number;
  /** Money at the end of each season's last day. */
  moneyAtSeasonEnd: number[];
  /** Money at the start of the run. */
  startMoney: number;
  /** Gold in by source, one record per finished season (shipped goods by item category, "other" for the rest). */
  incomeBySeason: Flows[];
  /** Gold out by sink, one record per finished season. */
  spendBySeason: Flows[];
  lastDay: number;
  /** Sprinklers standing on the farm at the end, and the day the first went down (0 for none). */
  sprinklers: number;
  firstSprinklerDay: number;
  /** Game minutes spent on each part of the day over the run. */
  timeBy: Record<string, number>;
  /** Batches started in the furnace, by bar id. */
  smelted: Record<string, number>;
  /** Bites on the line, and fish landed, by fish id. */
  bites: Record<string, number>;
  landedFish: Record<string, number>;
}

export function playGame(
  persona: Persona,
  random: () => number,
  maxDay: number,
  /** Called after each day's play, to watch a run. */
  onDay?: (g: GameState) => void,
): RunResult {
  // Grass is laid with its own stream so it does not shift the bot's dice.
  let seed = 12345;
  const grassRandom = () =>
    (seed = (seed * 1664525 + 1013904223) >>> 0) / 2 ** 32;
  const g = startGame(undefined, grassRandom);
  // Every rule that defaults to the state's RNG draws from the bot's stream (issue 977).
  g.rng = random;
  // The five tools now fill pack slots (note 102): give the bot the room it had.
  g.inventory.grow(g.inventory.size + TOOLS.length);
  g.forage.respawn(dateOf(1).season, maps.get(START.map).forageSpots, random);
  const bot = new Bot(g, persona, random);
  ledger = bot.ledger = new Ledger();
  boughtInTask = 0;
  const result: RunResult = {
    bundleDays: {},
    passOuts: 0,
    dayEnds: [],
    withered: 0,
    moneyAtSeasonEnd: [],
    startMoney: g.money,
    incomeBySeason: [],
    spendBySeason: [],
    lastDay: 1,
    sprinklers: 0,
    firstSprinklerDay: 0,
    timeBy: bot.timeBy,
    smelted: bot.smelted,
    bites: bot.bites,
    landedFish: bot.landedFish,
  };
  // The game goes on past the hall until the story after it has played (note 144).
  while (
    g.day.clock.day <= maxDay &&
    !(playedDone(g) && scenePlayed(g, VISIT_SCENE))
  ) {
    const day = g.day.clock.day;
    bot.playDay();
    onDay?.(g);
    for (const b of g.hall.bundles)
      if (g.hall.complete(b.id) && !(b.id in result.bundleDays))
        result.bundleDays[b.id] = day;
    if (playedDone(g)) result.allDay ??= day;
    result.sprinklers = g.sprinklers.count;
    if (g.sprinklers.count > 0 && result.firstSprinklerDay === 0)
      result.firstSprinklerDay = day;
    result.dayEnds.push(g.day.clock.minutes);
    const report = bot.endDay();
    if (report.passedOut) result.passOuts++;
    result.withered += report.withered;
    if (dateOf(day).dayOfSeason === DAYS_PER_SEASON) {
      result.moneyAtSeasonEnd.push(g.money);
      const flows = bot.ledger.take();
      result.incomeBySeason.push(flows.income);
      result.spendBySeason.push(flows.spend);
    }
    result.lastDay = day;
  }
  ledger = undefined;
  return result;
}

/** True when every bundle the bot plays for is done. */
function playedDone(g: GameState): boolean {
  return g.hall.bundles.every(
    (b) => UNPLAYED_BUNDLES.includes(b.id) || g.hall.complete(b.id),
  );
}

/**
 * A player sees a room's lists only once it opens. `SIM_FOREKNOWN=1` lets the bot
 * know the Last Seat's from the start of fall, as a player on a second game would.
 */
const FOREKNOWN_DAY =
  (
    globalThis as unknown as {
      process: { env: Record<string, string | undefined> };
    }
  ).process.env.SIM_FOREKNOWN === "1"
    ? 57
    : Infinity;

/** Farthest an orchard tree goes from the house door, in tiles, so it stays reachable through the wild growth. */
const ORCHARD_REACH = 30;

/** Gold kept back after buying a bigger backpack. */
const PACK_RESERVE = 600;

/** Gold kept back before a purchase on the herd ladder, so seeds are always paid for. */
const HERD_RESERVE = 800;

const HERD_PRICES: HerdPrices = {
  build: { coop: COOP_COST.coin, barn: BARN_COST.coin },
  upgrade: {
    coop: { 2: COOP_UPGRADES[2]!.coin, 3: COOP_UPGRADES[3]!.coin },
    barn: { 2: BARN_UPGRADES[2]!.coin, 3: BARN_UPGRADES[3]!.coin },
  },
  animal: Object.fromEntries(
    Object.values(SPECIES).map((sp) => [sp.id, sp.price]),
  ) as Record<Species, number>,
  kitchen: HOUSE_UPGRADES[0]!.coin,
};

/** Every fish a rod can land, and the lobster. */
const FISH_IDS = new Set<string>([...FISH.map((f) => f.id), "pearl-lobster"]);

/** The meals a player cooks first for a slot that takes any meal. */
const MEAL_ORDER = ["fried-egg", "baked-potato", "garden-salad"];

/** The far pots (river, lakes, sea) are visited every this many played days. */
const POT_ROUND_DAYS = 3;

/**
 * The villagers called on for a Cook's recipe letter at five hearts: the innkeeper (the custard, two eggs
 * and milk). Odette's market pie and hotpot were tried and left out (trace 2026-11-29): the pie wants
 * cheese from a press, and a known pie crowded the easy custard out of the dish plan.
 */
const FRIENDS = ["hattie"];

/**
 * The four of six crops the bot grows for an "any four" crop bundle (note 155): the three it grew before
 * and one more. Planting all six cost seed money and days the herd needed.
 */
const PLANNED_CROPS: Record<string, readonly string[]> = {
  "spring-crops": ["parsnip", "potato", "cauliflower", "kale"],
  "summer-crops": ["radish", "tomato", "melon", "corn"],
};

/** The metal a slot that takes any bar is filled with: the cheapest. */
const PREFERRED: Record<string, string> = { "any-bar": "copper-bar" };

/** Bundle rewards the bot has no use for. A player would put these in a chest or place them. */
const UNUSED_REWARDS = [
  "glow-ring",
  "small-glow-ring",
  "magnet-ring",
  "glint-lure",
  "warp-totem-beach",
  "green-glass-lantern",
  "coop-heater",
  "charcoal-kiln",
  "seed-maker",
  "keg",
];

/** Machines and gear the bot keeps out of the bin. */
const HOLD = new Set<string>([
  "cheese-press",
  "loom",
  "oil-maker",
  "dye-vat",
  "preserves-jar",
  "bee-house",
  POT_ITEM,
  ...RODS.map((r) => r.id),
  ...BAITS.map((b) => b.id),
  ...LURES.map((l) => l.id),
]);

class Bot {
  /** Gold in and out of the current season (money reporting only). */
  ledger!: Ledger;
  /** Game minutes spent on each part of the day, over the whole run (a debugging aid for the sim). */
  readonly timeBy: Record<string, number> = {};
  /** Batches started in the furnace, by bar id (a debugging aid for the pacing trace). */
  readonly smelted: Record<string, number> = {};
  /** Bites on the line by fish id, and how many were landed (a debugging aid for the pacing trace). */
  readonly bites: Record<string, number> = {};
  readonly landedFish: Record<string, number> = {};
  private wantsCache?: { key: string; wants: Want[] };
  /** Units owed by the hall for each good, with an any-metal slot counted as the cheapest metal. */
  private owedMap = new Map<string, number>();
  /** Counts hand-ins, so the cached wants are rebuilt after each one. */
  private handIns = 0;
  private readonly walker: Walker;
  private playing = true;
  private daysPlayed = 0;

  constructor(
    private readonly g: GameState,
    private readonly p: Persona,
    private readonly random: () => number,
  ) {
    this.walker = new Walker(g);
  }

  private get day(): number {
    return this.g.day.clock.day;
  }

  private get minutes(): number {
    return this.g.day.clock.minutes;
  }

  private get lateNight(): boolean {
    return this.minutes >= BED_TIME || this.g.day.over;
  }

  /** Sleep: go to the bed, then let the core end the day. */
  endDay() {
    if (!this.g.day.over) this.walker.goToBed();
    const moneyBefore = this.g.money;
    const binLines = this.g.bin.each().map((l) => ({ ...l }));
    const report = sleep(
      this.g,
      maps.get(START.map).forageSpots,
      this.random,
      maps.get(START.map),
    );
    this.walker.wake();
    // The bin pays by item; a pass-out takes a share; anything else overnight is orders and the like.
    let binTotal = 0;
    for (const l of binLines) {
      this.ledger.earn(incomeBucket(l.id), l.count * l.unit);
      binTotal += l.count * l.unit;
    }
    this.ledger.pay("pass-out", report.moneyLost);
    const rest = this.g.money - moneyBefore - binTotal + report.moneyLost;
    if (rest < 0) this.ledger.pay("other (overnight)", -rest);
    else this.ledger.earn("other (overnight)", rest);
    return report;
  }

  playDay(): void {
    this.playing = this.random() < this.p.playChance;
    if (!this.playing) return;
    this.daysPlayed++;
    today = this.day;
    this.chooseProfessions();
    const g = this.g;
    this.refreshPlans();
    // Order follows what a player does: crops first, then the walk for goods.
    const t = (name: string, run: () => void) => {
      const from = this.g.day.clock.minutes;
      const moneyFrom = this.g.money;
      boughtInTask = 0;
      run();
      // What the task did to the purse beyond shop purchases (already booked by item).
      const rest = this.g.money - moneyFrom + boughtInTask;
      if (rest < 0) this.ledger.pay(taskSink(name), -rest);
      else this.ledger.earn(`other (${name})`, rest);
      this.timeBy[name] =
        (this.timeBy[name] ?? 0) + (this.g.day.clock.minutes - from);
    };
    // A dawn fish bites only before 8 am, so that trip comes before the chores.
    if (this.p.keepsForHall && this.dawnNeeds().size > 0)
      t("fish", () => this.fishTrips(true));
    t("paths", () => this.openPaths());
    t("harvest", () => this.harvestRipe());
    t("pack", () => this.packManage());
    t("sprinklers", () => {
      // Morning gold, before the seeds take it.
      if (this.p.keepsForHall) this.tendSprinklers();
      this.placeSprinklers();
    });
    t("plant", () => this.plantWanted());
    t("water", () => {
      if (!isRaining(g.weather) && !this.lateNight) this.waterAll();
    });
    t("mail", () => this.readMail());
    t("forage", () => {
      if (this.random() < this.p.forageChance) this.sweepForage();
    });
    this.eatIfLow();
    t("animals", () => this.tendAnimals());
    if (this.p.keepsForHall) {
      t("furnace", () => this.tendFurnace());
      t("woodland", () => this.gatherWoodland());
      t("artisan", () => this.tendArtisan());
      t("sprinklers", () => this.tendSprinklers());
    }
    t("cook", () => this.cookFor());
    t("herd", () => this.buyHerd());
    this.eatIfLow();
    t("forest", () => this.forestTrip());
    this.eatIfLow();
    t("fish", () => this.fishTrips());
    t("pots", () => this.tendPots());
    t("social", () => this.socialize());
    t("carpenter", () => this.carpenterErrands());
    t("hall", () => {
      if (this.dueFor(this.p.hallEvery)) this.visitHall();
    });
    if (this.p.keepsForHall) t("furnace", () => this.tendFurnace());
    t("story", () => this.watchStory());
    t("tidy", () => {
      this.tidyTrees();
      this.buildSilo();
      this.tidyGrass();
    });
    t("ship", () => this.shipSurplus());
    // The last day of a season: sweep the fields again before bed, since anything left withers.
    if (dateOf(this.day).dayOfSeason === DAYS_PER_SEASON)
      t("harvest", () => this.harvestRipe());
  }

  /**
   * The story scenes that are due (note 144), as FarmScene starts them on
   * entering a map: the hall's room scenes, the bridge on a sunny day, and the
   * visit on the farm. The player goes where the scene is.
   */
  private watchStory(): void {
    const g = this.g;
    noteRooms(g);
    for (const map of ["hall", BRIDGE_MAP, "farm"]) {
      if (this.lateNight || !dueStoryScene(g, map)) continue;
      if (!this.walker.tryEnter(map)) continue;
      const scene = dueStoryScene(g, map);
      if (scene) finishStory(g, scene.id);
    }
    this.walker.go("farm");
  }

  private dueFor(every: number): boolean {
    return this.daysPlayed % every === 0;
  }

  private chooseProfessions(): void {
    for (;;) {
      const skill = pendingChoice(this.g.skills);
      if (!skill) return;
      const first = optionsFor(skill)[0];
      if (!first || !choose(this.g.skills, skill, first.id)) return;
    }
  }

  // ---- the farm ----

  private act(target: Spot, run: () => { ok: boolean }): boolean {
    if (this.lateNight || !this.walker.goNextTo(target)) return false;
    const ok = run().ok;
    this.pickUp(target);
    this.walker.spend(TIME.action);
    return ok;
  }

  /** Drops lie on the ground (note 43): the player stands next to the spot and pulls them in. */
  private pickUp(near: Spot): void {
    const g = this.g;
    const grounds = [g.ground];
    for (let n = 1; n <= g.mines.deepest; n++) {
      const f = g.mines.today(n, this.day);
      if (f) grounds.push(f.ground);
    }
    for (const ground of grounds) ground.collect(g.inventory, near, 1);
  }

  /** Visit targets nearest first, as a player sweeping a field does. */
  private nearestFirst(targets: Spot[], visit: (s: Spot) => void): void {
    const left = [...targets];
    while (left.length > 0 && !this.lateNight) {
      const costs = this.walker.costsNextTo(left);
      const best = Math.min(...costs);
      const at = costs.indexOf(best);
      const [next] = left.splice(at, 1);
      if (next && best < Infinity) visit(next);
    }
  }

  private farmWater: Spot[] = [];

  private plots() {
    return [...this.g.farm.each()];
  }

  private harvestRipe(): void {
    if (this.walker.mapId !== "farm") this.walker.go("farm");
    const ripe = this.plots().filter(({ x, y }) => this.g.farm.isRipe(x, y));
    this.nearestFirst(ripe, (s) =>
      this.act(s, () => harvest(this.g, s.x, s.y, this.random)),
    );
  }

  private waterAll(): void {
    if (this.random() < this.p.forgetWater) return;
    const dry = this.plots().filter(
      ({ plot }) => plot.crop && !plot.wateredToday,
    );
    this.nearestFirst(dry, (s) => {
      // The can holds 40 to 100 tiles (note 103): refill at the pond when it runs dry.
      if (this.g.canWater < 1) this.refillCan();
      this.act(s, () => water(this.g, s.x, s.y));
    });
  }

  /** Walk to the nearest water on the farm and fill the can, as a player does. */
  private refillCan(): void {
    if (this.lateNight) return;
    const map = maps.get(START.map);
    if (this.farmWater.length === 0)
      for (let y = 0; y < map.height; y++)
        for (let x = 0; x < map.width; x++)
          if (map.isWater(x, y)) this.farmWater.push({ x, y });
    const costs = this.walker.costsNextTo(this.farmWater);
    const best = Math.min(...costs);
    const shore = this.farmWater[costs.indexOf(best)];
    if (!shore || best === Infinity) return;
    this.act(shore, () => {
      fillCan(this.g);
      return { ok: true };
    });
  }

  private sweepForage(): void {
    const g = this.g;
    const map = maps.get(START.map);
    const spots = map.forageSpots.filter((s) => g.forage.itemAt(s.x, s.y));
    const cap = this.p.forageMax;
    this.nearestFirst(spots.slice(0, Math.max(cap, 0) || spots.length), (s) =>
      this.act(s, () => forage(g, s.x, s.y, this.random)),
    );
  }

  private eatIfLow(): void {
    if (this.g.day.energy.current > 40) return;
    const inv = this.g.inventory;
    // Never eat what the hall or a plan is waiting for.
    const keep = [...this.wanted(), ...this.extraWants()];
    for (let i = 0; i < inv.size; i++) {
      const slot = inv.slot(i);
      if (
        slot &&
        itemById(splitQuality(slot.id).base)?.energy &&
        !keep.some((w) => fillsWant(w, slot.id)) &&
        eat(this.g, slot.id).ok
      )
        return;
    }
  }

  // ---- the woodland and the smith ----

  /** Units the hall and the plans want, before counting what crafting would use (so a machine gap can ask without looping). */
  private plainOwed(item: string): number {
    this.wanted();
    return (this.owedMap.get(item) ?? 0) + (this.extra.get(item) ?? 0);
  }

  /** Units of an item the hall, the plans and the crafting still want, whether or not the pack holds them. */
  private owedOf(item: string): number {
    this.wanted();
    const hall = this.owedMap.get(item) ?? 0;
    const craft = this.craftWants().filter((w) => w.item === item).length;
    return hall + craft + (this.extra.get(item) ?? 0) + this.siloNeed(item);
  }

  /** Units of an item still owed and not yet in the pack. */
  private shortOf(item: string): number {
    return Math.max(this.owedOf(item) - this.g.inventory.count(item), 0);
  }

  /** Units of a material the silo still needs. Only asked once the bot is flush, so the hall is not slowed. */
  private siloNeed(item: string): number {
    const g = this.g;
    if (g.animals.silo || g.animals.siloDays > 0) return 0;
    // With animals to feed the silo comes early; otherwise only once the bot is flush.
    const herd = g.animals.animals.length > 0;
    if (!herd && g.money < SILO_MONEY) return 0;
    // The hall's own stone and bars come first, so the silo never delays a bundle.
    if (!herd && (!g.hall.complete("woodland") || !g.hall.complete("smiths")))
      return 0;
    // And only past the day the bot usually finishes the hall, so its mine and furnace trips never delay a bundle.
    if (!herd && this.day < SILO_FROM_DAY) return 0;
    return item === "stone" || item === "copper-bar" ? SILO_COST[item] : 0;
  }

  /** Order the silo once the pack holds its materials: it lets the bot keep the hay from cut grass. */
  private buildSilo(): void {
    const g = this.g;
    if (g.animals.silo || g.animals.siloDays > 0 || this.lateNight) return;
    const herd = g.animals.animals.length > 0;
    if (!herd && (g.money < SILO_MONEY || this.day < SILO_FROM_DAY)) return;
    // Stone and bars owed to the hall stay in the pack first.
    for (const id of ["stone", "copper-bar"]) if (this.shortOf(id) > 0) return;
    if (siloProblem(g) === undefined) this.placeSilo();
  }

  /** Stand the silo on the free spot nearest the farm's old silo spot. */
  private placeSilo(): void {
    const g = this.g;
    const map = farmMapOf(g);
    const mapId = farmTypeById(g.farmType).map;
    const near = SILO_SITES[mapId]!;
    const far = Math.max(map.width, map.height);
    for (let r = 0; r < far; r++)
      for (let dy = -r; dy <= r; dy++)
        for (let dx = -r; dx <= r; dx++)
          if (
            Math.max(Math.abs(dx), Math.abs(dy)) === r &&
            orderBuildingAt(g, map, mapId, "silo", near.x + dx, near.y + dy)
          )
            return;
  }

  /** Chop trees, cut weeds and break rocks for the Woodland bundle and the builds. */
  private gatherWoodland(): void {
    const g = this.g;
    if (
      this.lateNight ||
      !["wood", "sap", "fiber", "stone"].some((i) => this.shortOf(i) > 0)
    )
      return;
    const spare = () => g.day.energy.current > 30 && !this.lateNight;
    const logging = () => this.shortOf("wood") > 0 || this.shortOf("sap") > 0;
    if (logging()) {
      this.walker.go("farm");
      this.logHere();
    }
    // Weeds spread a little each night, so a patient player lets them grow and
    // cuts a bunch at once, at the end of a season or when the farm is thick.
    const season = dateOf(this.day);
    const ripe =
      g.weeds.count >= 40 || season.dayOfSeason > DAYS_PER_SEASON - 3;
    if (this.shortOf("fiber") > 0 && ripe) {
      this.walker.go("farm");
      const weeds = [...g.weeds.each()];
      this.nearestFirst(weeds, (w) => {
        if (this.shortOf("fiber") > 0 && spare())
          this.act(w, () => clearWeed(g, w.x, w.y, "hoe", this.random));
      });
    }
    if (this.shortOf("stone") > 0 && minesOpen(this.day)) {
      this.walker.go("farm");
      this.breakRocks(undefined);
      for (const floor of [1, 2, 3])
        if (this.shortOf("stone") > 0 && spare() && this.walker.descend(floor))
          this.breakRocks(floor);
    }
  }

  /** Fell the nearest mature trees on the map the bot stands on while wood is owed. */
  private logHere(): void {
    const g = this.g;
    const spare = () => g.day.energy.current > 30 && !this.lateNight;
    const logging = () => this.shortOf("wood") > 0 || this.shortOf("sap") > 0;
    const bad = new Set<string>();
    while (logging() && spare()) {
      const trees = [...g.trees.each()].filter(
        (t) =>
          (t.stump || t.stage >= MATURE_STAGE) && !bad.has(`${t.x},${t.y}`),
      );
      if (trees.length === 0) break;
      const costs = this.walker.costsNextTo(trees);
      const at = costs.indexOf(Math.min(...costs));
      const t = trees[at] as Spot;
      if (costs[at] === Infinity) break;
      let guard = 0;
      while (g.trees.at(t.x, t.y) && spare() && guard++ < 30)
        if (!this.act(t, () => chop(g, t.x, t.y, this.random))) {
          bad.add(`${t.x},${t.y}`);
          break;
        }
    }
  }

  /** Scythe a few of the nearest grass tiles a day: no energy, hay to the silo when there is one. */
  private tidyGrass(): void {
    const g = this.g;
    // Grass is only worth a walk for hay, so the bot cuts it once it has a silo
    // (tilling clears the grass where it plants, so it never blocks a field).
    if (this.lateNight || g.grass.count === 0 || siloCapacity(g) === 0) return;
    this.walker.go("farm");
    const grass = [...g.grass.each()];
    const costs = this.walker.costsNextTo(grass);
    const order = grass
      .map((t, i) => ({ t, c: costs[i] as number }))
      .filter((o) => o.c < Infinity)
      .sort((a, b) => a.c - b.c)
      .slice(0, TIDY_GRASS);
    for (const { t } of order)
      if (g.grass.at(t.x, t.y))
        this.act(t, () => cutGrass(g, t.x, t.y, this.random));
  }

  /** Fell the trees that have grown a way off the farm shut, as any player would. */
  private openPaths(): void {
    const g = this.g;
    this.walker.go("farm");
    if (this.walker.mapId !== "farm") return;
    const skip = new Set<string>();
    for (
      let n = 0;
      n < 40 && !this.lateNight && g.day.energy.current > 10;
      n++
    ) {
      const t = this.walker.treeInTheWay(skip);
      if (!t) return;
      if (!this.act(t, () => chop(g, t.x, t.y, this.random)))
        skip.add(`${t.x},${t.y}`);
    }
  }

  /** Cut a few of the nearest young trees each day, so the farm is not grown over and the doors stay open. */
  private tidyTrees(): void {
    const g = this.g;
    if (this.lateNight || g.day.energy.current < 60) return;
    this.walker.go("farm");
    const young = [...g.trees.each()].filter(
      (t) => !t.large && !t.stump && t.stage < MATURE_STAGE,
    );
    const costs = this.walker.costsNextTo(young);
    const order = young
      .map((t, i) => ({ t, c: costs[i] as number }))
      .filter((o) => o.c < Infinity)
      .sort((a, b) => a.c - b.c)
      .slice(0, TIDY_TREES);
    for (const { t } of order)
      if (g.trees.at(t.x, t.y))
        this.act(t, () => chop(g, t.x, t.y, this.random));
  }

  /** Break the nearest rocks on the farm or a mine floor while stone is wanted. */
  private breakRocks(floor: number | undefined): void {
    const g = this.g;
    const rocksOf = () =>
      floor === undefined ? g.rocks : g.mines.visit(floor, this.day).rocks;
    while (this.shortOf("stone") > 0) {
      // Boulders want the Steel pickaxe; the bot leaves them all lie.
      const rocks = [...rocksOf().each()].filter(
        (r) => floor !== undefined || !this.walker.map.isBoulder(r.x, r.y),
      );
      if (rocks.length === 0 || !(g.day.energy.current > 30)) return;
      const costs = this.walker.costsNextTo(rocks);
      const at = costs.indexOf(Math.min(...costs));
      const r = rocks[at];
      if (!r || costs[at] === Infinity) return;
      let guard = 0;
      while (rocksOf().at(r.x, r.y) && guard++ < 10) {
        if (!this.act(r, () => mine(g, r.x, r.y, floor, this.random))) return;
      }
    }
  }

  /** Bars of one kind the Smith's slots still lack. The bot keeps these for the hall: crafting and the furnace queue come second. */
  private smithsLack(bar: string): number {
    if (this.g.hall.complete("smiths")) return 0;
    const slot = BUNDLES.find((b) => b.id === "smiths")?.items.find(
      (i) => i.id === bar,
    );
    return slot ? Math.max(slot.count - this.g.hall.have("smiths", bar), 0) : 0;
  }

  /** True when the pack can pay for a recipe and still leave the Smith's the bars it lacks (trace 2026-11-25: sprinklers ate every iron bar). */
  private canSpare(r: NonNullable<ReturnType<typeof recipeById>>): boolean {
    if (!canCraft(this.g, r)) return false;
    return r.ingredients.every(
      (i) =>
        this.g.inventory.count(i.item) - this.smithsLack(i.item) >= i.count,
    );
  }

  /** Bars the Smith's bundle still wants, as bar id and how many. */
  private barsOwed(): { bar: (typeof BARS)[number]; n: number }[] {
    return BARS.map((bar) => ({
      bar,
      n: this.shortOf(bar.id),
    })).filter((b) => b.n > 0);
  }

  /** Bars still missing for a machine the hall's goods need. */
  private machineBars(): { bar: (typeof BARS)[number]; n: number }[] {
    const need = new Map<string, number>();
    for (const id of this.machineGaps())
      for (const i of recipeById(id)?.ingredients ?? [])
        need.set(i.item, (need.get(i.item) ?? 0) + i.count);
    return BARS.map((bar) => ({
      bar,
      n: (need.get(bar.id) ?? 0) - this.g.inventory.count(bar.id),
    })).filter((o) => o.n > 0);
  }

  /** Collect a done bar, shop for ore and coal, and start the next bar. */
  private tendFurnace(): void {
    const g = this.g;
    if (
      (g.hall.complete("smiths") && this.barsOwed().length === 0) ||
      !minesOpen(this.day) ||
      this.lateNight
    )
      return;
    // Hand over the first copper ore, so the smith brings the furnace.
    if (!g.mines.copperHandedIn && g.money > 200) {
      if (!this.walker.goToService("forge", "smith")) return;
      buy(g.inventory, g, COPPER_ORE, 1);
      handOverCopper(g);
      this.walker.go("farm");
      return;
    }
    if (!g.furnace.gifted) return;
    if (g.furnace.job && !barsReady(g)) return;
    // A queued sprinkler's bars go first, and alone: it pays for itself, and the hall's whole bar bill would hold the furnace and the gold back.
    const sprinklerNeed = new Map<string, number>();
    for (const id of this.sprinklerQueue)
      for (const i of recipeById(id)?.ingredients ?? [])
        sprinklerNeed.set(i.item, (sprinklerNeed.get(i.item) ?? 0) + i.count);
    const forSprinklers = this.barsOwed()
      .map((o) => ({
        bar: o.bar,
        n: Math.min(
          o.n,
          (sprinklerNeed.get(o.bar.id) ?? 0) - g.inventory.count(o.bar.id),
        ),
      }))
      .filter((o) => o.n > 0);
    // Every other day, so the Smith's bars are not starved by a sprinkler a day for weeks.
    // The Smith's own bars go first, the slowest bar first (gold 300 minutes), so sprinkler bars do not starve it.
    const hallFirst = BARS.some((b) => this.smithsLack(b.id) > 0);
    // A machine the hall's goods hang on comes before both: without the oil
    // maker's gold bar there is never any oil.
    const forMachines = this.machineBars();
    const owed = forMachines.length
      ? forMachines
      : hallFirst
        ? this.barsOwed().sort(
            (a, b) =>
              Number(this.smithsLack(b.bar.id) > 0) -
                Number(this.smithsLack(a.bar.id) > 0) ||
              b.bar.minutes - a.bar.minutes,
          )
        : forSprinklers.length > 0 && this.day % 2 === 0
          ? forSprinklers
          : this.barsOwed();
    if (g.furnace.job || owed.length > 0) {
      if (!this.walker.goToService("farm", "furnace")) return;
      collect(g);
    }
    const next = owed.find((o) => o.n > 0);
    if (!next || g.furnace.job) return;
    // Buy what the rest of the bars need in one trip, then smelt.
    const ore = next.bar.ore;
    const needsTrip = owed.some(
      ({ bar, n }) =>
        g.inventory.count(bar.ore) < n * ORE_PER_BAR ||
        g.inventory.count(COAL) < n * COAL_PER_BAR,
    );
    // A careful farmer keeps money back for seeds, and buys ore with spare gold.
    const bill = owed.reduce(
      (t, { bar, n }) =>
        t +
        (ORES.find((o) => o.id === bar.ore)?.buyPrice ?? 0) *
          Math.max(n * ORE_PER_BAR - g.inventory.count(bar.ore), 0) +
        COAL_BUY_PRICE * n * COAL_PER_BAR,
      0,
    );
    if (
      needsTrip &&
      g.money >= bill + SEED_RESERVE &&
      this.walker.goToService("forge", "smith")
    ) {
      for (const { bar, n } of owed) {
        const def = ORES.find((o) => o.id === bar.ore);
        const want = n * ORE_PER_BAR - g.inventory.count(bar.ore);
        if (def && want > 0) buy(g.inventory, g, def.id, want);
      }
      const coal = owed.reduce((t, o) => t + o.n * COAL_PER_BAR, 0);
      if (coal > g.inventory.count(COAL))
        buy(g.inventory, g, COAL, coal - g.inventory.count(COAL));
      this.walker.go("farm");
    }
    if (g.inventory.count(ore) < ORE_PER_BAR) return;
    if (
      this.walker.goToService("farm", "furnace") &&
      smelt(g, next.bar.id) === undefined
    )
      this.smelted[next.bar.id] = (this.smelted[next.bar.id] ?? 0) + 1;
  }

  // ---- what the hall wants ----

  /**
   * Goods an unfinished bundle still takes, one entry for each unit still
   * owed. A bundle that asks for counts is played for `required` of its goods
   * only (`bulkGoods`), since a stack of five is a lot of farming.
   */
  private wanted(): Want[] {
    const key = `${this.day}:${this.handIns}`;
    if (this.wantsCache?.key === key) return this.wantsCache.wants;
    const out: Want[] = [];
    for (const b of this.g.hall.bundles) {
      if (UNPLAYED_BUNDLES.includes(b.id) || this.g.hall.complete(b.id))
        continue;
      if (!this.listKnown(b.room)) continue;
      const bulk = b.items.some((i) => i.count > 1);
      const planned = PLANNED_CROPS[b.id];
      const goods = bulk
        ? this.bulkGoods(b)
        : planned
          ? b.items.filter((i) => planned.includes(i.id))
          : b.items;
      for (const i of goods)
        for (let n = this.g.hall.have(b.id, i.id); n < i.count; n++)
          out.push({
            bundle: b.id,
            item: i.id,
            room: b.room,
            min: i.minQuality,
            ...(i.anyOf ? { anyOf: i.anyOf } : {}),
          });
    }
    this.owedMap = new Map();
    for (const w of out) {
      const k = w.anyOf ? PREFERRED[w.item] : w.item;
      if (k) this.owedMap.set(k, (this.owedMap.get(k) ?? 0) + 1);
    }
    this.wantsCache = { key, wants: out };
    return out;
  }

  private candlesChosen = false;

  /**
   * The goods of a counted bundle the bot goes for: the first `required`, but candles in place of oil for a
   * player who can make them and not yet an oil maker (farming 3 against 8, note 148). The choice stays.
   */
  private bulkGoods(b: BundleDef): BundleDef["items"] {
    const first = b.items.slice(0, b.required);
    const candle = b.items.find((i) => i.id === "candle");
    if (!candle || first.includes(candle)) return first;
    const can = (id: string) => {
      const r = recipeById(id);
      return !!r && known(this.g, r);
    };
    this.candlesChosen ||= can("candle") && !can("oil-maker");
    return this.candlesChosen
      ? first.map((i) => (i.id === "oil" ? candle : i))
      : first;
  }

  /** True when the player has a bundle's list: its room is open, or it is known beforehand. */
  private listKnown(room: string): boolean {
    if (this.g.hall.roomOpen(room)) return true;
    return (
      room === LAST_ROOM && this.p.plansWholeHall && this.day >= FOREKNOWN_DAY
    );
  }

  /** Stacks in the backpack, as stack id and count. */
  private stacks(): { id: string; count: number }[] {
    const out: { id: string; count: number }[] = [];
    const inv = this.g.inventory;
    for (let i = 0; i < inv.size; i++) {
      const s = inv.slot(i);
      if (s) out.push(s);
    }
    return out;
  }

  /** Hand-ins that would be accepted now: bundle and stack id. */
  private handable(): { bundle: string; stack: string; room: string }[] {
    const out: { bundle: string; stack: string; room: string }[] = [];
    // Bars queued for a sprinkler stay in the pack, whatever the hall asks.
    const taken = new Map<string, number>();
    for (const id of this.sprinklerQueue)
      for (const i of recipeById(id)?.ingredients ?? [])
        taken.set(i.item, (taken.get(i.item) ?? 0) + i.count);
    for (const w of pickiestFirst(this.wanted())) {
      for (const s of this.stacks()) {
        if (!fillsWant(w, s.id)) continue;
        const used = taken.get(s.id) ?? 0;
        if (used >= s.count) continue;
        if (this.g.hall.problem(this.g.inventory, w.bundle, s.id)) continue;
        taken.set(s.id, used + 1);
        out.push({ bundle: w.bundle, stack: s.id, room: w.room });
        break;
      }
    }
    return out;
  }

  private visitHall(): void {
    const offers = this.handable();
    if (offers.length === 0 || this.lateNight) return;
    // Rooms that open mid visit are handled by looping until nothing is left.
    for (let round = 0; round < 4; round++) {
      const now = this.handable();
      if (now.length === 0) break;
      for (const room of new Set(now.map((o) => o.room))) {
        if (!this.walker.goToService("hall", room)) continue;
        for (const o of now.filter((x) => x.room === room)) {
          this.g.hall.handIn(this.g.inventory, this.g, o.bundle, o.stack);
          this.handIns++;
        }
      }
    }
    this.walker.go("farm");
  }

  // ---- artisan goods ----

  /** True while the Artisan Goods bundle still wants this slot (jam, pickles, honey, apple, cherry). */
  private owes(slot: string): boolean {
    const g = this.g;
    return (
      ARTISAN_MODE !== "off" &&
      !g.hall.complete("artisan-goods") &&
      g.hall.have("artisan-goods", slot) < 1 &&
      !this.stacks().some((s) => categoryOf(splitQuality(s.id).base) === slot)
    );
  }

  private placedOf(id: string) {
    return [...this.g.machines.each()].filter((m) => m.id === id);
  }

  /** Machines the bot wants and does not have: the jar for jam or pickles, the bee house for honey. */
  private machineGaps(): string[] {
    const g = this.g;
    if (!this.p.keepsForHall || ARTISAN_MODE === "off") return [];
    // SIM_ARTISAN=after waits for Woodland and the Smith's, as a player who finishes one room first.
    if (
      ARTISAN_MODE === "after" &&
      !(g.hall.complete("woodland") && g.hall.complete("smiths"))
    )
      return [];
    const gaps: string[] = [];
    const missing = (id: string) =>
      this.placedOf(id).length === 0 && g.inventory.count(id) === 0;
    const open = (id: string) => {
      const r = recipeById(id);
      return !!r && known(g, r);
    };
    if (
      (this.owes("jam") || this.owes("pickles") || this.preservesShort() > 0) &&
      missing("preserves-jar") &&
      open("preserves-jar")
    )
      gaps.push("preserves-jar");
    // The candles want wax, which a hive gives now and then: a player with that list builds a few.
    const hives =
      this.unmetOf("candle") > 0
        ? CANDLE_HIVES
        : this.owes("honey") || this.plainOwed("honey") > 0
          ? 1
          : 0;
    if (
      this.placedOf("bee-house").length + g.inventory.count("bee-house") <
        hives &&
      open("bee-house")
    )
      gaps.push("bee-house");
    for (const [good, machine] of [
      ["oil", "oil-maker"],
      ["cloth", "loom"],
      ["cheese", "cheese-press"],
    ] as const)
      if (this.unmetOf(good) > 0 && missing(machine) && open(machine))
        gaps.push(machine);
    return gaps;
  }

  /** What the bot must gather to craft the machines it lacks, one entry a unit. */
  private craftWants(): Want[] {
    const out: Want[] = [];
    for (const id of [...this.machineGaps(), ...this.sprinklerQueue])
      for (const i of recipeById(id)?.ingredients ?? [])
        for (let n = 0; n < i.count; n++)
          out.push({ bundle: "craft", item: i.item, room: "", min: "normal" });
    return out;
  }

  // ---- sprinklers (#181) ----

  /** Sprinkler recipes to build now, set once a day by `tendSprinklers` so the furnace trips ask for their bars. */
  private sprinklerQueue: string[] = [];

  /** Gold held back from the herd while a queued sprinkler's bars are still to be bought, so the herd never starves it. */
  private sprinklerReserve(): number {
    const g = this.g;
    const short = this.sprinklerQueue.some((id) => {
      const r = recipeById(id);
      return !!r && !this.canSpare(r);
    });
    return short ? SPRINKLER_MONEY : 0;
  }

  /** Tiles the placed sprinklers water, as "x,y" keys. */
  private coveredTiles(): Set<string> {
    const out = new Set<string>();
    for (const s of this.g.sprinklers.each())
      for (const [dx, dy] of sprinklerById(s.id)?.reach ?? [])
        out.add(`${s.x + dx},${s.y + dy}`);
    return out;
  }

  /**
   * Decide what to build: a sprinkler for every four crops that stand or are
   * about to stand out of reach of one, as soon as the recipe is known and the
   * bot has spare gold. The bars come through the furnace and the smith's ore
   * like the hall's. The quality tier needs a quartz crystal, which only a mine
   * rock gives, so it is built only when the pack happens to hold one.
   */
  private tendSprinklers(): void {
    const g = this.g;
    if (this.lateNight || this.day < 3) return;
    const held = (id: string) => g.inventory.count(id);
    // Enough is enough: past this the furnace's bars belong to the hall.
    if (
      g.sprinklers.count + held("sprinkler") + held("quality-sprinkler") >=
      SPRINKLER_CAP
    ) {
      this.sprinklerQueue = [];
      return;
    }
    // Build what the pack's materials allow; a built one leaves the queue.
    this.sprinklerQueue = this.sprinklerQueue.filter((id) => {
      const r = recipeById(id);
      return !(r && known(g, r) && this.canSpare(r) && !craft(g, id));
    });
    for (const id of ["quality-sprinkler", "sprinkler"]) {
      const r = recipeById(id);
      while (r && known(g, r) && this.canSpare(r) && held(id) < 4) {
        if (craft(g, id)) break;
      }
    }
    const covered = this.coveredTiles();
    const uncovered = this.plots().filter(
      ({ x, y, plot }) => plot.crop && !covered.has(`${x},${y}`),
    ).length;
    const demand =
      uncovered +
      this.cropPlan().length -
      4 * (held("sprinkler") + held("quality-sprinkler")) -
      4 * this.sprinklerQueue.length;
    if (demand < 3 || g.money < SPRINKLER_MONEY) return;
    const quality = recipeById("quality-sprinkler");
    const basic = recipeById("sprinkler");
    const room =
      (g.money >= 3 * SPRINKLER_MONEY ? 2 : 1) - this.sprinklerQueue.length;
    for (let i = 0; i < Math.min(room, Math.ceil(demand / 4)); i++) {
      if (
        quality &&
        known(g, quality) &&
        held("quartz-crystal") >
          this.sprinklerQueue.filter((q) => q === quality.id).length
      )
        this.sprinklerQueue.push(quality.id);
      else if (basic && known(g, basic)) this.sprinklerQueue.push(basic.id);
    }
  }

  /** Worth of a site: tiles in reach that would be newly watered, crops weighing double. */
  private siteScore(
    map: ReturnType<typeof maps.get>,
    s: Spot,
    id: string,
    covered: Set<string>,
  ): number {
    const g = this.g;
    let score = 0;
    for (const [dx, dy] of sprinklerById(id)?.reach ?? []) {
      const x = s.x + dx;
      const y = s.y + dy;
      if (covered.has(`${x},${y}`) || !map.isTillable(x, y)) continue;
      if (g.sprinklers.at(x, y) || g.trees.at(x, y)) continue;
      score += g.farm.plotAt(x, y)?.crop ? 2 : 1;
    }
    return score;
  }

  /** Stand the sprinklers in the pack where they water the most uncovered soil near the house; swap a basic for a quality one when it gains. */
  private placeSprinklers(): void {
    const g = this.g;
    if (this.lateNight) return;
    const map = maps.get(START.map);
    const have = () =>
      g.inventory.count("sprinkler") + g.inventory.count("quality-sprinkler");
    if (have() === 0) return;
    this.walker.go("farm");
    const sites = this.freeSoil(map, 400).filter(
      (s) =>
        isClear(g, map, s.x, s.y) &&
        !g.farm.plotAt(s.x, s.y) &&
        !this.nearYoungTree(s.x, s.y),
    );
    let guard = 0;
    while (have() > 0 && guard++ < 12 && !this.lateNight) {
      const id =
        g.inventory.count("quality-sprinkler") > 0
          ? "quality-sprinkler"
          : "sprinkler";
      const covered = this.coveredTiles();
      let best: Spot | undefined;
      let bestScore = 0;
      for (const s of sites) {
        if (g.sprinklers.at(s.x, s.y)) continue;
        const sc = this.siteScore(map, s, id, covered);
        if (sc > bestScore) {
          best = s;
          bestScore = sc;
        }
      }
      if (!best || bestScore < 3) break;
      const at = best;
      if (!this.act(at, () => placeSprinkler(g, map, at.x, at.y, id))) break;
    }
    // Upgrade: a quality sprinkler in the pack and nowhere new to put it, so it replaces a basic one.
    if (g.inventory.count("quality-sprinkler") > 0 && !this.lateNight) {
      const covered = this.coveredTiles();
      for (const b of [...g.sprinklers.each()].filter(
        (x) => x.id === "sprinkler",
      )) {
        // Corners the basic one leaves dry that hold crops or open soil.
        const gain = this.siteScore(map, b, "quality-sprinkler", covered);
        if (gain < 3) continue;
        if (!this.act(b, () => pickUpSprinkler(g, b.x, b.y))) break;
        if (
          !this.act(b, () =>
            placeSprinkler(g, map, b.x, b.y, "quality-sprinkler"),
          )
        )
          break;
        break;
      }
    }
  }

  /** Fruit and vegetables to hold back from the bin for the jar's next two batches. */
  private produceReserve(): Record<"fruit" | "vegetable", number> {
    return {
      fruit: this.owes("jam") ? 1 : 0,
      vegetable: this.owes("pickles") ? 1 : 0,
    };
  }

  /** A clear tile near the house door for a machine. */
  private machineSpot(): Spot | undefined {
    const g = this.g;
    const map = maps.get(START.map);
    return this.freeSoil(map, 600).find(
      (s) =>
        isClear(g, map, s.x, s.y) &&
        !g.weeds.at(s.x, s.y) &&
        !g.farm.plotAt(s.x, s.y),
    );
  }

  /**
   * The Artisan Goods bundle: plant a fruit tree early, craft and set down a
   * preserves jar and a bee house, keep them loaded, and pick the fruit.
   */
  private tendArtisan(): void {
    const g = this.g;
    if (ARTISAN_MODE === "off" || this.lateNight) return;
    this.walker.go("farm");
    this.plantOrchard();
    this.weedYoungTrees();
    // Coal for the machines: the furnace trip stops once the Smith's is done, so buy it here.
    const coalNeed = this.machineGaps().reduce(
      (t, id) =>
        t +
        (recipeById(id)?.ingredients.find((i) => i.item === COAL)?.count ?? 0),
      0,
    );
    const coalShort = coalNeed - g.inventory.count(COAL);
    if (
      coalShort > 0 &&
      minesOpen(this.day) &&
      g.money >= COAL_BUY_PRICE * coalShort + SEED_RESERVE &&
      this.walker.goToService("forge", "smith")
    ) {
      buy(g.inventory, g, COAL, coalShort);
      this.walker.go("farm");
    }
    // Craft what is in reach (at a workbench in the house, whose walk is ignored).
    for (const id of this.machineGaps()) {
      const r = recipeById(id);
      if (r && this.canSpare(r)) craft(g, id);
    }
    for (const id of MACHINES_TO_RUN)
      while (g.inventory.count(id) > 0) {
        const spot = this.machineSpot();
        if (
          !spot ||
          !this.act(spot, () =>
            placeMachine(g, maps.get(START.map), spot.x, spot.y, id),
          )
        )
          break;
      }
    for (const m of this.placedOf("preserves-jar")) {
      if (jobDone(g, m)) this.act(m, () => collectMachine(g, m.x, m.y));
      if (m.job) continue;
      const feast = this.preservesShort() > 0;
      const want = this.owes("jam")
        ? "fruit"
        : this.owes("pickles")
          ? "vegetable"
          : undefined;
      // The feast takes either kind, made from whatever no slot is waiting for.
      const stack = want
        ? this.stacks().find((s) => produceOf(splitQuality(s.id).base) === want)
        : feast
          ? this.stacks().find((s) => {
              const base = splitQuality(s.id).base;
              return !!produceOf(base) && s.count > this.owedOf(base);
            })
          : undefined;
      if (stack)
        this.act(m, () => loadMachine(g, m.x, m.y, stack.id, this.random));
    }
    for (const m of this.placedOf("bee-house"))
      if (jobDone(g, m)) this.act(m, () => collectMachine(g, m.x, m.y));
    while (this.unmetOf("candle") > 0 && !craft(g, "candle"));
    this.tendProcessors();
    for (const t of [...g.fruitTrees.each()])
      if (g.fruitTrees.ripe(t.x, t.y))
        this.act(t, () => pickFruit(g, t.x, t.y));
  }

  /** Jars of jam or pickles still to make for the slots that take either. */
  private preservesShort(): number {
    let brewing = 0;
    for (const m of this.placedOf("preserves-jar")) if (m.job) brewing++;
    return Math.max(this.unmetOf("jam") - brewing, 0);
  }

  /** The cheese press, loom, oil maker and dye vat: collect a finished batch, load the next if the hall still wants its goods. */
  private tendProcessors(): void {
    const g = this.g;
    const inputOf = (id: string): string | undefined => {
      const stack = (pick: (base: string) => boolean) =>
        this.stacks().find((s) => pick(splitQuality(s.id).base))?.id;
      if (id === "cheese-press")
        return this.unmetOf("cheese") > this.brewing("cheese")
          ? stack((b) => b === "milk")
          : undefined;
      if (id === "loom")
        return this.unmetOf("cloth") > this.brewing("cloth")
          ? stack((b) => b === "wool")
          : undefined;
      if (id === "oil-maker")
        return this.unmetOf("oil") > this.brewing("oil")
          ? stack((b) => b === "corn")
          : undefined;
      if (id === "dye-vat")
        return this.unmetOf("dye") > this.brewing("dye")
          ? this.stacks().find(
              (s) =>
                DYE_INPUTS[splitQuality(s.id).base] !== undefined &&
                s.count > this.owedOf(splitQuality(s.id).base),
            )?.id
          : undefined;
      return undefined;
    };
    for (const id of ["cheese-press", "loom", "oil-maker", "dye-vat"])
      for (const m of this.placedOf(id)) {
        if (jobDone(g, m)) this.act(m, () => collectMachine(g, m.x, m.y));
        if (m.job) continue;
        const stack = inputOf(id);
        if (stack)
          this.act(m, () => loadMachine(g, m.x, m.y, stack, this.random));
      }
  }

  /** Buy and plant the fruit tree that will bear soonest, for the apple and cherry slots. */
  private plantOrchard(): void {
    const g = this.g;
    if (!this.owes("apple") || !this.owes("cherry")) return;
    const slots = ["apple", "cherry"];
    if ([...g.fruitTrees.each()].some((t) => slots.includes(t.id))) return;
    // The tree that will give fruit first, counted from the day it would mature.
    const ripeDay = (id: string): number => {
      const def = fruitTreeById(id);
      if (!def) return Infinity;
      for (
        let d = this.day + MATURE_DAYS;
        d < this.day + MATURE_DAYS + 112;
        d++
      )
        if (dateOf(d).season === def.season) return d;
      return Infinity;
    };
    const pick = FRUIT_TREES.filter((t) => slots.includes(t.id)).sort(
      (a, b) => ripeDay(a.id) - ripeDay(b.id),
    )[0];
    if (!pick) return;
    const sapling = saplingId(pick.id);
    if (g.inventory.count(sapling) < 1) {
      // A player saves for the tree: seed money is spent only on top of its price.
      if (g.money < pick.saplingPrice + ORCHARD_RESERVE) return;
      if (!this.walker.goToService("general-store", "shop")) return;
      if (!buy(g.inventory, g, sapling)) return;
    }
    const map = maps.get(START.map);
    this.walker.go("farm");
    const door = map.entry("from_house") ?? { x: 0, y: 0 };
    const spots: Spot[] = [];
    for (let y = 0; y < map.height; y++)
      for (let x = 0; x < map.width; x++)
        if (
          map.canPlantTree(x, y) &&
          isClear(g, map, x, y) &&
          !g.farm.plotAt(x, y) &&
          !blocksGrowth(g, x, y) &&
          // Wild trees close in on the far yard and cut it off, so the fruit could not be picked (trace 2026-11-25).
          Math.abs(x - door.x) + Math.abs(y - door.y) <= ORCHARD_REACH
        )
          spots.push({ x, y });
    spots.sort(
      (a, b) =>
        Math.abs(b.x - door.x) +
        Math.abs(b.y - door.y) -
        (Math.abs(a.x - door.x) + Math.abs(a.y - door.y)),
    );
    // The far corner of the yard keeps the orchard clear of the fields.
    for (const s of spots.slice(0, 12))
      if (this.act(s, () => plantFruitTree(g, map, s.x, s.y, sapling))) return;
  }

  // ---- the rest of the hall: needs beyond the hall's own list ----

  /** Goods the bot gathers or holds for its own plans: building materials, dish ingredients, goods for machines. */
  private extra = new Map<string, number>();
  /** Dishes to cook, from the unmet dish slots. */
  private dishList: { dish: string; n: number }[] = [];

  /** Hall wants with no unit in the pack to fill them, the pickiest slots matched first. */
  private unmet(): Want[] {
    const taken = new Map<string, number>();
    const stacks = this.stacks();
    const out: Want[] = [];
    for (const w of pickiestFirst(this.wanted())) {
      const hit = stacks.find(
        (s) => fillsWant(w, s.id) && (taken.get(s.id) ?? 0) < s.count,
      );
      if (hit) taken.set(hit.id, (taken.get(hit.id) ?? 0) + 1);
      else out.push(w);
    }
    return out;
  }

  /** How many unmet slots one good (or a good that fills an any-of slot) still has. */
  private unmetOf(item: string): number {
    return this.unmet().filter(
      (w) => w.item === item || w.anyOf?.includes(item),
    ).length;
  }

  /** Units of a good a machine still has in its job. */
  private brewing(item: string): number {
    let n = 0;
    for (const m of this.g.machines.each())
      if (m.job?.output === item) n += m.job.count;
    return n;
  }

  private woolNeed(): number {
    const g = this.g;
    let need = 0;
    for (const b of g.hall.bundles) {
      if (g.hall.complete(b.id) || !this.listKnown(b.room)) continue;
      for (const i of b.items)
        if (i.id === "wool" || i.id === "cloth")
          need += Math.max(i.count - g.hall.have(b.id, i.id), 0);
    }
    return Math.max(
      need - g.inventory.count("wool") - g.inventory.count("cloth"),
      0,
    );
  }

  private herdState(): HerdState {
    const g = this.g;
    const counts: Partial<Record<Species, number>> = {};
    for (const a of g.animals.animals)
      counts[a.species] = (counts[a.species] ?? 0) + 1;
    const room = (b: "coop" | "barn") =>
      isBuilt(g.animals, b)
        ? capacityOf(b, tierOf(g.animals, b)) - animalsIn(g, b).length
        : 0;
    return {
      money: g.money,
      reserve: HERD_RESERVE + this.sprinklerReserve(),
      coopTier: g.animals.coopBuilt ? g.animals.tier : 0,
      barnTier: g.animals.barnBuilt ? g.animals.barnTier : 0,
      carpenterBusy: !!(
        g.animals.build ||
        g.houseBuild ||
        g.animals.siloDays > 0
      ),
      counts,
      woolNeed: this.woolNeed(),
      coopRoom: room("coop"),
      barnRoom: room("barn"),
      kitchenWanted: this.p.plansWholeHall && g.houseTier < 1,
    };
  }

  /** The step the bot is working towards, whether or not it can pay for it yet. */
  private plannedStep(): HerdStep | undefined {
    return this.p.plansWholeHall
      ? plannedHerdStep(this.herdState(), HERD_PRICES)
      : undefined;
  }

  /** Rebuild `extra` and the dish list. Done at the start of the day and after a change. */
  private refreshPlans(): void {
    const g = this.g;
    this.extra.clear();
    const add = (item: string, n: number) => {
      if (n > 0) this.extra.set(item, (this.extra.get(item) ?? 0) + n);
    };
    const step = this.plannedStep();
    if (step && step.kind !== "buy") {
      const tier = (b: "coop" | "barn") => tierOf(g.animals, b) + 1;
      const cost =
        step.kind === "build"
          ? step.building === "coop"
            ? COOP_COST
            : BARN_COST
          : step.kind === "upgrade"
            ? (step.building === "coop" ? COOP_UPGRADES : BARN_UPGRADES)[
                tier(step.building)
              ]
            : HOUSE_UPGRADES[0];
      if (cost) {
        add("wood", cost.wood);
        if ("stone" in cost) add("stone", cost.stone);
      }
    }
    this.dishList = this.planDishes();
    for (const { dish, n } of this.dishList)
      for (const i of dishById(dish)?.ingredients ?? [])
        add(i.item, i.count * n);
    // Goods the machines turn into what the hall wants.
    add("milk", this.unmetOf("cheese") - this.brewing("cheese"));
    add("wool", this.unmetOf("cloth") - this.brewing("cloth"));
    add("corn", this.unmetOf("oil") - this.brewing("oil"));
    add("wax", this.unmetOf("candle"));
    add("fiber", this.unmetOf("candle"));
  }

  /** How hard the first known dish of a slot is to cook now: kinds of ingredient the pack lacks, then units. Slots with no known dish sort last. */
  private dishEase(w: Want): number {
    const dish = (w.anyOf ?? [w.item])
      .map((id) => dishById(id))
      .find((d) => !!d && dishKnown(this.g, d));
    if (!dish) return 1e6;
    // A dish wanting a good the bot seldom or never presses goes behind the ones it can cook from the farm
    // (trace 2026-12-30, note 155: cheese melt and mayo slaw crowded the omelette out of the Cook's).
    const pressed = dish.ingredients.some(
      (i) =>
        (i.item === "cheese" || i.item === "mayonnaise") &&
        this.g.inventory.count(i.item) < i.count,
    );
    return (
      (pressed ? 1000 : 0) +
      dishEaseOf(dish.ingredients, (id) => this.g.inventory.count(id))
    );
  }

  /** The dishes to cook for the unmet dish slots, as dish id and how many. */
  private planDishes(): { dish: string; n: number }[] {
    const g = this.g;
    if (!this.p.plansWholeHall) return [];
    const out = new Map<string, number>();
    const unmet = this.unmet();
    for (const b of g.hall.bundles) {
      if (g.hall.complete(b.id)) continue;
      let slotsLeft = b.required - g.hall.handedIn(b.id).length;
      const seen = new Set<string>();
      const mine = unmet.filter((u) => u.bundle === b.id);
      // The slots go to the dishes easiest to cook now (trace 2026-11-29: a pie that wants a press crowded out the custard).
      mine.sort((a, c) => this.dishEase(a) - this.dishEase(c));
      for (const w of mine) {
        const known = (w.anyOf ?? [w.item])
          .filter((id) => {
            const d = dishById(id);
            return !!d && dishKnown(g, d);
          })
          .sort(
            (a, c) =>
              (MEAL_ORDER.indexOf(a) + 1 || 99) -
              (MEAL_ORDER.indexOf(c) + 1 || 99),
          );
        const pick = known[0];
        if (!pick) continue;
        if (!seen.has(w.item)) {
          if (slotsLeft <= 0) break;
          seen.add(w.item);
          slotsLeft--;
        }
        out.set(pick, (out.get(pick) ?? 0) + 1);
      }
    }
    return [...out].map(([dish, n]) => ({ dish, n }));
  }

  /** The wants the bot holds back from the bin for its own plans, one entry a unit. */
  private extraWants(): Want[] {
    const out: Want[] = [];
    for (const [item, n] of this.extra)
      for (let i = 0; i < n; i++)
        out.push({ bundle: "plan", item, room: "", min: "normal" });
    return out;
  }

  // ---- animals ----

  /** Feed, pet and collect from each building that has animals in it, buying hay if the silo and pack are short. */
  private tendAnimals(): void {
    const g = this.g;
    if (this.lateNight) return;
    const buildings = (["coop", "barn"] as const).filter(
      (b) => isBuilt(g.animals, b) && animalsIn(g, b).length > 0,
    );
    if (buildings.length === 0) return;
    // Open each building's gate once and leave it open: the animals graze on dry days and walk home at dusk.
    for (const b of buildings) {
      if (g.animals.gates[b]) continue;
      if (!this.walker.goToService(b, "bench-0")) continue;
      toggleGate(g, b);
      this.walker.spend(15);
    }
    const unfed = g.animals.animals.filter((a) => !a.fed && !a.outside).length;
    const stock = g.animals.hay + g.inventory.count(HAY);
    // Hay is bought for four days at a time, so the walk to the sawmill is not made daily.
    if (stock < unfed && g.money > 100) {
      if (this.walker.goToService("sawmill", "carpenter")) {
        buyHay(g, unfed * 4 - stock);
        depositHay(g);
        this.walker.go("farm");
      }
    }
    for (const b of buildings) {
      if (!this.walker.goToService(b, "bench-0")) continue;
      feedAll(g, b);
      const herd = animalsIn(g, b);
      for (const a of herd) {
        if (this.random() < this.petChance()) pet(g, a.id);
        if (a.product !== undefined || a.bonus !== undefined)
          collectAnimal(g, a.id);
      }
      this.walker.spend(TIME.action * (1 + herd.length * 2));
    }
    this.walker.go("farm");
  }

  private petChance(): number {
    return this.p.keepsForHall ? 1 : 0.5;
  }

  /** Carry out the next step of the herd ladder if the money and materials are there. */
  private buyHerd(): void {
    const g = this.g;
    if (!this.p.plansWholeHall || this.lateNight) return;
    const step = nextHerdStep(this.herdState(), HERD_PRICES);
    if (!step) return;
    let done = false;
    if (step.kind === "build") {
      if (buildingProblem(g, step.building) === undefined) {
        if (!this.walker.goToService("sawmill", "carpenter")) return;
        done = orderBuilding(g, step.building);
      }
    } else if (step.kind === "upgrade") {
      if (upgradeProblem(g, step.building) === undefined) {
        if (!this.walker.goToService("sawmill", "carpenter")) return;
        done = orderBuildingUpgrade(g, step.building);
      }
    } else if (step.kind === "kitchen") {
      if (houseOrderProblem(g) === undefined) {
        if (!this.walker.goToService("sawmill", "carpenter")) return;
        done = houseOrderUpgrade(g);
      }
    } else if (animalProblem(g, step.species) === undefined) {
      if (!this.walker.goToService("forest-farmstead", "keeper")) return;
      done = buyAnimal(g, step.species, "") !== undefined;
    }
    this.walker.go("farm");
    if (done) this.refreshPlans();
  }

  // ---- fishing, pots ----

  /** Wanted fish that bite only at dawn. They need the first hours of the day, before the farm chores (trace 2026-11-25: the silverthread was never reachable). */
  private dawnNeeds(): Set<string> {
    const out = new Set<string>();
    for (const id of this.fishNeeds())
      if (FISH.find((f) => f.id === id)?.time === "dawn") out.add(id);
    return out;
  }

  private fishNeeds(): Set<string> {
    const out = new Set<string>();
    for (const w of this.unmet())
      for (const id of w.anyOf ?? [w.item]) if (FISH_IDS.has(id)) out.add(id);
    return out;
  }

  /** The best rod in the pack. */
  private rodInHand(): string | undefined {
    return [...RODS].reverse().find((r) => this.g.inventory.count(r.id) > 0)
      ?.id;
  }

  /** Buy the best rod the purse allows and a stack of bait, at the fisher on the delta. */
  private stockTackle(): void {
    const g = this.g;
    const held = this.rodInHand();
    const best = [...RODS]
      .reverse()
      .find((r) => r.price <= Math.max(60, g.money * 0.3) || r.price <= 50);
    const wantRod =
      best && (!held || RODS.indexOf(best) > RODS.indexOf(rodById(held)!));
    const rod = rodById(held);
    const needBait =
      (rod?.bait ?? best?.bait) === true &&
      g.inventory.count("plain-bait") < 10 &&
      !g.tackle.rig(held ?? best?.id ?? "").bait;
    const needPots =
      this.potsWanted() > g.inventory.count(POT_ITEM) + this.placedPots() &&
      g.money > 300 + POT_PRICE;
    // Pots eat a bait a night each.
    const needPotBait =
      this.potsWanted() > 0 && g.inventory.count("plain-bait") < 12;
    if (!wantRod && !needBait && !needPots && !needPotBait) return;
    if (!this.walker.goToService("fisher-hut", "fisher")) return;
    if (wantRod && best) buy(g.inventory, g, best.id);
    if (needBait || g.inventory.count("plain-bait") < 12)
      buy(g.inventory, g, "plain-bait", 40);
    if (needPots) {
      const n =
        this.potsWanted() - g.inventory.count(POT_ITEM) - this.placedPots();
      // As many as the purse allows, so a poor start still sets some.
      const afford = Math.floor((g.money - 300) / POT_PRICE);
      if (Math.min(n, afford) > 0)
        buy(g.inventory, g, POT_ITEM, Math.min(n, afford));
    }
    this.walker.go("farm");
  }

  /** The kinds of pot water that still hold a shellfish the hall wants. */
  private potKindsWanted(): Set<PotKind> {
    const kinds = new Set<PotKind>();
    for (const s of SHELLFISH) if (this.unmetOf(s.id) > 0) kinds.add(s.water);
    return kinds;
  }

  private potsWanted(): number {
    return potsFor(this.potKindsWanted());
  }

  private placedPots(): number {
    return this.g.pots.count;
  }

  /** Water tiles of one kind with dry land beside them, where a player can stand to cast or set a pot. */
  private shore(kind: string): Spot[] {
    const map = this.walker.map;
    const out: Spot[] = [];
    for (let y = 0; y < map.height; y++)
      for (let x = 0; x < map.width; x++) {
        if (map.waterKindAt(x, y) !== kind) continue;
        if (
          [
            [1, 0],
            [-1, 0],
            [0, 1],
            [0, -1],
          ].some(([dx, dy]) => {
            const nx = x + dx!;
            const ny = y + dy!;
            return !map.isWater(nx, ny) && !map.isBlocked(nx, ny);
          })
        )
          out.push({ x, y });
      }
    return out;
  }

  private nearestShore(kind: string): Spot | undefined {
    const tiles = this.shore(kind);
    if (tiles.length === 0) return undefined;
    const costs = this.walker.costsNextTo(tiles);
    const best = Math.min(...costs);
    return best < Infinity ? tiles[costs.indexOf(best)] : undefined;
  }

  /** One or two outings a day when a fish is wanted: pick the water and hour, wait for it, cast. */
  private fishTrips(dawn = false): void {
    const g = this.g;
    if (this.random() >= this.p.fishChance) return;
    const trips = dawn ? 1 : Math.ceil(this.p.fishChance * 2);
    for (let trip = 0; trip < trips; trip++) {
      const needs = dawn ? this.dawnNeeds() : this.fishNeeds();
      if (needs.size === 0 || this.lateNight) return;
      const { season } = dateOf(this.day);
      const plan = bestCast(
        needs,
        season,
        isRaining(g.weather),
        this.minutes,
        BED_TIME - 90,
      );
      if (!plan) return;
      this.stockTackle();
      // A full pack loses the catch: empty it into the bin before setting out.
      if (g.inventory.size - this.stacks().length < FREE_FOR_FISH)
        this.shipSurplus();
      const rodId = this.rodInHand();
      if (!rodId) return;
      const rod = rodById(rodId)!;
      if (rod.bait && g.inventory.count("plain-bait") > 0)
        equipBait(g.tackle, g.inventory, rod, "plain-bait");
      const mapId = WATER_MAPS[plan.water] as string;
      const spot = this.walker.tryEnter(mapId)
        ? this.nearestShore(plan.water)
        : undefined;
      if (!spot || !this.walker.goNextTo(spot)) {
        this.walker.tryEnter("farm");
        return;
      }
      if (plan.at > this.minutes) this.walker.spend(plan.at - this.minutes);
      let casts = 0;
      while (casts < this.p.fishCasts && !this.lateNight) {
        // The hour may have moved the fish on: stop when nothing wanted can bite here.
        if (casts % 3 === 0 && this.fishNeeds().size === 0) break;
        // The dawn trip ends when the dawn does (a dawn fish bites only before 8 am).
        if (dawn && this.minutes >= DAWN_END) break;
        if (!this.cast(plan.water, rodId)) break;
        casts++;
      }
      this.pickUp(this.walker.pos);
      if (this.potsWanted() > 0) this.tendPotsHere();
      this.walker.go("farm");
    }
  }

  /** One cast: bite, then the bar if it is a fish. False when the player is too tired to go on. */
  private cast(water: Water, rodId: string): boolean {
    const g = this.g;
    const rod = rodById(rodId)!;
    const cost = castEnergy(g.skills.level("fishing"));
    if (g.day.energy.current - cost <= ENERGY_FLOOR + 30) return false;
    const tutorial = g.fishing.total === 0;
    const fx = g.tackle.effects(rodId, water === "sea");
    const b = bite(
      water,
      {
        season: dateOf(this.day).season,
        minutes: this.minutes,
        raining: isRaining(g.weather),
        ...legendGates(g, rodId),
      },
      this.random,
      tutorial,
      fx,
    );
    g.day.act(cost, 0);
    this.walker.spend(CAST_MINUTES);
    g.tackle.spend(rodId, water === "sea");
    const at = this.walker.pos;
    // A bite is sometimes missed in the hook window.
    if (b.kind === "none" || this.random() < this.p.fumble * 0.15) return true;
    if (b.kind === "lobster") landLobster(g, at, this.p.castShare, this.random);
    else if (b.kind === "trash") landTrash(g, at, b.item);
    else if (b.kind === "find") landFind(g, at, b.item);
    else {
      this.bites[b.fish.id] = (this.bites[b.fish.id] ?? 0) + 1;
      const setup = {
        behaviour: b.fish.behaviour,
        difficulty: b.fish.difficulty,
        width: barWidth(rod, 0, fx.bar),
        assist: 0 as const,
        tutorial,
      };
      const r = tutorial
        ? { landed: true, perfect: false }
        : playFight(
            setup,
            { reaction: this.p.reaction, fumble: this.p.fumble },
            this.random,
          );
      if (r.landed) {
        this.landedFish[b.fish.id] = (this.landedFish[b.fish.id] ?? 0) + 1;
        landFish(g, b.fish as FishDef, {
          perfect: r.perfect,
          distance: this.p.castShare,
          random: this.random,
          at,
        });
      }
    }
    this.pickUp(at);
    return true;
  }

  /** The farm pond pots are tended each day; the pots on the river and the lakes every few days (`potRounds`). */
  private tendPots(): void {
    if (this.lateNight || this.potsWanted() === 0) return;
    // Pots and their bait are bought at the fisher's hut, even on a day with no cast (trace 2026-11-29: runs that never fished never set a pot).
    this.stockTackle();
    this.walker.go("farm");
    this.tendPotsHere();
    if (this.daysPlayed % POT_ROUND_DAYS === 0) this.potRounds();
  }

  /** A round of the far waters: the delta (river, marsh lake, sea), the Forest lake, the Mountain lake. Each map is entered once. */
  private potRounds(): void {
    const sites = potSitesFor(this.potKindsWanted()).filter(
      (s) => s.map !== "farm",
    );
    for (const mapId of new Set(sites.map((s) => s.map))) {
      if (this.lateNight) break;
      if (!this.walker.tryEnter(mapId)) continue;
      this.tendPotsHere();
    }
    this.walker.go("farm");
  }

  /** Pots on the map the bot stands on: place the ones in the pack, collect, bait. */
  private tendPotsHere(): void {
    const g = this.g;
    const mapId = this.walker.mapId;
    const map = this.walker.map;
    const sites = potSitesFor(this.potKindsWanted()).filter(
      (s) => s.map === mapId,
    );
    for (const site of sites) {
      // Nothing to place: skip the shore search, which walks every shore tile.
      if (g.inventory.count(POT_ITEM) < 1) break;
      const standing = [...g.pots.each(mapId)].filter(
        (p) => map.waterKindAt(p.x, p.y) === site.water,
      ).length;
      let left = site.count - standing;
      if (left <= 0) continue;
      // The nearest shore tiles first, so the walk stays short.
      const shore = this.shore(site.water);
      const costs = this.walker.costsNextTo(shore);
      const order = shore
        .map((spot, i) => ({ spot, cost: costs[i] as number }))
        .filter((e) => e.cost < Infinity)
        .sort((a, b) => a.cost - b.cost)
        .slice(0, 30);
      for (const { spot } of order) {
        if (left <= 0 || g.inventory.count(POT_ITEM) < 1) break;
        if (g.pots.get(mapId, spot.x, spot.y)) continue;
        if (this.act(spot, () => placePot(g, map, mapId, spot.x, spot.y)))
          left--;
      }
    }
    for (const p of [...g.pots.each(mapId)]) {
      if (this.lateNight) return;
      if (p.catch)
        this.act(p, () => collectPot(g, mapId, p.x, p.y, this.random));
      if (!p.catch && !p.bait && g.inventory.count("plain-bait") > 0)
        this.act(p, () => baitPot(g, mapId, p.x, p.y, "plain-bait"));
    }
  }

  // ---- the forest, mail, friends, the carpenter's stock ----

  /** A trip to the Forest for goods that grow or lie there: forage, digging spots, wood. */
  private forestTrip(): void {
    const g = this.g;
    if (this.lateNight || this.random() >= this.p.forestChance) return;
    const unmet = this.unmet();
    const forageIds = new Set(FORAGE.map((f) => f.id));
    const digIds = new Set(ARTIFACTS.map((a) => a.id));
    const wantsForage = unmet.some((w) =>
      (w.anyOf ?? [w.item]).some((id) => forageIds.has(id)),
    );
    const wantsDig = unmet.some((w) =>
      (w.anyOf ?? [w.item]).some((id) => digIds.has(id)),
    );
    const wantsWood = this.shortOf("wood") > 0;
    if (!wantsForage && !wantsDig && !wantsWood) return;
    if (!this.walker.tryEnter("forest")) return;
    if (wantsForage) {
      const spots = this.walker.map.forageSpots.filter((s) =>
        g.forage.itemAt(s.x, s.y),
      );
      this.nearestFirst(spots, (s) =>
        this.act(s, () => forage(g, s.x, s.y, this.random)),
      );
    }
    if (wantsDig)
      for (const t of [...g.spots.each()])
        this.act(t, () => digSpot(g, "forest", t.x, t.y, this.random));
    if (wantsWood) this.logHere();
    this.walker.go("farm");
  }

  /** Keep the pack roomy: drop the rods a better one has replaced, and buy the next backpack when the purse allows. */
  private packManage(): void {
    const g = this.g;
    const held = this.rodInHand();
    if (held)
      for (const r of RODS)
        if (r.id !== held && g.inventory.count(r.id) > 0)
          g.inventory.remove(r.id, g.inventory.count(r.id));
    // Rewards the plan never uses take a slot each: a player bins them.
    for (const id of UNUSED_REWARDS)
      if (g.inventory.count(id) > 0)
        g.inventory.remove(id, g.inventory.count(id));
    // Seeds the plan has no use for take a slot each: a player bins them.
    const planned = new Set(this.cropPlan().map((c) => seedId(c)));
    for (const sl of this.stacks()) {
      const base = splitQuality(sl.id).base;
      if (base.endsWith("-seed") && !planned.has(base))
        g.inventory.remove(sl.id, sl.count);
    }
    const next = nextBackpack(g.inventory);
    if (next && g.money >= next.cost + PACK_RESERVE && !this.lateNight) {
      if (this.walker.goToService("general-store", "shop"))
        upgradeBackpack(g.inventory, g);
      this.walker.go("farm");
    }
  }

  /** Open the mailbox when the flag is up: a letter may bring a recipe. */
  private readMail(): void {
    const g = this.g;
    if (!g.mail.flagUp || this.lateNight) return;
    if (!this.walker.goToService("farm", "mailbox")) return;
    for (const e of [...g.mail.pending()]) openLetter(g, e.id);
  }

  /** Call on the innkeeper: a talk a day and a liked gift now and then, for the Cook's recipe she sends at five hearts. */
  private socialize(): void {
    const g = this.g;
    if (!this.p.plansWholeHall || this.lateNight) return;
    if (!this.dueFor(this.p.socialEvery)) return;
    if (g.hall.complete("cooks") || this.cookDishesKnown() >= 3) return;
    const friends = FRIENDS.filter((f) => g.friendship.hearts(f) < 5);
    if (friends.length === 0) return;
    if (!this.walker.goToService("inn", "counter")) return;
    for (const friend of friends) {
      g.friendship.talk(friend, this.day);
      if (!g.friendship.canGift(friend, this.day)) continue;
      const taste = { love: 2, like: 1 } as Record<string, number>;
      let best: { id: string; rank: number } | undefined;
      for (const s of this.stacks()) {
        const base = splitQuality(s.id).base;
        if (s.count <= this.owedOf(base) || base.endsWith("-seed")) continue;
        const rank = taste[tasteOf(friend, base)] ?? 0;
        if (rank > 0 && (!best || rank > best.rank)) best = { id: s.id, rank };
      }
      if (best && g.friendship.gift(friend, best.id, this.day).ok)
        g.inventory.remove(best.id);
    }
    this.walker.go("farm");
  }

  private cookDishesKnown(): number {
    const g = this.g;
    const cooks = g.hall.bundles.find((b) => b.id === "cooks");
    return (cooks?.items ?? []).filter((i) => {
      const d = dishById(i.id);
      return !!d && dishKnown(g, d);
    }).length;
  }

  /** Cook what the dish list wants, at the stove, if the kitchen is built and the ingredients are in the pack. */
  private cookFor(): void {
    const g = this.g;
    if (this.lateNight || !kitchenOpen(g) || this.dishList.length === 0) return;
    const doable = this.dishList.filter(({ dish }) => {
      const d = dishById(dish);
      return !!d && canCook(g, d);
    });
    if (doable.length === 0) return;
    if (!this.walker.goToService("house", "stove")) return;
    for (const { dish, n } of this.dishList) {
      const d = dishById(dish);
      for (let i = 0; d && i < n && canCook(g, d); i++)
        if (cook(g, dish) === undefined) this.walker.spend(TIME.action);
    }
    this.walker.go("farm");
    this.refreshPlans();
  }

  /** Standing lamps are always sold at the general store's furniture corner; hay for the Fodder bundle is bought once the grain and roots are in hand. */
  private carpenterErrands(): void {
    const g = this.g;
    if (!this.p.plansWholeHall || this.lateNight) return;
    const lampsShort = this.shortOf("oil-lamp");
    const hayShort = this.shortOf("hay");
    if (
      lampsShort > 0 &&
      g.money > 1000 &&
      this.walker.goToService("general-store", "furn-stand")
    ) {
      for (let n = 0; n < lampsShort; n++)
        if (!buyFurniture(g, "oil-lamp")) break;
      this.walker.go("farm");
    }
    const fodderReady =
      hayShort > 0 &&
      g.money > hayShort * 50 + 500 &&
      this.unmet().every((w) => w.bundle !== "fodder" || w.item === "hay");
    if (!fodderReady) return;
    if (!this.walker.goToService("sawmill", "carpenter")) return;
    buyHay(g, hayShort);
    this.walker.go("farm");
  }

  // ---- planting and the shop ----

  /** Crops worth putting in the ground today, most needed first. */
  private cropPlan(): string[] {
    const { season, dayOfSeason } = dateOf(this.day);
    // One night of margin: a crop must be ripe a day before the season turns (growDays < days left).
    const left = DAYS_PER_SEASON - dayOfSeason - 1;
    const inGround = new Map<string, number>();
    for (const { plot } of this.plots())
      if (plot.crop)
        inGround.set(plot.crop.id, (inGround.get(plot.crop.id) ?? 0) + 1);
    const plan: string[] = [];
    const fits = (id: string) => {
      const def = cropById(id);
      return !!def && def.seasons.includes(season) && def.growDays <= left;
    };
    // A slot that takes any of several crops is grown as the first that fits the season.
    const wants: Want[] = [];
    for (const w of [...this.wanted(), ...this.extraWants()]) {
      if (!w.anyOf) wants.push(w);
      else {
        const crop = cropFromList(w.anyOf, season, left);
        if (crop) wants.push({ ...w, item: crop, anyOf: undefined });
      }
    }
    for (const def of CROPS) {
      if (!fits(def.id)) continue;
      const mine = wants.filter((w) => w.item === def.id);
      // A silver-only slot needs several plants for each unit.
      const share = silverShare(this.g.skills.level("farming"));
      const weight = (m: Quality) => (m === "normal" ? 1 : 1 / share);
      const owed = mine.reduce((n, w) => n + weight(w.min), 0);
      const held = this.stacks()
        .filter((s) => splitQuality(s.id).base === def.id)
        .reduce(
          (n, s) =>
            n +
            s.count *
              Math.max(
                0,
                ...mine
                  .filter(
                    (w) =>
                      QUALITIES.indexOf(splitQuality(s.id).quality) >=
                      QUALITIES.indexOf(w.min),
                  )
                  .map((w) => weight(w.min)),
              ),
          0,
        );
      const have = (inGround.get(def.id) ?? 0) + held;
      const want =
        mine.length > 0
          ? Math.max(this.p.cropsPerBundleCrop, Math.ceil(owed))
          : 0;
      for (let i = have; i < want; i++) plan.push(def.id);
    }
    // Jam needs a fruit. Forage may give one, but plant a fruit crop if none is in hand or growing.
    if (this.owes("jam") && this.p.keepsForHall) {
      const hasFruit =
        this.stacks().some(
          (s) => produceOf(splitQuality(s.id).base) === "fruit",
        ) ||
        [...inGround.keys()].some((id) => cropById(id)?.produce === "fruit");
      const fruitCrop = CROPS.find((c) => c.produce === "fruit" && fits(c.id));
      if (!hasFruit && fruitCrop) plan.push(fruitCrop.id);
    }
    // Spare plots go to the persona's cash crop, and more of the best paying one while saving for the herd.
    const targets = new Map<string, number>();
    const cash = this.p.cashCrop;
    if (cash && fits(cash)) targets.set(cash, this.p.cashPlots);
    if (this.p.savingPlots > 0 && this.plannedStep()) {
      const stock = new Set(seedStock(season, this.day));
      const best = cashCropFor(season, left, (seed) => stock.has(seed));
      if (best)
        targets.set(best, (targets.get(best) ?? 0) + this.p.savingPlots);
    }
    for (const [crop, target] of targets)
      for (let i = inGround.get(crop) ?? 0; i < target; i++) plan.push(crop);
    return plan;
  }

  private plantWanted(): void {
    if (this.lateNight) return;
    const plan = this.cropPlan();
    if (plan.length === 0) return;
    // Seeds missing from the bag mean a trip to the shop first.
    const short = plan.some(
      (id, i) =>
        this.g.inventory.count(seedId(id)) <
        plan.slice(0, i + 1).filter((x) => x === id).length,
    );
    if (short && this.canAffordSeed(plan)) this.visitShop(plan);
    const map = maps.get(START.map);
    const free = this.freeSoil(map, plan.length);
    for (const [i, crop] of plan.entries()) {
      const spot = free[i];
      if (!spot || this.lateNight) break;
      if (this.g.inventory.count(seedId(crop)) < 1) continue;
      this.walker.go("farm");
      if (this.g.weeds.at(spot.x, spot.y))
        this.act(spot, () =>
          clearWeed(this.g, spot.x, spot.y, "hoe", this.random),
        );
      // A twig goes the same way, one swing of the hoe for a wood (`clearTwig`).
      if (this.g.twigs.at(spot.x, spot.y))
        this.act(spot, () => clearTwig(this.g, spot.x, spot.y, "hoe", map));
      if (!this.g.farm.plotAt(spot.x, spot.y)?.tilled)
        this.act(spot, () => till(this.g, spot.x, spot.y, this.random));
      this.act(spot, () => plant(this.g, spot.x, spot.y, seedId(crop)));
    }
  }

  /** True when a young fruit tree stands within a tile: a crop, sprinkler or machine there would stop its growth (`blocksGrowth`). */
  private nearYoungTree(x: number, y: number): boolean {
    for (const t of this.g.fruitTrees.each())
      if (
        t.age < MATURE_DAYS &&
        Math.abs(t.x - x) <= 1 &&
        Math.abs(t.y - y) <= 1
      )
        return true;
    return false;
  }

  /** Clear the weeds and wild saplings around a young fruit tree, so it keeps growing. */
  private weedYoungTrees(): void {
    const g = this.g;
    for (const t of [...g.fruitTrees.each()]) {
      if (t.age >= MATURE_DAYS) continue;
      for (let dy = -1; dy <= 1; dy++)
        for (let dx = -1; dx <= 1; dx++) {
          const s = { x: t.x + dx, y: t.y + dy };
          if (g.weeds.at(s.x, s.y) && !this.lateNight)
            this.act(s, () => clearWeed(g, s.x, s.y, "hoe", this.random));
          // A wild tree that seeded beside it stops it too: chop it down, a few swings if need be.
          for (let n = 0; n < 8 && g.trees.at(s.x, s.y) && !this.lateNight; n++)
            this.act(s, () => chop(g, s.x, s.y, this.random));
        }
    }
  }

  /** The nearest open soil to the house door, as a player would lay out a field. */
  private freeSoil(map: ReturnType<typeof maps.get>, n: number): Spot[] {
    const door = map.entry("from_house") ?? { x: 0, y: 0 };
    const out: Spot[] = [];
    for (let y = 0; y < map.height; y++)
      for (let x = 0; x < map.width; x++) {
        if (!map.isTillable(x, y) || this.g.trees.at(x, y)) continue;
        // A weed or twig on the tile is cleared before planting (`plantWanted`), so it only costs a swing.
        if (this.g.farm.plotAt(x, y)?.crop || this.g.sprinklers.at(x, y))
          continue;
        if (this.nearYoungTree(x, y)) continue;
        out.push({ x, y });
      }
    // Soil a sprinkler waters comes first, so crops go where the water reaches.
    const covered = this.coveredTiles();
    const near = (s: Spot) =>
      Math.abs(s.x - door.x) +
      Math.abs(s.y - door.y) -
      (covered.has(`${s.x},${s.y}`) ? 1000 : 0);
    out.sort((a, b) => near(a) - near(b));
    return out.slice(0, n);
  }

  /**
   * A player does not walk to Hearthwell with empty pockets (note 77): skip the
   * trip when no seed the plan is short of can be paid for.
   */
  private canAffordSeed(plan: string[]): boolean {
    const price = (id: string) => itemById(seedId(id))?.buyPrice ?? Infinity;
    const shortOf = plan.filter(
      (id, i) =>
        this.g.inventory.count(seedId(id)) <
        plan.slice(0, i + 1).filter((x) => x === id).length,
    );
    return shortOf.some((id) => this.g.money >= price(id));
  }

  /** Walk to the shop and buy seeds for the plan; keep a cash reserve. */
  private visitShop(plan: string[] = this.cropPlan()): void {
    if (this.lateNight) return;
    if (plan.length === 0 && this.g.bin.isEmpty) return;
    if (!this.walker.goToService("general-store", "shop")) return;
    const stock = new Set(seedStock(dateOf(this.day).season, this.day));
    for (const crop of plan) {
      const seed = seedId(crop);
      if (!stock.has(seed)) continue;
      if (this.g.inventory.count(seed) >= plan.filter((c) => c === crop).length)
        continue;
      // A queued sprinkler's ore money is not spent on seeds.
      if (
        this.g.money - (itemById(seed)?.buyPrice ?? 0) <
        this.sprinklerReserve()
      )
        continue;
      buy(this.g.inventory, this.g, seed);
    }
  }

  // ---- selling ----

  /** Ship everything the hall does not still want, at the bin by the house. */
  private shipSurplus(): void {
    if (this.lateNight) return;
    const keep: Want[] = this.p.keepsForHall
      ? [...this.wanted(), ...this.craftWants(), ...this.extraWants()]
      : [];
    const reserve = this.produceReserve();
    const lines: { id: string; n: number }[] = [];
    for (const s of this.stacks()) {
      const { base, quality } = splitQuality(s.id);
      const def = itemById(base);
      if (!def || base.endsWith("-seed") || QUALITIES.indexOf(quality) < 0)
        continue;
      // Ore and coal wait for the furnace while bars are owed, but only so much:
      // mining for stone piles them up until the pack has no free slot.
      if (
        (!this.g.hall.complete("smiths") || this.barsOwed().length > 0) &&
        (base === COAL || ORES.some((o) => o.id === base))
      ) {
        const spare = this.g.inventory.count(s.id) - ORE_KEPT;
        if (spare > 0) lines.push({ id: s.id, n: Math.min(spare, s.count) });
        continue;
      }
      // A machine in the pack waits to be put down, and the fishing gear is kept.
      if (HOLD.has(base)) continue;
      // Hold one unit for each open slot this stack could fill.
      let held = 0;
      for (let u = 0; u < s.count; u++) {
        const at = keep.findIndex((w) => fillsWant(w, s.id));
        if (at < 0) break;
        keep.splice(at, 1);
        held++;
      }
      // One fruit and one vegetable wait for the preserves jar.
      const kind = produceOf(base);
      const keepBack = kind && this.p.keepsForHall ? reserve[kind] : 0;
      if (kind && keepBack > 0 && s.count - held > 0) {
        reserve[kind] = keepBack - 1;
        held++;
      }
      const n = s.count - held;
      if (n > 0) lines.push({ id: s.id, n });
    }
    if (lines.length === 0) return;
    if (!this.walker.goToService("farm", "bin")) return;
    for (const l of lines)
      this.g.bin.ship(
        this.g.inventory,
        l.id,
        l.n,
        sellMultiplier(this.g.skills, l.id),
      );
  }
}
