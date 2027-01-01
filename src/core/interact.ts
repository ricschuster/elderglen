import { roomPress } from "./animal-room";
import { LANTERN_BOX } from "./lanternbox";
import { itemWords } from "./itemwords";
import { roomWords } from "./hallwants";
import { openTrunk, trunkClosed, TRUNK_FULL, TRUNK_LINE } from "./orieltrunk";
import type { MessageKind } from "./messages";
import { shakeBush, type Outcome } from "./actions";
import { berryBushAt } from "./berrybushes";
import { ringAt, ringOffered } from "./stew";
import { asPlayer } from "./asplayer";
import { MIRROR } from "./mirror";
import {
  depositHay,
  gateAt,
  gateLine,
  HAY,
  siloBlocks,
  siloCapacity,
  toggleGate,
} from "./animals";
import { sfxForUse } from "./audio";
import { isBomb, placeBomb, type LitBomb } from "./bombs";
import {
  collectMachine,
  handOnMachine,
  jobDone,
  loadMachine,
  placeMachine,
  type PlacedMachine,
} from "./machines";
import { isIndoorMachineMap } from "./placeables";
import { machineById } from "./processing";
import { CASK, handOnCask, loadCask, placeCask } from "./cask";
import { chestById, pickUpChest, placeChest, pushChest } from "./chests";
import { isWeapon, weaponById, type WeaponDef } from "./combat";
import { applyDecor, decorById } from "./decor";
import {
  farmDecorAt,
  isFarmDecor,
  pickUpFarmDecor,
  placeFarmDecor,
} from "./farmdecor";
import { isFarmMap } from "./farmtypes";
import { rodById } from "./fishing";
import {
  catalogueStyleOf,
  furnitureById,
  isDresser,
  anchorFromFaced,
  footprintSize,
  ORIEL_TRUNK,
  pickUpFurniture,
  isHearth,
  toggleHearth,
  placeFurniture,
  putOnTable,
  seatAt,
  takeFromTable,
} from "./furniture";
import { CELLAR_MAP, isHouseMap } from "./house";
import { bedOwnerProblem } from "./homes";
import {
  isHandLit,
  isLight,
  lightAt,
  pickUpLight,
  placeLight,
  toggleFire,
  fireLine,
} from "./lights";
import { LIGHTNING_ROD, pickUpRod, placeRod, rodAt } from "./lightning";
import type { FarmMap } from "./map";
import { FACING_STEP, type Facing } from "./movement";
import { pondCovering, pondStep, pondUse, takeFish } from "./pond";
import type { PlacedItem } from "./placedstore";
import { POT_ITEM, baitPot, collectPot, pickUpPot, placePot } from "./pots";
import { rngOf } from "./rng";
import type { PlayerId } from "./players";
import type { GameState } from "./save";
import { baitById } from "./tackle";
import { heldAt, isLiftTool, type Held } from "./toolbar";
import { useHeld } from "./tools";
import { sfxForAct } from "./audio";
import { caskDone, caskStatus, collectCask } from "./cask";
import { SPIRIT_STATUE, giveToSpirit, hermitStock } from "./elderfruit";
import { festivalDayToday, festivalSignLine, isFestivalMap } from "./festivals";
import { CAMP_LINE, HERMIT_LINE } from "./forestfolk";
import { CAVE_MAP } from "./cave";
import { LEVER_KIND } from "./danger";
import { COVE_TREASURE } from "./cove";
import { CART_KIND, type Service } from "./map";
import { PIER_FLOAT_KIND, PIER_KEEPER_KIND } from "./marketpier";
import { stallOf } from "./nightmarket";
import { QUARRY_BRIDGE_LINE } from "./quarry";
import { roadNews } from "./roadnews";
import { sellerProblem } from "./courtship";
import { herbStallProblem } from "./roomrewards";
import { SHRINE_SERVICE } from "./shrine";
import { nextBackpack, PACK_STAND, PACK_STAND_EMPTY } from "./upgrades";
import { counterShopId, counterShutLine } from "./shophours";
import { furnStandStock } from "./furniturecorners";
import { DYE_POTS_SERVICE, SEWING_SERVICE, tailoringLine } from "./tailoring";
import { traderProblem } from "./trader";
import { standInLine } from "./labels";
import { itemById } from "./items";
import { isTravelItem } from "./travel";
import { serviceThere } from "./presence";
import { signpostText } from "./signposts";
import { atTrail, boardChalk, trailAction } from "./ending";
import { inscriptionAt, inscriptionLine, isPageShelf } from "./lore";
import { DOORSTOP, doorstopAt } from "./storyscenes";
import { packWaiting, takePack } from "./lightning";
import { NOTHING_TO_ACT_ON, act, actWords } from "./tools";
import { caveDehydratorDone, hasCaveDehydrator } from "./cave";

/**
 * Rules for what the Use button does, free of Phaser (note 106). Each function
 * returns an intent for the scene to act on: a message to show, or undefined
 * when the tile is not this rule's business.
 */

/**
 * Facing the silo: tip the held hay in, or read how full it is.
 * Returns the message, or undefined if the tile is not the silo.
 */
export function useSiloIntent(
  state: GameState,
  mapId: string,
  tx: number,
  ty: number,
  selected: number,
): string | undefined {
  return useSiloAt(state, mapId, tx, ty, heldAt(state, selected));
}

/** What the scene tells the resolvers about the place: the map, the floor, the facing and what stands where. */
export interface UseContext {
  mapId: string;
  map: FarmMap;
  /** The mine floor, if in the mine. */
  floor?: number;
  facing: Facing;
  /** The turn of the held furniture piece (note 130), default 0. */
  rot?: number;
  /** A rock or boulder stands here (the mine's rocks are scene state). */
  rockAt: (x: number, y: number) => boolean;
  /** A lit bomb sits here. */
  litBombAt: (x: number, y: number) => boolean;
  /** A villager stands here (a person is talked to, never worked on). */
  personAt: (x: number, y: number) => boolean;
}

/**
 * What the Use button did, for the scene to show. The rule has already run on the game state
 * (a placed pot, a till, a chopped tree); the intent says what is left to do: a message, a sound,
 * a swing or a cast, a bomb to tick.
 */
export type UseIntent =
  /** The tile is not Use's business: say nothing. */
  | { kind: "none" }
  /** Show this line. */
  | { kind: "message"; text: string }
  /** Swing the held weapon (the scene runs the attack). */
  | { kind: "swing"; weapon: WeaponDef }
  /** Cast the held rod (the scene opens the fishing bar). */
  | { kind: "cast"; rod: string }
  /** A travel charm or the pin was used (note 156): the scene plans the trip and goes. */
  | { kind: "travel"; item: string }
  /** A placement or a pick up: play the outcome's sound and show its line. A lit bomb joins the fuse list. */
  | { kind: "report"; result: Outcome; bomb?: LitBomb }
  /** A tool or item worked the tile: `cue` is the sound, and the world's holds may have changed. */
  | { kind: "tool"; result: Outcome; cue?: string };

/** Pick a furniture piece up, but a bed only by the one who lives in the home (note 134 ruling 3). */
function pickUpBedChecked(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): Outcome {
  const why = bedOwnerProblem(g, g.players.localId, mapId, x, y);
  return why === undefined
    ? pickUpFurniture(g, mapId, x, y)
    : { ok: false, reason: why };
}

const report = (result: Outcome, bomb?: LitBomb): UseIntent =>
  bomb ? { kind: "report", result, bomb } : { kind: "report", result };

/**
 * The Use button on the faced tile (note 47, 106): the held weapon, the rod, placing and lifting
 * things, then the held tool on the soil. Runs the rule as player `by` and returns the intent.
 * The one copy of each tool's rule: the host's own Use and a guest's intents both come here.
 */
export function resolveUse(
  g: GameState,
  by: PlayerId,
  ctx: UseContext,
  held: Held,
  aim: { x: number; y: number },
): UseIntent {
  return asPlayer(g, by, () => useOn(g, ctx, held, aim.x, aim.y));
}

function useOn(
  g: GameState,
  ctx: UseContext,
  held: Held,
  x: number,
  y: number,
): UseIntent {
  const { map, mapId } = ctx;
  const weapon =
    held.kind === "item" && isWeapon(held.id) ? weaponById(held.id) : undefined;
  if (weapon) return { kind: "swing", weapon };
  // A charm works wherever the farmer faces: the letterbox or a neighbour is no reason to stay (note 156).
  if (held.kind === "item" && isTravelItem(held.id))
    return { kind: "travel", item: held.id };
  if (map.serviceAt(x, y)) return { kind: "none" };
  if (ctx.personAt(x, y)) return { kind: "none" };
  const silo = useSiloAt(g, mapId, x, y, held);
  if (silo !== undefined) return { kind: "message", text: silo };
  // The rod lifts a fish out of a pond: no bar, no bait (note 93).
  const pond = isFarmMap(mapId) ? pondCovering(g, x, y) : undefined;
  if (pond && held.kind === "item" && rodById(held.id))
    return report(takeFish(g, pond.x, pond.y));
  if (held.kind === "item" && rodById(held.id))
    return { kind: "cast", rod: held.id };
  // A pot goes on the water, bait goes in a pot, and the axe or pickaxe takes an empty one up.
  if (held.kind === "item" && held.id === POT_ITEM)
    return report(placePot(g, map, mapId, x, y));
  if (held.kind === "item" && baitById(held.id) && g.pots.get(mapId, x, y))
    return report(baitPot(g, mapId, x, y, held.id));
  if (isLiftTool(held) && g.pots.get(mapId, x, y))
    return report(pickUpPot(g, mapId, x, y));
  // A bomb is lit from the backpack and cannot be lifted (note 89).
  if (held.kind === "item" && isBomb(held.id)) {
    const lit = placeBomb(
      g,
      map,
      mapId,
      x,
      y,
      held.id,
      (bx, by) => ctx.rockAt(bx, by) || ctx.litBombAt(bx, by),
    );
    return lit.ok ? report({ ok: true }, lit.bomb) : report(lit);
  }
  // A farm decoration is stood down from the pack and lifted by hand, like a light (note 89).
  // The snowdrop pot and the feast table are furniture too: in a house they go down as furniture.
  if (
    held.kind === "item" &&
    isFarmDecor(held.id) &&
    !(isHouseMap(mapId) && furnitureById(held.id))
  )
    return report(
      placeFarmDecor(g, map, mapId, x, y, held.id, (px, py) =>
        ctx.rockAt(px, py),
      ),
    );
  if (isFarmMap(mapId) && farmDecorAt(g, x, y))
    return report(pickUpFarmDecor(g, x, y));
  // A light is stood down from the backpack, and any tool or the empty hand lifts one.
  if (held.kind === "item" && isLight(held.id))
    return report(
      placeLight(g, map, mapId, x, y, held.id, (px, py) => ctx.rockAt(px, py)),
    );
  if (isLight(lightAt(g, mapId, x, y)?.id))
    return report(pickUpLight(g, mapId, x, y));
  // A lightning rod is stood down from the backpack, and any tool or the empty hand lifts one.
  if (held.kind === "item" && held.id === LIGHTNING_ROD)
    return report(placeRod(g, map, mapId, x, y));
  if (isFarmMap(mapId) && rodAt(g, x, y)) return report(pickUpRod(g, x, y));
  // A chest is stood down from the backpack (a big one on a small one swaps it in).
  if (held.kind === "item" && chestById(held.id))
    return report(placeChest(g, map, mapId, x, y, held.id));
  // Any tool takes an empty chest up, and pushes one with items in it one
  // tile along (SC-56; the Chest wiki page says any tool).
  if (held.kind === "tool" && g.chests.at(mapId, x, y)) {
    const taken = pickUpChest(g, mapId, x, y);
    if (taken.ok || taken.reason !== "chest not empty") return report(taken);
    const step = FACING_STEP[ctx.facing];
    return report(pushChest(g, map, mapId, x, y, step.x, step.y));
  }
  if (isIndoorMachineMap(mapId)) {
    // On a house or shed floor (owner 2026-11-25, as Stardew) a held machine is stood down, a held good
    // goes in, and the axe or pickaxe collects from it or takes it up. Casks follow below.
    const here = g.indoorMachines.get(x, y, mapId);
    if (
      held.kind === "item" &&
      machineById(held.id) &&
      !here &&
      held.id !== CASK
    )
      return report(placeMachine(g, map, x, y, held.id, mapId));
    if (here && held.kind === "item")
      return report(loadMachine(g, x, y, held.id, undefined, mapId));
    if (here && isLiftTool(held)) return report(handOnMachine(g, x, y, mapId));
  }
  if (mapId === CELLAR_MAP || isFarmMap(mapId) || isIndoorMachineMap(mapId)) {
    // Casks stand on the farm, in the cellar, a house or a shed but take goods only in the
    // cellar: a held cask is stood down, a held good goes in (the cellar only),
    // and the axe or pickaxe takes a good out, or an empty cask up.
    const cask = g.casks.at(x, y, mapId);
    if (held.kind === "item" && held.id === CASK && !cask)
      return report(placeCask(g, map, x, y, mapId));
    if (cask && held.kind === "item")
      return report(loadCask(g, x, y, held.id, mapId));
    if (cask && isLiftTool(held)) return report(handOnCask(g, x, y, mapId));
  }
  if (isHouseMap(mapId)) {
    // In the house the held piece is stood down, and the axe or pickaxe takes one up.
    if (held.kind === "item" && decorById(held.id))
      return report(applyDecor(g, mapId, x, y, held.id));
    if (held.kind === "item" && furnitureById(held.id)) {
      const rot = ctx.rot ?? 0;
      const [w, d] = footprintSize(furnitureById(held.id), rot);
      const a = anchorFromFaced({ x, y }, ctx.facing, w, d);
      return report(placeFurniture(g, map, mapId, a.x, a.y, held.id, rot));
    }
    if (isLiftTool(held) && g.furniture.at(mapId, x, y))
      return report(pickUpBedChecked(g, mapId, x, y));
  }
  const treeBefore = g.trees.at(x, y)?.stump === false;
  const machineBefore = !!g.machines.at(x, y);
  const result = useHeld(g, map, held, x, y, ctx.floor);
  const cue = sfxForUse(held, result, ctx.floor !== undefined, {
    treeHere: treeBefore,
    machineHere: machineBefore,
  });
  return cue ? { kind: "tool", result, cue } : { kind: "tool", result };
}

/**
 * True when Use on this tile opens a dresser as Action does: anything in hand but what takes it up, is stood
 * down in the house, is swung or carries the player off.
 */
export function useOpensDresser(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
  held: Held,
): boolean {
  if (!isHouseMap(mapId) || !isDresser(g.furniture.at(mapId, x, y)))
    return false;
  if (isLiftTool(held)) return false;
  if (held.kind !== "item") return true;
  return !(
    isWeapon(held.id) ||
    isTravelItem(held.id) ||
    furnitureById(held.id) ||
    decorById(held.id)
  );
}

/** The silo rule for an already-read held thing (`useSiloIntent` reads the slot itself). */
function useSiloAt(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
  held: Held,
): string | undefined {
  if (!siloBlocks(g, mapId, x, y)) return undefined;
  const cap = siloCapacity(g);
  if (held.kind === "item" && held.id === HAY) {
    const n = depositHay(g);
    return n > 0
      ? `${n} hay into the silo (${g.animals.hay}/${cap}).`
      : "The silo is full.";
  }
  return `The silo holds ${g.animals.hay} of ${cap} hay. Hold hay to fill it.`;
}

/** What the Action button did, for the scene to show. State rules have already run. */
export type ActionIntent =
  /** Nothing here, and nothing said. */
  | { kind: "none" }
  /** Show this line (and play `cue` first, if given). */
  | { kind: "message"; text: string; cue?: string; kindOfLine?: MessageKind }
  /** Open the screen `scene` with its data (`cue` plays first). */
  | {
      kind: "open";
      scene: string;
      data?: Record<string, unknown>;
      cue?: string;
    }
  /** A rule that placed or took something: the outcome's sound and line. */
  | { kind: "report"; result: Outcome }
  /** A harvest, pick or shake: `cue` is the sound; the outcome's line shows, silently otherwise. */
  | { kind: "act"; result: Outcome; cue?: string }
  /** Nothing to act on, and the held food is eaten. */
  | { kind: "eat" }
  /** Nothing to act on, and the held charm is used (note 156). */
  | { kind: "travel"; item: string }
  /** Scene-owned follow-ups: they move the player, run a minigame or read the scene's own state. */
  | { kind: "ride-cart"; id: string }
  /** Sit on the seat at this tile, facing this way (the scene moves the player). */
  | { kind: "sit"; x: number; y: number; facing: Facing }
  | { kind: "pier-keeper" }
  | { kind: "pier-float" }
  | { kind: "shrine" }
  /** A thing in the coop or barn (note 167): the scene sends the press, so every copy of a shared game does it. */
  | { kind: "animal-room" }
  | { kind: "mend-bridge" }
  /** Step into the fairy ring on the farm (note 113): the scene travels. */
  | { kind: "fairy-ring" }
  | { kind: "treasure" }
  | { kind: "stonekeeper" }
  | { kind: "festival" }
  | { kind: "festival-action"; service: Service }
  | { kind: "camp-chest"; floor: number }
  | { kind: "cave"; service?: string }
  | { kind: "descend" }
  | { kind: "stairs" };

/** What Action also needs: the mine's ladder, which is scene state. */
export interface ActionContext extends UseContext {
  /** The mine ladder stands here. */
  ladderAt: (x: number, y: number) => boolean;
}

const reported = (result: Outcome): ActionIntent => ({
  kind: "report",
  result,
});
const say = (text: string): ActionIntent => ({ kind: "message", text });
/** A quick line that is small news, not something to read in the box (note 146 G7). */
const note = (text: string): ActionIntent => ({
  kind: "message",
  text,
  kindOfLine: "news",
});
const open = (
  scene: string,
  data?: Record<string, unknown>,
  cue?: string,
): ActionIntent => ({
  kind: "open",
  scene,
  ...(data ? { data } : {}),
  ...(cue ? { cue } : {}),
});
/** A line when there is a problem, else the screen. */
const gated = (
  problem: string | undefined,
  scene: string,
  data: Record<string, unknown>,
): ActionIntent => (problem ? say(problem) : open(scene, data));

/**
 * The Action button on the faced tile (note 47, 106): open a service, else shake, pick or harvest,
 * else eat the held food. Runs the rule as player `by` and returns the intent. The scene has
 * already dealt with the horse, a villager to talk to and the lantern line.
 */
export function resolveAction(
  g: GameState,
  by: PlayerId,
  ctx: ActionContext,
  held: Held,
  aim: { x: number; y: number },
): ActionIntent {
  return asPlayer(g, by, () => actionTarget(g, ctx, held, aim.x, aim.y).run());
}

/** The mine's lever: tomorrow's mine turns dangerous or calm. */
function pullLever(g: GameState): ActionIntent {
  const on = g.mines.flipDangerous();
  return {
    kind: "message",
    cue: "mine.stairs",
    text:
      on === undefined
        ? "The lever will not move yet."
        : on
          ? "From tomorrow, the mine is dangerous: harder, with richer rewards."
          : "From tomorrow, the mine is calm.",
  };
}

function serviceAction(
  g: GameState,
  ctx: ActionContext,
  service: Service,
): (() => ActionIntent) | undefined {
  const { kind } = service;
  if (kind === CART_KIND) return () => ({ kind: "ride-cart", id: service.id });
  if (kind === "market-stall" && stallOf(service.id))
    return () => open("market", { stall: stallOf(service.id) });
  if (kind === SEWING_SERVICE || kind === DYE_POTS_SERVICE) {
    const line = tailoringLine(g);
    if (line) return () => say(line);
    return () =>
      open("tailor", { mode: kind === SEWING_SERVICE ? "sew" : "dye" });
  }
  if (kind === "herb-stall")
    return () => gated(herbStallProblem(g), "shop", { stock: "herb" });
  // The backpack on show in the store (note 146 G10): the only place a bigger one is sold.
  if (kind === PACK_STAND)
    return () =>
      nextBackpack(g.inventory) ? open("packoffer") : say(PACK_STAND_EMPTY);
  const corner = furnStandStock(kind);
  if (corner) return () => open("shop", { stock: corner });
  if (kind === "fisher-shop") return () => open("shop", { stock: "fisher" });
  if (kind === "pin-stall") return () => open("shop", { stock: "pin" });
  if (kind === PIER_KEEPER_KIND) return () => ({ kind: "pier-keeper" });
  if (kind === PIER_FLOAT_KIND) return () => ({ kind: "pier-float" });
  if (kind === "keeper") return () => open("keeper");
  // Rosmarin's counter sells the beach ring once the stew is brought (note 113).
  if (kind === "hermit" && ringOffered(g)) return () => open("ring");
  if (kind === "hermit")
    return () =>
      hermitStock(g).length > 0
        ? open("shop", { stock: "hermit" })
        : say(HERMIT_LINE);
  if (kind === SPIRIT_STATUE) return () => say(giveToSpirit(g));
  if (kind === SHRINE_SERVICE) return () => ({ kind: "shrine" });
  if (kind === "camp") return () => say(CAMP_LINE);
  if (kind === "tide-bridge") return () => ({ kind: "mend-bridge" });
  if (kind === "quarry-bridge") return () => say(QUARRY_BRIDGE_LINE);
  if (kind === "board-news") {
    const news = roadNews(g.day.clock.day, g.tomorrow);
    const chalk = boardChalk(g);
    // With her chalk line under it the board's text is too long for one message row.
    return () =>
      chalk
        ? open("dialogue", { name: "", text: `${news} ${chalk}` })
        : say(news);
  }
  if (kind === "weather-glass") return () => open("glass");
  if (kind === "rain-seller")
    return () => gated(sellerProblem(g), "shop", { stock: "rain" });
  if (kind === "trader")
    return () =>
      gated(traderProblem(g.day.clock.day, g.day.clock.minutes), "shop", {
        stock: "trader",
      });
  if (kind === "counter-library") return () => open("gallery");
  const line = standInLine(kind);
  if (line) return () => say(line);
  if (kind === COVE_TREASURE) return () => ({ kind: "treasure" });
  if (kind === "stonekeeper") return () => ({ kind: "stonekeeper" });
  if (kind === "festival") return () => ({ kind: "festival" });
  if (kind === "camp-chest" && ctx.floor !== undefined) {
    const floor = ctx.floor;
    return () => ({ kind: "camp-chest", floor });
  }
  if (kind === LEVER_KIND && ctx.floor !== undefined) return () => pullLever(g);
  if (kind === "ore-bin") return () => open("bin", { oreOnly: true });
  if (kind === "trainer") return () => open("trainer");
  if (kind === "wall-list") return () => open("walllist");
  if (kind === "lost-found") return () => open("lostfound");
  if (kind === "dummy")
    return () => say("The training dummy. Hold a weapon and swing at it.");
  if (kind === "stairs") return () => ({ kind: "stairs" });
  if (
    isFestivalMap(ctx.mapId) ||
    kind === "cake-table" ||
    (kind === "festival-counter" && festivalDayToday(g.day.clock.day))
  )
    return () => ({ kind: "festival-action", service });
  if (ctx.mapId === CAVE_MAP) return () => ({ kind: "cave", service: kind });
  if (kind === "furnace")
    return () =>
      g.furnace.gifted ? open("furnace") : say("Nothing is here yet.");
  return undefined;
}

/**
 * What the Action button would do on a tile: the words for the prompt (note 148)
 * and the rule that does it. One chain decides both, so the prompt cannot lie.
 * Finding the target changes nothing; only `run` does.
 */
export interface ActionTarget {
  /** Undefined where nothing is worth saying (nothing there, or only eating). */
  words?: string;
  run: () => ActionIntent;
}

const target = (
  words: string | undefined,
  run: () => ActionIntent,
): ActionTarget => ({ ...(words ? { words } : {}), run });

/** What a tile's Action is called, as player `by`. Undefined when it would do nothing. */
export function actionWords(
  g: GameState,
  by: PlayerId,
  ctx: ActionContext,
  held: Held,
  aim: { x: number; y: number },
): string | undefined {
  return asPlayer(g, by, () => actionTarget(g, ctx, held, aim.x, aim.y).words);
}

const lower = itemWords;

/** A counter or a fixture by its kind; anything not listed is "Look". */
function serviceWords(
  g: GameState,
  ctx: ActionContext,
  service: Service,
  x: number,
  y: number,
): string {
  const { kind } = service;
  // Neither is there before the cave is for mushrooms: no words, so nothing is offered.
  if (
    (kind === "mushroom-box" && g.cave.choice !== "mushrooms") ||
    (kind === "cave-dehydrator" && !hasCaveDehydrator(g))
  )
    return "";
  if (kind === "hall") return roomWords(g, service.id);
  if (kind === LANTERN_BOX) return LANTERN_WORDS;
  if (kind === "mushroom-box") {
    const box = g.cave.boxes[Number(service.id.split("-")[1]) - 1];
    return box?.ready ? "Pick mushrooms" : "Look at the box";
  }
  if (kind === "cave-dehydrator")
    return caveDehydratorDone(g) ? "Take dried goods" : "Use the dehydrator";
  if (ctx.mapId === CAVE_MAP && g.cave.fruitAt(x, y)) return "Pick fruit";
  return SERVICE_WORDS[kind] ?? (furnStandStock(kind) ? "Shop" : "Look");
}

const SERVICE_WORDS: Record<string, string> = {
  [CART_KIND]: "Take the cart",
  "market-stall": "Shop",
  shop: "Shop",
  [SEWING_SERVICE]: "Sew",
  [DYE_POTS_SERVICE]: "Dye clothes",
  "herb-stall": "Shop",
  "fisher-shop": "Shop",
  "pin-stall": "Shop",
  "rain-seller": "Shop",
  trader: "Shop",
  hermit: "Talk to the hermit",
  [PACK_STAND]: "Look at the backpack",
  [SPIRIT_STATUE]: "Touch the statue",
  [SHRINE_SERVICE]: "Look at the shrine",
  "board-news": "Read the board",
  requests: "Read the requests",
  orders: "Read the orders",
  ledger: "Read the ledger",
  "weather-glass": "Read the glass",
  "counter-library": "Visit the library",
  [LEVER_KIND]: "Pull the lever",
  bin: "Open the shipping bin",
  "ore-bin": "Ship ore",
  mailbox: "Read the mail",
  trainer: "Look at the weapons",
  smith: "See the smith",
  smithy: "Use the smithy",
  carpenter: "See the carpenter",
  cooking: "Cook",
  furnace: "Use the furnace",
  lift: "Use the lift",
  stairs: "Take the stairs",
  [COVE_TREASURE]: "Open the chest",
  "camp-chest": "Open the camp chest",
  "hedge-chest": "Open the chest",
  festival: "Join the festival",
};

const LANTERN_WORDS = "Play at the lantern box";

/** A cave tile with no service: only a bat fruit is worth a word. */
const caveFloorWords = (g: GameState, x: number, y: number) =>
  g.cave.fruitAt(x, y) ? "Pick fruit" : undefined;

/** The pond's own rule in words. */
function pondWords(pond: PlacedItem, held: string | undefined): string {
  const step = pondStep(pond, held);
  if (step === "quest") return `Give ${lower(held!)} to the pond`;
  if (step === "fish") return `Put ${lower(held!)} in the pond`;
  return step === "product" ? "Take the goods" : "Look at the pond";
}

function actionTarget(
  g: GameState,
  ctx: ActionContext,
  held: Held,
  x: number,
  y: number,
): ActionTarget {
  const { map, mapId } = ctx;
  // Aldreth's note trail (note 113).
  if (atTrail(g, mapId, x, y))
    return target("Look", () => {
      const trail = trailAction(g, mapId, x, y, held)!;
      return trail.kind === "note"
        ? open("mailbox", { read: trail.id })
        : open("dialogue", { name: "", text: trail.text });
    });
  // The carved stones and the library's page shelf (note 144).
  const carving = inscriptionAt(mapId, x, y);
  if (carving)
    return target("Read the carving", () =>
      open("dialogue", { name: "Carving", text: inscriptionLine(carving) }),
    );
  if (isPageShelf(mapId, x, y))
    return target("Read the pages", () => open("lore", {}));
  if (doorstopAt(g, mapId, x, y))
    return target("Look", () =>
      open("dialogue", { name: DOORSTOP.name, text: DOORSTOP.text }),
    );
  // The bench, the hopper, the incubator and the heater of the coop and barn (note 167).
  const room = roomPress(
    g,
    map,
    mapId,
    x,
    y,
    held.kind === "item" ? held.id : undefined,
  );
  if (room) return target(room.words, () => ({ kind: "animal-room" }));
  const service = map.serviceAt(x, y);
  // A signpost says where the ways lead. The farm's one carries the festival notice too; a
  // signpost that is the way home from a festival keeps that job.
  const post =
    !service || service.kind === "festival"
      ? signpostText(map, x, y)
      : undefined;
  if (post)
    return target("Read the signpost", () => {
      const { day, minutes } = g.day.clock;
      const notice =
        service && festivalDayToday(day)
          ? `  ${festivalSignLine(day, minutes)}`
          : "";
      return open("dialogue", { name: "", text: post + notice });
    });
  // Nothing stands there now: no prompt, and Action says why (note 148).
  const lookWords = (): string | undefined =>
    service && serviceThere(g, service.kind, service.id)
      ? serviceWords(g, ctx, service, x, y)
      : undefined;
  const shut = service ? counterShutLine(g, mapId, service.kind) : "";
  if (shut) return target("Try the counter", () => say(shut));
  if (service) {
    const visit = () => {
      const sid = counterShopId(mapId, service.kind);
      if (sid) g.guide.visitShop(sid);
    };
    const done = serviceAction(g, ctx, service);
    if (done)
      return target(lookWords(), () => {
        visit();
        return done();
      });
    if (ctx.ladderAt(x, y))
      return target("Climb down", () => (visit(), { kind: "descend" }));
    return target(lookWords(), () => {
      visit();
      return open(
        service.kind,
        service.kind === "hall" ? { room: service.id } : undefined,
      );
    });
  }
  if (mapId === CAVE_MAP)
    return target(caveFloorWords(g, x, y), () => ({ kind: "cave" }));
  if (ctx.ladderAt(x, y))
    return target("Climb down", () => ({ kind: "descend" }));
  const fire = fireTarget(g, mapId, x, y);
  if (fire) return fire;
  const indoor = g.indoorMachines.get(x, y, mapId);
  if (indoor)
    return target(machineWords(g, indoor), () =>
      reported(collectMachine(g, x, y, undefined, mapId)),
    );
  const cask = g.casks.at(x, y, mapId) ? g.casks.get(x, y, mapId) : undefined;
  if (cask)
    // Action reads a cask and takes a gold good out. Taking one out early is
    // the axe or pickaxe's job, so a stray press never resets the ageing.
    return target(
      cask.job && caskDone(g, cask)
        ? `Take ${lower(cask.job.item)}`
        : "Check the cask",
      () => {
        if (!cask.job) return reported({ ok: false, reason: "cask empty" });
        if (!caskDone(g, cask)) return note(caskStatus(g, x, y, mapId));
        return reported(collectCask(g, x, y, mapId));
      },
    );
  if (isFarmMap(mapId) && packWaiting(g, x, y))
    return target("Take the battery pack", () => reported(takePack(g, x, y)));
  const pot = g.pots.get(mapId, x, y);
  if (pot)
    return target(pot.catch ? "Empty the pot" : "Check the pot", () =>
      reported(collectPot(g, mapId, x, y, rngOf(g))),
    );
  if (g.chests.at(mapId, x, y))
    return target("Open the chest", () =>
      open("chest", { mapId, x, y }, "chest.open"),
    );
  if (isHouseMap(mapId)) {
    const piece = g.furniture.at(mapId, x, y);
    // A dresser opens its screen (note 169); the axe or pickaxe takes an empty one up.
    if (isDresser(piece))
      return target("Open the dresser", () =>
        open("dresser", { mapId, x, y }, "chest.open"),
      );
    if (piece === LANTERN_BOX)
      return target(LANTERN_WORDS, () => open(LANTERN_BOX));
    if (furnitureById(piece)?.station === "workbench")
      return target("Use the workbench", () =>
        open("crafting", { bench: { mapId, x, y } }),
      );
    if (furnitureById(piece)?.catalogueBook)
      return target("Read the catalog", () =>
        open("catalogue", { style: catalogueStyleOf(piece) ?? "brimmer" }),
      );
    if (piece === MIRROR)
      return target("Look in the mirror", () => open("mirror"));
    if (piece === ORIEL_TRUNK && trunkClosed(g))
      return target("Open Oriel's trunk", () =>
        openTrunk(g)
          ? open(
              "dialogue",
              { name: "Oriel's trunk", text: TRUNK_LINE },
              "chest.open",
            )
          : say(TRUNK_FULL),
      );
    if (isHearth(piece))
      return target(
        g.furniture.pieceAt(mapId, x, y)?.lit
          ? "Put out the hearth"
          : "Light the hearth",
        () => {
          toggleHearth(g, mapId, x, y);
          return note(
            g.furniture.pieceAt(mapId, x, y)?.lit
              ? "You light the hearth."
              : "You put out the hearth.",
          );
        },
      );
    const seat = seatAt(g, mapId, x, y);
    if (seat) return target("Sit", () => ({ kind: "sit", ...seat }));
    const table = g.furniture.pieceAt(mapId, x, y);
    const lift = (): ActionTarget =>
      target(`Pick up ${lower(piece!)}`, () =>
        reported(pickUpBedChecked(g, mapId, x, y)),
      );
    if (furnitureById(piece)?.kind === "table" && table) {
      if (table.item)
        return target(`Take ${lower(table.item)}`, () =>
          reported(takeFromTable(g, mapId, x, y)),
        );
      if (held.kind === "item" && !furnitureById(held.id))
        return target(`Put ${lower(held.id)} down`, () => {
          const put = putOnTable(g, mapId, x, y, held.id);
          return put.ok || put.reason !== "that cannot go on a table"
            ? reported(put)
            : reported(pickUpBedChecked(g, mapId, x, y));
        });
    }
    if (piece) return lift();
  }
  // The animal gate of the coop or barn: Action on its tiles opens or shuts it (note 140 ruling 4).
  const gate = isFarmMap(mapId) ? gateAt(g, mapId, x, y) : undefined;
  if (gate)
    return target(
      `${g.animals.gates[gate] ? "Shut" : "Open"} the ${gate} gate`,
      () => {
        toggleGate(g, gate);
        return {
          kind: "message",
          text: gateLine(g, gate),
          kindOfLine: "news",
          cue: g.animals.gates[gate] ? "door.open" : "door.close",
        };
      },
    );
  const pond = isFarmMap(mapId) ? pondCovering(g, x, y) : undefined;
  if (pond) {
    const item = held.kind === "item" ? held.id : undefined;
    return target(pondWords(pond, item), () => {
      const r = pondUse(g, pond, item);
      // Nothing to put in, take or give: the pond menu shows how it stands.
      return r.ok && r.item === undefined
        ? open("pond", { x: pond.x, y: pond.y })
        : reported(r);
    });
  }
  // Berries hang in the village too, which has no ground of its own to pick from (note 152).
  if (berryBushAt(g, mapId, x, y))
    return target("Shake the bush", () => ({
      kind: "act",
      result: shakeBush(g, mapId, x, y),
    }));
  const words = actWords(g, map, x, y);
  return target(
    words ??
      (ringAt(g, mapId, x, y) && !g.farm.plotAt(x, y)?.crop
        ? "Step into the ring"
        : undefined),
    () => harvestOrEat(g, ctx, held, x, y),
  );
}

/** A campfire or brazier under the tile (note 129). */
function fireTarget(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): ActionTarget | undefined {
  const fire = lightAt(g, mapId, x, y);
  if (!fire || !isHandLit(fire.id)) return undefined;
  return target(
    fire.state?.lit === true ? "Put out the fire" : "Light the fire",
    () => {
      toggleFire(g, mapId, x, y);
      const on = lightAt(g, mapId, x, y)?.state?.lit === true;
      return note(fireLine(fire.id, on));
    },
  );
}

function machineWords(g: GameState, m: PlacedMachine): string {
  return m.job && jobDone(g, m)
    ? `Take ${lower(m.job.output)}`
    : `Check the ${lower(m.id)}`;
}

/** The last link: shake, pick or harvest, else the fairy ring, else eat the held food. */
function harvestOrEat(
  g: GameState,
  ctx: ActionContext,
  held: Held,
  x: number,
  y: number,
): ActionIntent {
  const { map, mapId } = ctx;
  const cropHere = !!g.farm.plotAt(x, y)?.crop;
  const result = act(g, map, x, y);
  // Anything standing on the ring's tile has had its Action above: the ring takes only what is left.
  if (!result.ok && result.reason === NOTHING_TO_ACT_ON && !cropHere)
    if (ringAt(g, mapId, x, y)) return { kind: "fairy-ring" };
  if (!result.ok && result.reason === NOTHING_TO_ACT_ON)
    if (held.kind === "item" && isTravelItem(held.id))
      return { kind: "travel", item: held.id };
  if (!result.ok && result.reason === NOTHING_TO_ACT_ON)
    return held.kind === "item" && itemById(held.id)?.energy !== undefined
      ? { kind: "eat" }
      : { kind: "none" };
  const cue = sfxForAct(result, cropHere);
  return cue ? { kind: "act", result, cue } : { kind: "act", result };
}
