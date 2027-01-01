import { itemWords } from "./itemwords";
import {
  chop,
  clearSeedling,
  clearTwig,
  clearWeed,
  fertilize,
  forage,
  harvest,
  pickUpSprinkler,
  placeSprinkler,
  plant,
  plantFruitTree,
  plantTeaBush,
  pickTeaLeaves,
  pickFruit,
  plantTree,
  shake,
  gatherMoss,
  till,
  water,
  type Outcome,
} from "./actions";
import { TREE_SEED_IDS } from "./mahogany";
import { cutGrass } from "./grass";
import { mine } from "./mining";
import { rngOf } from "./rng";
import { digMineDirt, digSpot } from "./artifacts";
import { areaOf } from "./areas";
import { chopLog, logCleared } from "./logs";
import type { FarmMap } from "./map";
import type { GameState } from "./save";
import { GRASS_STARTER, HARDWOOD, MAKE_ROOM, cropOfSeed } from "./items";
import { grassFree } from "./sleep";
import { MIXED_SEED } from "./weeds";
import { fertilizerById } from "./fertilizer";
import { treeOfSapling } from "./fruittrees";
import { TEA_SAPLING } from "./teabush";
import { sprinklerById } from "./sprinklers";
import { storeOf } from "./mapstore";
import {
  collectTap,
  liftTapper,
  placeTapper,
  tapReady,
  isTapperItem,
} from "./tapper";
import { handOnMachine, loadMachine, placeMachine } from "./machines";
import { machineById } from "./processing";
import { isLiftTool, type Held } from "./toolbar";
import { fillCan, spendCanWater } from "./canwater";
import { toolAway } from "./upgrades";
import {
  GARDEN_POT,
  actOnPot,
  digOutOfPot,
  fertilizePot,
  pickUpGardenPot,
  placeGardenPot,
  plantInPot,
  potAt,
  potInUse,
  waterPot,
} from "./gardenpot";

import { bowlTile, fillBowl } from "./pet";
import type { Farm } from "./farm";
import type { FruitTrees } from "./fruittrees";
import type { TeaBushes } from "./teabush";
import { potLook } from "./gardenpot";
import { jobDone } from "./machines";
import { goodOfTree } from "./tapper";
import { MATURE_STAGE } from "./trees";

const fail = (reason: string): Outcome => ({ ok: false, reason });

/**
 * The scythe: one hit, no energy, on a weed or a grass tile. Never harms a crop,
 * tree, rock or placed object. Grass lives on the home farm only.
 */
function useScythe(g: GameState, map: FarmMap, x: number, y: number): Outcome {
  if (map.indoors || (!map.hasSoil && !map.wild)) return fail("nothing to cut");
  if (g.weeds.at(x, y)) return clearWeed(g, x, y, "scythe", rngOf(g), map);
  if (map.hasSoil && areaOf(g) === undefined && g.grass.at(x, y))
    return cutGrass(g, x, y);
  return fail("nothing to cut");
}

const IDLE = new Set([
  "nothing held",
  "nothing to do here",
  "nothing to water",
  "already watered",
  "not dug",
  "already tilled",
  "already planted",
  "cannot dig here",
  "cannot plant here",
  "nothing to fertilize",
  "nothing to chop",
  "not for wood",
  "woods too thick",
  "nothing to mine",
  "nothing to cut",
  "no grass",
  "no weed",
]);

/** True for an answer about the ground only: what is held has no use there, and might have one elsewhere. */
export const isIdleUse = (reason: string): boolean => IDLE.has(reason);

/**
 * Use what the player holds on one tile. The hoe digs soil, the can waters,
 * seeds plant, and the hand tool picks forage or harvests. Any other item does
 * nothing here: picking, shaking and harvesting belong to `act`.
 *
 * The axe fells trees, a tree seed plants one, and the hand tool shakes a loose
 * seed from a mature tree.
 *
 * Plots, forage and trees are not stored per map yet, so they only work on a map
 * with soil. Anywhere else the tools do nothing.
 */
export function useHeld(
  g: GameState,
  map: FarmMap,
  held: Held,
  x: number,
  y: number,
  /** The mine floor the player is on, if in the mine. */
  floor?: number,
): Outcome {
  if (held.kind === "empty") return fail("nothing held");
  if (held.kind === "tool" && toolAway(g, held.tool))
    return fail("at the smithy");
  // The scythe cuts weeds and grass and touches nothing else (note 103).
  if (held.kind === "tool" && held.tool === "scythe")
    return useScythe(g, map, x, y);
  // The can on a water tile fills it (note 103).
  if (held.kind === "tool" && held.tool === "can" && map.isWater(x, y)) {
    fillCan(g);
    return { ok: true, note: "You fill the can." };
  }
  // The can on the pet's water bowl by the farmhouse door (note 122).
  if (held.kind === "tool" && held.tool === "can" && g.pet.arrived) {
    const bowl = bowlTile(map);
    if (bowl && bowl.x === x && bowl.y === y) {
      if (g.day.over) return fail("exhausted");
      if (g.pet.bowlFull) return fail("the bowl is full");
      if (!spendCanWater(g)) return fail("can empty");
      fillBowl(g);
      return { ok: true, note: `You fill ${g.pet.name}'s bowl.` };
    }
  }
  const pot = useOnPot(g, map, held, x, y);
  if (pot) return pot;
  if (map.indoors) return useInGreenhouse(g, map, held, x, y);
  // Any tool, or the empty hand, lifts a placed sprinkler (SC-48).
  if (held.kind === "tool" && g.sprinklers.at(x, y))
    return pickUpSprinkler(g, x, y);
  // The axe or pickaxe takes a placed machine up, or collects from it (Stardew).
  if (isLiftTool(held) && g.machines.at(x, y)) return handOnMachine(g, x, y);
  // The pickaxe lifts a tapper off its tree (note 92).
  if (held.kind === "tool" && held.tool === "pickaxe" && g.trees.at(x, y)?.tap)
    return liftTapper(g, x, y);
  // Any tool gathers moss from a mossy mature tree in one use, no chop.
  if (held.kind === "tool" && g.trees.at(x, y)?.moss) {
    const moss = gatherMoss(g, x, y);
    if (moss.ok || moss.reason !== "nothing to shake") return moss;
  }
  // The massive log: one chop with a steel axe, then it is gone (note 71).
  const log = map.logAt(x, y);
  if (
    log &&
    !logCleared(g, log) &&
    held.kind === "tool" &&
    held.tool === "axe"
  ) {
    const r = chopLog(g, log);
    if (!r.ok)
      return fail(r.reason === "cleared" ? "nothing to chop" : r.reason);
    return {
      ok: true,
      item: HARDWOOD,
      ...(r.levelUp
        ? { levelUp: { skill: "foraging", level: r.levelUp.level } }
        : {}),
    };
  }
  if (held.kind === "tool" && held.tool === "pickaxe")
    return mine(
      g,
      x,
      y,
      floor,
      rngOf(g),
      floor === undefined && map.isBoulder(x, y),
    );
  // The hoe on open mine ground can turn up an old thing (note 69).
  if (
    held.kind === "tool" &&
    held.tool === "hoe" &&
    floor !== undefined &&
    !map.isBlocked(x, y) &&
    !g.mines.visit(floor, g.day.clock.day).rocks.at(x, y)
  )
    return digMineDirt(g, floor, x, y);
  // The woods left standing round a map's edge (note 165): a wall, and no energy.
  if (
    held.kind === "tool" &&
    held.tool === "axe" &&
    map.isThickWoods(x, y) &&
    !g.trees.at(x, y)
  )
    return fail("woods too thick");
  // The village's trees and many of the woods' only stand there: say where wood is (note 148, player n3).
  if (
    held.kind === "tool" &&
    held.tool === "axe" &&
    map.isBlocked(x, y) &&
    !g.trees.at(x, y) &&
    !g.twigs.at(x, y)
  )
    return fail("not for wood");
  if (!map.hasSoil && !map.wild) return fail("nothing to do here");
  const weedTool =
    held.kind === "tool" &&
    (held.tool === "axe" || held.tool === "hoe" || held.tool === "can")
      ? held.tool
      : undefined;
  if (weedTool && g.weeds.at(x, y))
    return clearWeed(g, x, y, weedTool, rngOf(g), map);
  if (weedTool && g.twigs.at(x, y)) return clearTwig(g, x, y, weedTool, map);
  if (held.kind === "tool" && held.tool === "axe")
    return chop(g, x, y, rngOf(g), map);
  if (held.kind === "tool" && held.tool === "hoe") {
    const area = areaOf(g);
    if (area !== undefined && g.spots.at(x, y)) return digSpot(g, area, x, y);
    if (g.trees.at(x, y)) return clearSeedling(g, x, y, "hoe", map);
    if (g.fruitTrees.at(x, y)) return fail("a tree is in the way");
    if (g.teaBushes.at(x, y)) return fail("a tea bush is in the way");
    return map.isTillable(x, y) ? till(g, x, y) : fail("cannot dig here");
  }
  if (held.kind === "tool" && held.tool === "can")
    return g.trees.at(x, y)
      ? clearSeedling(g, x, y, "can", map)
      : water(g, x, y);
  if (held.kind === "item" && isTapperItem(held.id))
    return placeTapper(g, x, y, held.id);
  if (g.machines.at(x, y)) {
    // A machine takes the held item; Action collects from it.
    if (held.kind === "item") return loadMachine(g, x, y, held.id);
    return fail("machine in the way");
  }
  if (held.kind === "item" && machineById(held.id))
    return placeMachine(g, map, x, y, held.id);
  if (held.kind === "item" && (cropOfSeed(held.id) || held.id === MIXED_SEED)) {
    return plant(g, x, y, held.id);
  }
  if (held.kind === "item" && fertilizerById(held.id))
    return fertilize(g, x, y, held.id);
  if (held.kind === "item" && sprinklerById(held.id))
    return placeSprinkler(g, map, x, y, held.id);
  if (held.kind === "item" && held.id === GRASS_STARTER)
    return plantGrass(g, map, x, y);
  if (held.kind === "item" && TREE_SEED_IDS.includes(held.id))
    return plantTree(g, map, x, y, held.id);
  if (held.kind === "item" && treeOfSapling(held.id))
    return plantFruitTree(g, map, x, y, held.id);
  if (held.kind === "item" && held.id === TEA_SAPLING)
    return plantTeaBush(g, map, x, y);
  // Picking, shaking and harvesting are the Action button's job (note 47).
  return fail("nothing to do here");
}

/**
 * A garden pot (note 97): the can waters it, a seed or tea sapling fills it, the
 * hoe lifts an empty one, and a pot from the backpack is stood on clear ground.
 * Undefined when the held thing has nothing to do with a pot on this tile.
 */
function useOnPot(
  g: GameState,
  map: FarmMap,
  held: Held,
  x: number,
  y: number,
): Outcome | undefined {
  if (held.kind === "item" && held.id === GARDEN_POT)
    return placeGardenPot(g, map, x, y);
  if (!potAt(g, map, x, y)) return undefined;
  if (held.kind === "tool" && held.tool === "can")
    return waterPot(g, map, x, y);
  if (
    held.kind === "tool" &&
    (held.tool === "hoe" || held.tool === "pickaxe" || held.tool === "axe")
  ) {
    const here = potAt(g, map, x, y);
    // A planted pot is dug out first; an empty one comes up with the hoe.
    if (here && potInUse(here)) return digOutOfPot(g, map, x, y, held.tool);
    if (held.tool === "hoe") return pickUpGardenPot(g, map, x, y);
    return undefined;
  }
  if (held.kind === "item" && fertilizerById(held.id))
    return fertilizePot(g, map, x, y, held.id);
  if (
    held.kind === "item" &&
    (cropOfSeed(held.id) || held.id === MIXED_SEED || held.id === TEA_SAPLING)
  )
    return plantInPot(g, map, x, y, held.id);
  return undefined;
}

/**
 * The greenhouse: the hoe, can, seeds and fertilizer work its own soil, and
 * sprinklers and fruit trees stand in its own store (`mapstore.ts`). The farm's
 * trees, weeds and machines are stored by tile and belong to the farm map, so
 * they are never touched here.
 */
function useInGreenhouse(
  g: GameState,
  map: FarmMap,
  held: Held,
  x: number,
  y: number,
): Outcome {
  const { soil, sprinklers, fruitTrees, teaBushes } = storeOf(g, true);
  // Any tool, or the empty hand, lifts a placed sprinkler (SC-48).
  if (held.kind === "tool" && sprinklers.at(x, y))
    return pickUpSprinkler(g, x, y, sprinklers);
  if (
    held.kind === "tool" &&
    held.tool === "axe" &&
    (fruitTrees.at(x, y) || teaBushes.at(x, y))
  )
    return chop(g, x, y, rngOf(g), map);
  if (held.kind === "tool" && held.tool === "hoe" && fruitTrees.at(x, y))
    return fail("a tree is in the way");
  if (held.kind === "tool" && held.tool === "hoe" && teaBushes.at(x, y))
    return fail("a tea bush is in the way");
  if (held.kind === "tool" && held.tool === "hoe")
    return map.isTillable(x, y)
      ? till(g, x, y, rngOf(g), soil)
      : fail("cannot dig here");
  if (held.kind === "tool" && held.tool === "can") return water(g, x, y, soil);
  if (held.kind === "item" && (cropOfSeed(held.id) || held.id === MIXED_SEED))
    return plant(g, x, y, held.id, rngOf(g), soil);
  if (held.kind === "item" && fertilizerById(held.id))
    return fertilize(g, x, y, held.id, soil);
  if (held.kind === "item" && sprinklerById(held.id))
    return placeSprinkler(g, map, x, y, held.id);
  if (held.kind === "item" && treeOfSapling(held.id))
    return plantFruitTree(g, map, x, y, held.id);
  if (held.kind === "item" && held.id === TEA_SAPLING)
    return plantTeaBush(g, map, x, y);
  return fail("nothing to do here");
}

/** The reason `act` gives when the tile holds nothing to act on. It shows no message. */
export const NOTHING_TO_ACT_ON = "nothing to act on";

/** Shake a tree, pick forage or harvest a crop: what the hand does on one tile. */
/** One tile's picking: what it is called, when it would do something, and the rule. */
interface Picking {
  words?: string;
  run: () => Outcome;
}

const picking = (words: string | undefined, run: () => Outcome): Picking => ({
  ...(words ? { words } : {}),
  run,
});

const lower = itemWords;

/** What an empty machine wants: the prompt only offered to pick the jar up (note 148, player m22). */
const FEED: Record<string, string> = {
  "preserves-jar": "fruit or a vegetable",
  keg: "fruit or a vegetable",
  "mayonnaise-machine": "an egg",
  "cheese-press": "milk",
  loom: "wool",
};

/** A ripe crop on this soil, else a plain harvest that finds nothing. */
const cropPicking = (g: GameState, x: number, y: number, soil: Farm): Picking =>
  picking(
    soil.isRipe(x, y)
      ? `Pick ${lower(soil.plotAt(x, y)!.crop!.id)}`
      : undefined,
    () => harvest(g, x, y, rngOf(g), soil),
  );

function pick(g: GameState, x: number, y: number): Picking {
  const tree = g.trees.at(x, y);
  if (tree && tapReady(g, tree))
    return picking(`Collect ${goodOfTree(tree).name.toLowerCase()}`, () =>
      collectTap(g, x, y),
    );
  if (tree) {
    const grown = !tree.stump && tree.stage === MATURE_STAGE;
    const words =
      grown && tree.moss
        ? "Gather moss"
        : grown && tree.seed
          ? "Shake the tree"
          : tree.tap
            ? "Check the tapper"
            : undefined;
    return picking(words, () => {
      const shaken = shake(g, x, y);
      // A tapped tree with nothing to shake says how long the tap has left.
      return !shaken.ok && shaken.reason === "nothing to shake" && tree.tap
        ? { ok: false, reason: "tap busy" }
        : shaken;
    });
  }
  if (g.fruitTrees.at(x, y)) return fruitPicking(g, x, y, g.fruitTrees);
  if (g.teaBushes.at(x, y)) return teaPicking(g, x, y, g.teaBushes);
  if (g.sprinklers.at(x, y))
    return picking("Pick up the sprinkler", () => pickUpSprinkler(g, x, y));
  const machine = g.machines.at(x, y) ? g.machines.get(x, y) : undefined;
  if (machine)
    return picking(
      machine.job && jobDone(g, machine)
        ? `Take ${lower(machine.job.output)}`
        : `Pick up the ${lower(machine.id)}${!machine.job && FEED[machine.id] ? ` (to fill it, hold ${FEED[machine.id]})` : ""}`,
      () => handOnMachine(g, x, y),
    );
  const wild = g.forage.itemAt(x, y);
  return wild
    ? picking(`Pick ${lower(wild)}`, () => forage(g, x, y))
    : cropPicking(g, x, y, g.farm);
}

const fruitPicking = (
  g: GameState,
  x: number,
  y: number,
  trees: FruitTrees,
): Picking => {
  const ripe = trees.ripe(x, y);
  return picking(ripe ? `Pick ${lower(ripe.item)}` : undefined, () =>
    pickFruit(g, x, y, trees),
  );
};

const teaPicking = (
  g: GameState,
  x: number,
  y: number,
  bushes: TeaBushes,
): Picking =>
  picking(
    (bushes.at(x, y)?.leaves ?? 0) > 0 ? "Pick tea leaves" : undefined,
    () => pickTeaLeaves(g, x, y, bushes),
  );

/** The greenhouse's tile: pick fruit, lift a sprinkler, or harvest its soil. */
function pickIndoors(g: GameState, x: number, y: number): Picking {
  const here = storeOf(g, true);
  if (here.fruitTrees.at(x, y)) return fruitPicking(g, x, y, here.fruitTrees);
  if (here.teaBushes.at(x, y)) return teaPicking(g, x, y, here.teaBushes);
  if (here.sprinklers.at(x, y))
    return picking("Pick up the sprinkler", () =>
      pickUpSprinkler(g, x, y, here.sprinklers),
    );
  return cropPicking(g, x, y, here.soil);
}

/** A garden pot's own picking (note 97). */
function potWords(g: GameState, map: FarmMap, x: number, y: number) {
  const pot = potAt(g, map, x, y);
  const look = pot && potLook(pot);
  if (look?.kind === "tea")
    return look.leaves > 0 ? "Pick tea leaves" : undefined;
  return look?.ripe ? `Pick ${lower(look.id)}` : undefined;
}

/** What `act` on this tile would pick, in words. Undefined when it would do nothing. Changes nothing. */
export function actWords(
  g: GameState,
  map: FarmMap,
  x: number,
  y: number,
): string | undefined {
  if (!map.hasSoil && !map.wild) return undefined;
  if (potAt(g, map, x, y)) return potWords(g, map, x, y);
  return (map.indoors ? pickIndoors(g, x, y) : pick(g, x, y)).words;
}

/**
 * The Action button on one tile (note 47): shake a tree, pick forage or harvest
 * a ripe crop. It never reads the held slot. A tile with nothing to act on gives
 * `NOTHING_TO_ACT_ON`, which shows no message and costs no energy. Other refusals,
 * such as a full backpack, still explain themselves.
 *
 * Services and eating are the scene's to do; this covers the farm tiles only.
 */
export function act(g: GameState, map: FarmMap, x: number, y: number): Outcome {
  if (!map.hasSoil && !map.wild) return fail(NOTHING_TO_ACT_ON);
  const result =
    actOnPot(g, map, x, y) ??
    (map.indoors ? pickIndoors(g, x, y) : pick(g, x, y)).run();
  if (result.ok) return result;
  return QUIET.has(result.reason) ? fail(NOTHING_TO_ACT_ON) : result;
}

/** Misses that mean "nothing here" rather than "you could not". */
const QUIET = new Set(["nothing ripe", "nothing to shake", "nothing here"]);

/** Whether a grass starter fits on this tile: a free one of the farm's own ground. */
export function mayPlantGrass(
  g: GameState,
  map: FarmMap,
  x: number,
  y: number,
): boolean {
  return (
    areaOf(g) === undefined &&
    !map.indoors &&
    !g.grass.at(x, y) &&
    grassFree(g, map, x, y)
  );
}

/** Plant a grass starter (note 150): one tile of grass, which spreads by itself. The farm only, as in Stardew. */
function plantGrass(g: GameState, map: FarmMap, x: number, y: number): Outcome {
  if (g.inventory.count(GRASS_STARTER) < 1) return fail("no seeds");
  if (!mayPlantGrass(g, map, x, y)) return fail("cannot plant grass here");
  g.inventory.remove(GRASS_STARTER);
  g.grass.add(x, y);
  return { ok: true };
}

const REASONS: Record<string, string> = {
  exhausted: "You are too tired.",
  "all eaten": "You have eaten every elderfruit there is.",
  "already tilled": "Already dug.",
  "nothing to water": "Dig the soil first.",
  "already watered": "Already watered.",
  "can empty": "The can is empty. Fill it at water.",
  "not a seed": "That cannot be planted.",
  "no seeds": "Out of seeds.",
  "cannot plant here": "Cannot plant here.",
  "not dug": "Dig the soil first.",
  "already planted": "Something grows there already.",
  "wrong season": "That does not grow in this season.",
  "nothing ripe": "Nothing to pick here.",
  "backpack full": `Your backpack is full. ${MAKE_ROOM}`,
  "cannot dig here": "The ground is too hard here.",
  "nothing to do here": "Nothing to do here.",
  "nothing held": "Select a tool or item.",
  "nothing to chop": "Nothing to chop here.",
  "not for wood":
    "Nothing to chop here. Your farm and the Forest have trees for wood.",
  "woods too thick": "These woods are too thick to clear.",
  "needs a better axe": "That needs a better axe.",
  "needs a better pickaxe":
    "This boulder is too hard. You need a Steel pickaxe to break it.",
  "cannot plant grass here": "Grass needs a free patch of your farm's ground.",
  "a weed is in the way": "Clear the weed first.",
  "no weed": "No weed here.",
  "nothing to cut": "Nothing to cut here.",
  "no grass": "No grass here.",
  "not a fertilizer": "That cannot be mixed into soil.",
  "no fertilizer": "Out of fertilizer.",
  "nothing to fertilize": "Dig the soil first.",
  "already fertilized": "This soil already has fertilizer.",
  "too late to fertilize": "Too late. Use it before the seed sprouts.",
  "a sprinkler is in the way": "A sprinkler is there. Pick it up first.",
  "not a sprinkler": "That is not a sprinkler.",
  "no sprinkler": "Out of sprinklers.",
  "cannot place here": "Place it on clear, diggable ground.",
  "furniture needs the house": "Furniture goes in the house.",
  "not furniture": "That is not furniture.",
  "no furniture": "Out of furniture.",
  "garden pot in the way": "A garden pot is there.",
  "garden pot in use": "Something is growing in that pot.",
  "no garden pot": "Out of garden pots.",
  "a machine is in the way": "A machine is there. Pick it up first.",
  "machine in the way": "A machine is there.",
  "a chest is in the way": "A chest is there. Empty it and pick it up first.",
  "not a chest": "That is not a chest.",
  "no chest": "Out of chests.",
  "empty the dresser first": "Empty the dresser before picking it up.",
  "chest not empty": "Empty the chest before picking it up.",
  "chest will not move": "The chest will not budge that way.",
  "no pot": "Out of shellfish pots.",
  "pot needs water": "A pot goes on open water.",
  "a pot is in the way": "A pot is already there.",
  "no pot here": "No pot here.",
  "not bait": "That is not bait.",
  "no bait": "Out of bait.",
  "pot full": "The pot holds a catch. Take it out first.",
  "pot baited": "The pot already has bait for tonight.",
  "pot waiting":
    "Nothing yet. It is baited and will have a catch in the morning.",
  "pot empty": "The pot is empty. Put a bait in it for tonight.",
  "camp chest take only": "The camp chest only gives; nothing goes in.",
  "camp chest empty": "The lamp-keepers have left nothing more today.",
  "not a machine": "That is not a machine.",
  "no machine": "Out of machines.",
  "no machine here": "No machine here.",
  "takes nothing": "It works on its own.",
  "machine busy": "It is still working.",
  "machine empty": "It is empty.",
  "cask outside cellar": "Casks only age goods in the cellar.",
  "cask busy": "The cask is already aging something.",
  "cask empty": "The cask is empty.",
  "cask not empty": "Take the good out of the cask first.",
  "cask will not take that": "A cask takes wine, mead, beer and cheese.",
  "no tapper": "Out of tappers.",
  "already tapped": "This tree already has a tapper.",
  "cosmetic tree": "This tree is for show. You can only shake it.",
  "cannot tap this": "A tapper goes on a full-grown tree.",
  "no tree here": "There is no tree there.",
  "not tapped": "There is no tapper on that tree.",
  "no cask": "Out of casks.",
  "no cask here": "No cask here.",
  "machine will not take that": "It cannot use that.",
  "not enough input": "You need more of that.",
  "no such recipe": "There is no such recipe.",
  "recipe not known": "You do not know that recipe yet.",
  "missing ingredients": "You are missing ingredients.",
  "a tree is in the way": "A tree is in the way.",
  "nothing to mine": "Nothing to break here. The loose rocks break.",
  "no furnace": "There is no furnace yet.",
  "furnace busy": "The furnace is busy with another bar. Take those out first.",
  "furnace full": "The furnace holds five at a time.",
  "not enough ore": "You need 5 ore.",
  "not enough coal": "You need 1 coal.",
  "nothing smelting": "Nothing is smelting.",
  "not done": "It is not done yet.",
  "nothing to shake": "Nothing falls from there.",
  "cannot plant tree here": "A tree cannot grow there.",
  "a tree would shut the way": "A tree there would shut the way through.",
  "too close to another tree":
    "Too close to another tree. Fruit trees need a clear 3x3.",
  "not a sapling": "That is not a sapling.",
  "no sapling": "Out of saplings.",
  "no kitchen": "You need a kitchen to cook.",
  "not food": "That cannot be eaten.",
  "nothing to eat": "Select food to eat.",
  "not hungry": "You are not tired enough to eat.",
  [NOTHING_TO_ACT_ON]: "",
};

/** Words for a refused action, for the player. */
export function reasonText(reason: string): string {
  // Reasons that carry a number: "takes 5 at once", "needs 1 coal".
  const takes = /^takes (\d+) at once$/.exec(reason);
  if (takes) return `It takes ${takes[1]} of those at once.`;
  if (/^needs \d/.test(reason)) return `It also ${reason}.`;
  return REASONS[reason] ?? reason;
}
