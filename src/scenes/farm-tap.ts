import { LANTERN_BOX } from "../core/lanternbox";
import { reasonText } from "../core/tools";
import { PAINTED_FLOWER } from "../core/goods";
import { paintedFlowerAt } from "./art-terrain";
import { lotAt } from "./art-village";
import { keeperUnder, talksAcross } from "../core/counters";
import { barnBlocks, coopBlocks } from "../core/animals";
import { deckGroundY } from "../core/decklift";
import Phaser from "phaser";
import { giftable, presentAt } from "../core/townfolk";
import { headTop } from "./farm-walkers";
import { SHOPS } from "../core/villagers";
import { findTool, heldAt, isLiftTool } from "../core/toolbar";
import { isHouseMap } from "../core/house";
import { MIRROR } from "../core/mirror";
import { learn } from "../core/lessons";
import { loreAt } from "../core/lore";
import { worldTip } from "../core/croptip";
import { cropOfSeed, itemById } from "../core/items";
import { fertilizerById } from "../core/fertilizer";
import { MIXED_SEED } from "../core/weeds";
import { facingFrom, tileOf, type Vec } from "../core/movement";
import { isLongPress } from "../core/tipanchor";
import { tapIsAction } from "../core/controlschemes";
import {
  nearestBank,
  nearestReach,
  planTap,
  planUse,
  type TapPlan,
} from "../core/pathing";
import { rodById } from "../core/fishing";
import { isWeapon } from "../core/combat";
import { isFarmMap } from "../core/farmtypes";
import { isWalkThrough } from "../core/doorstep";
import { tapPick, tapUse } from "../core/tapuse";
import { isTravelItem } from "../core/travel";
import { travelBy } from "./farm-travel";
import { isTapperItem } from "../core/tapper";
import { swapsOnTap } from "../core/chests";
import { isDresser } from "../core/furniture";
import { DEV_SPEED, PLAYER, SPEED } from "./farm-consts";
import { creatureTileTest } from "./farm-creatures";
import { atWater, fightState } from "./farm-combat";
import { petAtTile } from "./farm-pet";
import { roomThing, roomThingUnder } from "./farm-room";
import {
  animalAction,
  animalBesidePlayer,
  animalIdAtPoint,
  animalIdAtTile,
  animalNextTile,
  settleAnimal,
} from "./farm-animals";
import type { FarmScene } from "./FarmScene";

// Tap-to-move and tap input of the farm scene, moved out of FarmScene.ts
// (note 106, step 6). Each function takes the scene as its first argument.

/** A place on the screen: a pointer, or where one was. */
interface ScreenSpot {
  x: number;
  y: number;
}

/** The tile under a screen point, in the world. */
export function tileAtPointer(farm: FarmScene, p: ScreenSpot): Vec {
  const ts = farm.map.tileSize;
  const w = farm.cameras.main.getWorldPoint(p.x, p.y);
  const y = deckGroundY(farm.map, w.x, w.y);
  return onStep(farm, { x: Math.floor(w.x / ts), y: Math.floor(y / ts) });
}

/** The step of a way out indoors is drawn a tile under it, in the wall: a click on it means the way out (player n24). */
function onStep(farm: FarmScene, tile: Vec): Vec {
  if (farm.openAir || farm.floorState || !farm.map.isBlocked(tile.x, tile.y))
    return tile;
  const dx = [0, -1, 1].find((d) => farm.map.exitAt(tile.x + d, tile.y - 1));
  return dx === undefined ? tile : { x: tile.x + dx, y: tile.y - 1 };
}

/** Something a tap can act on: a thing that blocks the way, or a door. */
export function tapObject(farm: FarmScene, x: number, y: number): boolean {
  if (
    farm.map.isBlocked(x, y) &&
    !farm.map.serviceAt(x, y) &&
    !loreAt(farm.mapId, x, y) &&
    !mirrorAt(farm, { x, y }) &&
    !roomThing(farm, { x, y })
  )
    return false;
  return true;
}

/** How far a counter runs on beside the tile that serves. */
const COUNTER = 3;

/** How far along it a counter is looked for from behind. */
const DESK = 5;

/** The shop keeper at a counter whose head a tap is just over, when the tile has nothing else and nobody on it. */
function keeperBelow(farm: FarmScene, tile: Vec, tap: Vec) {
  const { x, y } = tile;
  if (
    farm.map.exitAt(x, y) ||
    farm.map.serviceAt(x, y) ||
    loreAt(farm.mapId, x, y) ||
    mirrorAt(farm, tile) ||
    roomThingUnder(farm, tile) ||
    presentAt(farm.villagers, x, y) ||
    presentAt(farm.villagers, x, y + 1)
  )
    return undefined;
  const keepers = farm.villagers.flatMap((v) => {
    const s = farm.villagerSprites.get(v.id);
    if (!s?.box.visible || v.lying || v.ahead) return [];
    if (!SHOPS.some((shop) => shop.keeper === v.id) || !deskOf(farm, v))
      return [];
    const body = s.box.getBounds();
    return [{ v, x: body.centerX, top: body.bottom - headTop(s.box) }];
  });
  return keeperUnder(keepers, tap)?.v;
}

/** How far up a door's or shelf's picture stands over its own tile. */
const TALL = 3;

/**
 * The tile a tap means (note 148). A name tag stands for its place; the upper part of a tall door, shelf or sign
 * for the tile at its foot; a keeper behind a counter for the counter. Anything else is the tile under the finger.
 */
export function tapMeant(farm: FarmScene, p: ScreenSpot, tile: Vec): Vec {
  meantId = undefined;
  across = through = undefined;
  const w = farm.cameras.main.getWorldPoint(p.x, p.y);
  const me = tileOf(farm.pos, PLAYER, farm.map.tileSize);
  const tag = farm.labelTags.find(
    (t) => t.o.visible && t.o.alpha > 0.6 && t.o.getBounds().contains(w.x, w.y),
  );
  const inTag =
    tag &&
    tile.x >= tag.rect.x &&
    tile.x < tag.rect.x + tag.rect.w &&
    tile.y >= tag.rect.y &&
    tile.y < tag.rect.y + tag.rect.h;
  // The furnace's name hung over the house door: a door or counter right under the finger wins from a neighbour's name.
  // A door or a board stands two tiles tall.
  const place = (x: number, y: number) =>
    farm.map.exitAt(x, y) ?? farm.map.serviceAt(x, y);
  const under =
    place(tile.x, tile.y) ??
    (farm.walkBlocked(tile.x, tile.y) ? place(tile.x, tile.y + 1) : undefined);
  // A person in front of their own door: a finger on them means them, not the name of the house (note 148).
  const figure = personAtPoint(farm, w.x, w.y);
  const above =
    figure || tag ? undefined : keeperBelow(farm, tile, { x: w.x, y: w.y });
  const person = figure ?? above;
  const onThem = !!above || (!!person && onFigure(farm, person.id, w.x, w.y));
  if (tag && !onThem && (inTag || !under)) {
    // The nearest tile of the place, so an exit at the map's edge is walked out of.
    const near = (v: number, from: number, size: number) =>
      Math.max(from, Math.min(from + size - 1, v));
    return {
      x: near(me.x, tag.rect.x, tag.rect.w),
      y: near(me.y, tag.rect.y, tag.rect.h),
    };
  }
  const counter = (x: number, y: number) => farm.map.serviceAt(x, y);
  // Behind the counter, beside its keeper, the prompt says "Talk to": there a tap means the person (player m14).
  const beside = (v: Vec) => Math.abs(v.x - me.x) + Math.abs(v.y - me.y) <= 1;
  for (const dy of [0, 1]) {
    const there = presentAt(farm.villagers, tile.x, tile.y + dy);
    if (there && !beside({ x: tile.x, y: tile.y + dy })) {
      const who = person ?? there;
      // A friend of the keeper who stands there too sells nothing: a tap on them is a word with them, over the counter
      // (note 148, player n13: five people to greet, and two of them only opened the shop).
      const visits =
        !SHOPS.some((s) => s.keeper === who.id) && !saidAll(farm, who.id);
      const over = visits ? deskOf(farm, who) : undefined;
      if (over) {
        across = { id: who.id, ...over };
        return over;
      }
      for (const down of [1, 2])
        for (const dx of [0, -1, 1]) {
          const at = { x: tile.x + dx, y: tile.y + dy + down };
          if (counter(at.x, at.y) && farm.walkBlocked(at.x, at.y)) return at;
        }
    }
  }
  // A person is taller than their tile and has a name over them: both mean the person (note 148).
  // A name may hang over the way down or a door behind them: the place under the finger wins from a mere name.
  const onPlace = farm.map.exitAt(tile.x, tile.y) || counter(tile.x, tile.y);
  if (person && (onThem || !onPlace)) {
    // A keeper who has had their talk today, and is offered nothing, is there to sell (player 30).
    const said = saidAll(farm, person.id);
    // Nor is one behind their counter walked round to: the farmer stood hidden behind them, with only a chat on offer
    // (player n21). A present in the hand still goes round.
    const sells =
      SHOPS.some((s) => s.keeper === person.id) &&
      !beside(person) &&
      !presentFor(farm, person.id);
    const desk = (said || sells) && deskOf(farm, person);
    if (desk) return desk;
    // Nor does one who stands in the way out keep the farmer in, their talk done (player n15).
    const out = said && wayOutAt(farm, person);
    if (out) return (through = out);
    meantId = person.id;
    return { x: person.x, y: person.y };
  }
  // The bench, the hopper and the incubator stand up the wall over their tile (note 167).
  const thing = roomThingUnder(farm, tile);
  if (thing) return thing;
  // A long counter is a counter to its very end: beside its two middle tiles a tap led round behind it (player 29).
  // Not beside a door: the board by the store took every tap on the door (note 148).
  const byDoor = [-1, 0, 1].some((dx) => farm.map.exitAt(tile.x + dx, tile.y));
  if (!byDoor && !counter(tile.x, tile.y) && farm.walkBlocked(tile.x, tile.y))
    for (const way of [-1, 1])
      for (let n = 1; n <= COUNTER; n++) {
        const at = { x: tile.x + n * way, y: tile.y };
        if (!farm.walkBlocked(at.x, at.y)) break;
        const kind = counter(at.x, at.y)?.kind;
        // Counters are served from two tiles side by side, or have a keeper who answers.
        if (
          kind &&
          (talksAcross(kind) || counter(at.x + way, at.y)?.kind === kind)
        )
          return at;
      }
  // The floor behind a counter, tapped from in front of it, means the counter: the farmer walked round behind (player n1).
  if (me.y > tile.y + 1 && !farm.walkBlocked(tile.x, tile.y)) {
    const desk = deskOf(farm, tile);
    const kept = farm.villagers.some(
      (v) => v.y === tile.y && Math.abs(v.x - tile.x) <= DESK,
    );
    if (kept && desk?.y === tile.y + 1) return desk;
  }
  // A hall shelf is on the wall, but its scroll hangs down over the floor tile in front of it.
  if (
    counter(tile.x, tile.y - 1)?.kind === "hall" &&
    !counter(tile.x, tile.y) &&
    !farm.walkBlocked(tile.x, tile.y)
  )
    return { x: tile.x, y: tile.y - 1 };
  // A lantern box at home stands two tiles over its foot: a tap on its screen means the box, not the floor behind.
  for (const dy of [1, 2])
    if (
      farm.state.furniture.at(farm.mapId, tile.x, tile.y + dy) === LANTERN_BOX
    )
      return { x: tile.x, y: tile.y + dy };
  // The coop and the barn are not in the map's own walls, but their doors stand as tall as any.
  const wall =
    coopBlocks(farm.state, farm.mapId, tile.x, tile.y) ||
    barnBlocks(farm.state, farm.mapId, tile.x, tile.y);
  if (
    !farm.walkBlocked(tile.x, tile.y) ||
    (!wall && tapObject(farm, tile.x, tile.y))
  )
    return tile;
  for (let dy = 1; dy <= TALL; dy++) {
    const y = tile.y + dy;
    if (farm.map.exitAt(tile.x, y) || counter(tile.x, y))
      return { x: tile.x, y };
    if (!farm.walkBlocked(tile.x, y)) break;
  }
  // A doorway is drawn wider than the one tile that is it: the jamb or the rubble beside it means the door too.
  for (const dx of [-1, 1])
    for (let dy = 0; dy <= TALL; dy++) {
      const at = { x: tile.x + dx, y: tile.y + dy };
      if (!farm.walkBlocked(tile.x, at.y)) break;
      if (farm.map.exitAt(at.x, at.y)) return at;
    }
  return wayOutNear(farm, tile) ?? shopFront(farm, tile) ?? tile;
}

/** How far above its door a building's front reaches; higher up is roof. */
const FRONT = 3;

/**
 * The door of the building whose front was tapped: window, wall or counter painted on it. A tap there only walked up to
 * the wall and said nothing (note 148, player m1). At home the farmer often works beside the walls, so not there.
 */
function shopFront(farm: FarmScene, tile: Vec): Vec | undefined {
  if (!farm.openAir || isFarmMap(farm.mapId)) return undefined;
  const lot = lotAt(farm.mapId, tile.x, tile.y);
  if (!lot || !farm.walkBlocked(tile.x, tile.y)) return undefined;
  const door = farm.map.exits.find(
    (e) =>
      e.x >= lot.x &&
      e.x < lot.x + lot.w &&
      e.y >= lot.y &&
      e.y < lot.y + lot.h &&
      tile.y <= e.y &&
      e.y - tile.y <= FRONT,
  );
  return door && { x: door.x, y: door.y };
}

/** The person the last tap was on, for two who share a tile. */
let meantId: string | undefined;
/** The person the last tap was on, over the counter on this tile. */
let across: ({ id: string } & Vec) | undefined;
/** The way out the last tap was on, past whoever stands in it. */
let through: Vec | undefined;

/** The way out of a building that someone stands in, or right in front of. */
function wayOutAt(farm: FarmScene, { x, y }: Vec): Vec | undefined {
  if (farm.openAir) return undefined;
  for (const down of [0, 1]) {
    const e = farm.map.exitAt(x, y + down);
    if (e && isWalkThrough(farm.state, farm.map, farm.mapId, e))
      return { x, y: y + down };
  }
  return undefined;
}

/** True when the last click or tap was on someone to speak to over a counter: its own tile would open the shop. */
export const meantAcross = (): boolean => !!across;

/** The person a tap on this tile means. */
function personMeant(farm: FarmScene, tile: Vec): string | undefined {
  if (across && sameTile(across, tile)) return across.id;
  if (through && sameTile(through, tile)) return undefined;
  const meant = farm.villagers.find((v) => v.id === meantId);
  if (meant && meant.x === tile.x && meant.y === tile.y) return meant.id;
  return presentAt(farm.villagers, tile.x, tile.y)?.id;
}

/** The counter a person stands behind. */
function deskOf(farm: FarmScene, who: Vec): Vec | undefined {
  for (const down of [1, 2]) {
    const y = who.y + down;
    if (!farm.walkBlocked(who.x, y)) continue;
    // Along the counter to the tile that serves: the keeper may stand at its other end (player n1).
    for (const way of [-1, 1])
      for (let n = 0; n <= DESK && farm.walkBlocked(who.x + n * way, y); n++)
        if (farm.map.serviceAt(who.x + n * way, y))
          return { x: who.x + n * way, y };
  }
  return undefined;
}

/** Whether the thing in the hand could be given to this person today. */
function presentFor(farm: FarmScene, id: string): boolean {
  const { friendship, day } = farm.state;
  const held = heldAt(farm.state, farm.selected);
  return (
    held.kind === "item" &&
    giftable(held.id) &&
    friendship.canGift(id, day.clock.day)
  );
}

/** Whether a tap on this person would get neither a new word nor a gift out of the hand. */
function saidAll(farm: FarmScene, id: string): boolean {
  const { friendship, day } = farm.state;
  return friendship.talkedOn(id, day.clock.day) && !presentFor(farm, id);
}

/**
 * The person within reach whose figure the mouse rests on. The prompt and the Use key mean them, as a click does
 * (note 150: the prompt named the neighbor of the person under the pointer).
 */
export function personPointed(farm: FarmScene): string | undefined {
  const p = farm.input.activePointer;
  if (!farm.mouseAim || p.wasTouch) return undefined;
  farm.wantedId = undefined;
  const w = farm.cameras.main.getWorldPoint(p.x, p.y);
  const who = personAtPoint(farm, w.x, w.y);
  if (!who || !onFigure(farm, who.id, w.x, w.y)) return undefined;
  const me = tileOf(farm.pos, PLAYER, farm.map.tileSize);
  return Math.max(Math.abs(who.x - me.x), Math.abs(who.y - me.y)) <= 1
    ? who.id
    : undefined;
}

/** Whether a world point is on a person's own figure, not only on their name. */
function onFigure(farm: FarmScene, id: string, x: number, y: number): boolean {
  const s = farm.villagerSprites.get(id);
  const body = s?.box.getBounds();
  // Someone walking has gone on a step by the time the finger is up.
  const give = farm.villagers.find((v) => v.id === id)?.ahead ? 14 : 8;
  return (
    !!body &&
    Math.abs(x - body.centerX) <= give &&
    y >= body.bottom - headTop(s!.box) - HEAD_ROOM &&
    y <= body.bottom + 4
  );
}

/** How far over a head, in pixels, a tap still means the person. */
const HEAD_ROOM = 3;

/**
 * The person whose figure is under a world point. Of two within reach the one nearer the pointer, side to side; where
 * that is near enough even, the one the prompt names, and then the one drawn in front (note 150: Tilda was named, and
 * the click went to Fitch beside her).
 */
function personAtPoint(farm: FarmScene, x: number, y: number) {
  const far = (v: { id: string }) =>
    Math.floor(Math.abs(x - (farm.villagerSprites.get(v.id)?.box.x ?? x)) / 6);
  const prompt = farm.actionPrompt();
  const named = prompt?.person
    ? presentAt(farm.villagers, prompt.tile.x, prompt.tile.y)?.id
    : undefined;
  return farm.villagers
    .filter((v) => {
      const s = farm.villagerSprites.get(v.id);
      if (!s?.box.visible || v.lying) return false;
      const body = s.box.getBounds();
      // The cell is wider than the figure in it. Someone walking has gone on a step by the time the finger is up.
      const give = v.ahead ? 20 : 8;
      // The cell is taller than most people too: the air over a head belongs to whoever stands behind.
      const top = body.bottom - headTop(s.box) - HEAD_ROOM;
      return (
        Math.abs(x - body.centerX) <= give &&
        y >= top - (v.ahead ? 6 : 0) &&
        y <= body.bottom + (v.ahead ? 12 : 0)
      );
    })
    .sort(
      (a, b) =>
        far(a) - far(b) ||
        Number(b.id === named) - Number(a.id === named) ||
        b.y - a.y,
    )[0];
}

/** How far from a way out a tap on the trees, the wall or the dark beside it still means leaving. */
const WAY_OUT = 3;

/**
 * The way out a tap beside it means (note 148): at a map's edge the open tiles are few and half under the buttons, and
 * in a room the dark below the doorway is the natural place to tap. Only a tile that is good for nothing else counts.
 */
function wayOutNear(farm: FarmScene, tile: Vec): Vec | undefined {
  const { map } = farm;
  const edge = (at: number, size: number) =>
    Math.min(at, size - 1 - at) < WAY_OUT;
  let best: Vec | undefined;
  let far = WAY_OUT + 1;
  for (const e of map.exits) {
    if (!isWalkThrough(farm.state, map, farm.mapId, e)) continue;
    const at = {
      x: Math.max(e.x, Math.min(e.x + e.w - 1, tile.x)),
      y: Math.max(e.y, Math.min(e.y + e.h - 1, tile.y)),
    };
    // Outdoors only at the map's own edge: a shop's wall is not its door.
    if (
      farm.openAir &&
      !(edge(at.x, map.width) && edge(tile.x, map.width)) &&
      !(edge(at.y, map.height) && edge(tile.y, map.height))
    )
      continue;
    const d = Math.max(Math.abs(at.x - tile.x), Math.abs(at.y - tile.y));
    if (d < far) [best, far] = [at, d];
  }
  return best;
}

/** The can on a plant that is wet already only walks there, which reads as a miss: say why. */
function sayWatered(farm: FarmScene, p: ScreenSpot): void {
  const held = heldAt(farm.state, farm.selected);
  if (held.kind !== "tool" || held.tool !== "can" || !farm.growsHere) return;
  const t = tileAtPointer(farm, p);
  const plot = farm.store.soil.plotAt(t.x, t.y);
  if (!plot?.crop || !plot.wateredToday || farm.store.soil.isRipe(t.x, t.y))
    return;
  farm.message = "Already watered.";
  farm.render();
}

/** Plan a tap on a tile, or undefined when there is no route (red target). */
export function planAt(farm: FarmScene, tap: Vec): TapPlan | undefined {
  const ts = farm.map.tileSize;
  const route = (extra?: (x: number, y: number) => boolean) =>
    planTap(
      {
        width: farm.map.width,
        height: farm.map.height,
        blocked: (x, y) => farm.walkBlocked(x, y) || !!extra?.(x, y),
      },
      tileOf(farm.pos, PLAYER, ts),
      tap,
      (x, y) => tapObject(farm, x, y),
    );
  // Round resting creatures when it can; else straight through (pushing moves them aside).
  const around = creatureTileTest(farm);
  // Nor over a bed on the way to something else: stepping on it asks to end the day (note 148).
  // The same for a mine's ladders and other ways off the map: only a tap on one takes it (note 148, player m7).
  const inWay = (x: number, y: number): boolean =>
    (x !== tap.x || y !== tap.y) &&
    ((!farm.bedTile(tap) && farm.bedTile({ x, y })) || farm.wayAt(x, y));
  const plan =
    route((x, y) => !!around?.(x, y) || inWay(x, y)) ||
    (around && route(around)) ||
    route();
  if (plan && !plan.act && farm.map.exitAt(tap.x, tap.y)) plan.act = tap;
  return plan;
}

/** The animal the walking tap is for (A4d): on arrival the animal is wherever it is by then. */
let tapAnimal: number | undefined;

/** The animal a tap on the tile means: none when the pet is on it. */
function tapCreature(farm: FarmScene, tile: Vec): number | undefined {
  return petAtTile(farm, tile) ? undefined : animalIdAtTile(farm, tile);
}

/** The person the walking tap is for, and how often the way to them was planned again (note 148). */
interface TapPerson {
  id: string;
  again: number;
  /** The counter they are spoken to over. */
  over?: Vec | undefined;
}
let tapPerson: TapPerson | undefined;
const FOLLOW = 4;

/**
 * Beds waiting for the held can, hoe, seeds or fertilizer (note 148): taps on the next plants while the farmer still
 * walks to the first line up, and a finger drawn along a row lines up the whole row. `slot` is what they were tapped with.
 */
let work:
  | {
      slot: number;
      tiles: Vec[];
      last?: Vec;
      lastPick?: boolean;
      done: number;
      drawn?: boolean;
    }
  | undefined;
/** Beds tapped one at a time since the game began, until a finger is drawn along a row or the tip was given. */
let singles = 0;
let tipped = false;
/** So many single beds, then the tip that a row can be drawn (note 148, player m18: forty taps for forty plants). */
const TIP_AFTER = 2;
/** From so many beds drawn in one go the farmer says how many are done. */
const COUNT_FROM = 3;

/** What became of the beds worked with this in hand. */
function workedWord(held: ReturnType<typeof heldAt>): string {
  if (held.kind === "tool") return held.tool === "can" ? "watered" : "hoed";
  return held.kind === "item" && fertilizerById(held.id)
    ? "fertilized"
    : "sown";
}
/** A tap on a painted flower is mostly a walk, so it is answered once in a sitting. */
let flowerTold = false;
/** Walks by tap with the lights in view, and whether they have been followed: a tip after a few (note 148, player n11). */
let walks = 0;
let trailTold = false;
let trailAt = 0;
const TRAIL_TIP = 2;
/** "Tap" or "Click". */
const tapWord = (farm: FarmScene): string =>
  farm.controls.profile === "touch" ? "Tap" : "Click";
export const lightTip = (farm: FarmScene): string =>
  `${tapWord(farm)} one of the lights on the ground to walk the whole way.`;

/** Seconds walked by keys with nobody having said what a light is for. */
let keyWalk = 0;
const KEY_TIP_S = 8;
/** By keys the lights were followed on foot for days before a click on one was found (note 148, player n28). */
export function lightTipByKeys(farm: FarmScene, dt: number): void {
  if (trailTold || keyWalk > KEY_TIP_S || farm.controls.profile === "touch")
    return;
  if (keyWalk + dt > KEY_TIP_S) {
    if (farm.message || farm.shownLights().length === 0) return;
    farm.message = lightTip(farm);
    farm.render();
  }
  keyWalk += dt;
}

/** A finger or the mouse on one of the lights: the farmer sets off along them (`FarmScene.trailOn`). */
export function followLight(farm: FarmScene, tile: Vec, near = 0): boolean {
  const lit = farm
    .shownLights()
    .some(
      (t) => Math.max(Math.abs(t.x - tile.x), Math.abs(t.y - tile.y)) <= near,
    );
  if (!lit) return false;
  cancelTap(farm);
  farm.trailOn = true;
  farm.trailWait = 0;
  trailAt = farm.time.now;
  farm.tapMark = { ...tile, bad: false, walk: true, until: trailAt + 700 };
  if (!trailTold)
    farm.message = `You follow the lights. ${tapWord(farm)} anywhere to stop.`;
  trailTold = true;
  return true;
}
/** The finger that is down began on a bed, so drawing it on is work and not a walk. */
let drawing = false;
/** It began on something ripe or wild, so it only picks (note 148, player n3: a finger along ripe parsnips picked one). */
let picking = false;

/** True where a drawn finger picks: a ripe crop or a wild plant, with nobody standing on it. */
const picksAt = (farm: FarmScene, t: Vec): boolean =>
  farm.growsHere &&
  tapPick(farm.state, farm.map, t.x, t.y) &&
  !presentAt(farm.villagers, t.x, t.y) &&
  !petAtTile(farm, t) &&
  animalIdAtTile(farm, t) === undefined;

const sameTile = (a: Vec | undefined, b: Vec): boolean =>
  !!a && a.x === b.x && a.y === b.y;

/** True for what is worked bed by bed. A machine or a sprinkler is set down once, where the last tap says. */
function bedWork(held: ReturnType<typeof heldAt>): boolean {
  if (held.kind === "tool") return held.tool === "can" || held.tool === "hoe";
  return (
    held.kind === "item" &&
    (!!cropOfSeed(held.id) ||
      held.id === MIXED_SEED ||
      !!fertilizerById(held.id))
  );
}

/** Forget the beds in line: another map, or the player wants something else. */
export function dropWork(): void {
  work = undefined;
  drawing = picking = false;
}

/** True while a bed is being walked to or others wait their turn. */
const working = (farm: FarmScene): boolean =>
  farm.tapActUses || !!work?.tiles.length;

function lineUp(farm: FarmScene, tile: Vec): void {
  if (work?.slot !== farm.selected) {
    work = { slot: farm.selected, tiles: [], done: 0 };
  }
  if (sameTile(farm.tapAct, tile)) return;
  if (!work.tiles.some((t) => sameTile(t, tile))) work.tiles.push(tile);
}

/** The next bed in line, each frame: once the farmer stands still and the last swing is over. */
export function nextWork(farm: FarmScene): void {
  if (!work) return void farm.workMarks.clear();
  drawWork(farm);
  if (work.slot !== farm.selected) return void (work = undefined);
  if (farm.tapPath.length > 0 || farm.tapAct || farm.toolSwing.swinging) return;
  // Not while the finger still draws: walking moves the view, and the row slides out from under it.
  if (drawing && farm.tapDown && farm.input.activePointer.isDown) return;
  const held = heldAt(farm.state, farm.selected);
  const fits = (t: Vec) =>
    tapUse(farm.state, farm.map, held, t.x, t.y) === "use";
  // An empty can or no strength left: the farmer says so once, not at every bed.
  const { last } = work;
  // The same for a full backpack at the next thing to pick.
  const failed =
    !!last &&
    (work.lastPick
      ? picksAt(farm, last)
      : held.kind === "tool" &&
        !farm.map.isWater(last.x, last.y) &&
        fits(last));
  if (last && !failed && !work.lastPick && !farm.map.isWater(last.x, last.y))
    work.done++;
  work.last = undefined;
  const tile = failed ? undefined : work.tiles.shift();
  if (!tile) {
    // A drawn row was watered, and the player had not seen that it was.
    if (work.drawn && !failed && work.done >= COUNT_FROM)
      farm.message = `${work.done} beds ${workedWord(held)}.`;
    return void (work = undefined);
  }
  const pick = picksAt(farm, tile);
  if (!pick && !fits(tile)) return;
  const here = tileOf(farm.pos, PLAYER, farm.map.tileSize);
  const plan = planUse(
    {
      width: farm.map.width,
      height: farm.map.height,
      blocked: (x, y) => farm.walkBlocked(x, y),
    },
    here,
    tile,
  );
  if (!plan) return;
  work.last = tile;
  work.lastPick = pick;
  startRoute(farm, pick ? { ...plan, use: false } : plan, tile, false);
}

/** A faint square on each bed in line. */
function drawWork(farm: FarmScene): void {
  const g = farm.workMarks;
  g.clear();
  const ts = farm.map.tileSize;
  g.lineStyle(1, 0xffffff, 0.45);
  for (const t of work?.tiles ?? [])
    g.strokeRect(t.x * ts + 0.5, t.y * ts + 0.5, ts - 1, ts - 1);
}

/** Stop walking by route and forget what the last tap wanted. */
export function cancelTap(farm: FarmScene): void {
  dropWork();
  farm.trailOn = false;
  tapAnimal = undefined;
  tapPerson = undefined;
  farm.tapPath = [];
  farm.tapAct = undefined;
  farm.tapActUses = false;
  farm.tapSwinging = false;
  farm.tapStuckMs = 0;
}

/** Half the size, in world pixels, of the spot round a creature that a finger means it by. */
const CREATURE_TAP = 14;

/**
 * A tap on a creature takes the weapon in hand, as one on a rock takes the pickaxe: a tap on a stone had put it away
 * unseen, and the hoe met the next Gloop (note 148, player m9).
 */
function drawWeapon(farm: FarmScene, p: ScreenSpot): void {
  const foes = fightState(farm)?.creatures;
  if (!foes?.length || farm.state.combat.noCreatures) return;
  const held = heldAt(farm.state, farm.selected);
  if (held.kind === "item" && isWeapon(held.id)) return;
  const w = farm.cameras.main.getWorldPoint(p.x, p.y);
  const meant = foes.some(
    (c) =>
      Math.abs(c.x - w.x) <= CREATURE_TAP &&
      Math.abs(c.y - CREATURE_TAP / 2 - w.y) <= CREATURE_TAP,
  );
  const at = farm.state.inventory
    .save()
    .findIndex((s) => s !== null && isWeapon(s.id));
  if (meant && at >= 0) farm.select(at);
}

/**
 * Tap-to-move (note 27): tap a spot and the farmer walks there by the
 * shortest route; tap an object and the farmer walks beside it and acts,
 * with the right tool for a tree or rock. A tap on the tile beside the
 * farmer faces it and uses the held tool, for careful tilling and placing.
 * Holding a finger down makes the farmer follow it.
 */
export function initTapInput(farm: FarmScene): void {
  const mine = (
    p: Phaser.Input.Pointer,
    over?: Phaser.GameObjects.GameObject[],
  ): boolean =>
    !over?.length &&
    !farm.controls.claims?.(p) &&
    !farm.hud.covers(p.x, p.y) &&
    !farm.hud.onPrompt(p.x, p.y) &&
    !farm.leaving &&
    !farm.marching;
  const aimAtTap = (p: ScreenSpot, fresh: boolean, drawn = false): void => {
    if (fresh) drawing = picking = false;
    // The view moves off under a finger that is not up yet: that is still the tap.
    if (!fresh && farm.trailOn && farm.time.now - trailAt < 500) return;
    farm.trailOn = false;
    if (fresh) drawWeapon(farm, p);
    // With a sling held on a mine floor a tap shoots at the spot, no walking.
    if (fresh && farm.floorState && farm.slingHeld()) {
      const w = farm.cameras.main.getWorldPoint(p.x, p.y);
      cancelTap(farm);
      farm.keyAim();
      farm.tapShot = { x: w.x, y: w.y, until: farm.time.now + 300 };
      farm.use();
      return;
    }
    let tap = tileAtPointer(farm, p);
    if (fresh) tap = tapMeant(farm, p, tap);
    if (fresh && through) {
      const plan = planAt(farm, tap);
      cancelTap(farm);
      if (plan) return startRoute(farm, plan, tap, true);
    }
    // A finger on an animal's body means the animal, unless a person, a pick or a service is on the tile.
    // The pet wins even when an animal shares its tile.
    const w = farm.cameras.main.getWorldPoint(p.x, p.y);
    const creature =
      tapCreature(farm, tap) ??
      (fresh && !farm.map.serviceAt(tap.x, tap.y) && !tapHand(farm, tap)
        ? animalIdAtPoint(farm, w.x, w.y)
        : undefined);
    // In mid-step: go to the tile it is stepping onto.
    if (creature !== undefined) tap = animalNextTile(farm, creature) ?? tap;
    const here = tileOf(farm.pos, PLAYER, farm.map.tileSize);
    const dx = tap.x - here.x;
    const dy = tap.y - here.y;
    const beside = Math.abs(dx) + Math.abs(dy) === 1;
    const held = heldAt(farm.state, farm.selected);
    // A tap on the farmer's own tile gets off the horse, else eats the held
    // food (note 27, "Tap makes the Action button obsolete").
    if (fresh && dx === 0 && dy === 0) {
      if (farm.state.animals.mounted) {
        cancelTap(farm);
        return farm.getOff();
      }
      if (held.kind === "item" && itemById(held.id)?.energy !== undefined) {
        cancelTap(farm);
        return farm.eatHeld();
      }
      if (held.kind === "item" && isTravelItem(held.id)) {
        cancelTap(farm);
        return travelBy(farm, held.id);
      }
    }
    // Ripe crops and wild plants are picked one after the other, by taps or by a finger drawn over them. From open ground
    // only a ripe crop begins it: a walk past a flower stays a walk.
    if (
      picksAt(farm, tap) &&
      (fresh || drawing || farm.store.soil.isRipe(tap.x, tap.y))
    ) {
      if (fresh ? !work : !drawing) cancelTap(farm);
      if (!drawing) picking = drawing = true;
      lineUp(farm, tap);
      if (!fresh && work) work.drawn = true;
      return;
    }
    if (!fresh && picking) return;
    // A ripe crop, forage or fruit, or the horse, is picked by hand first.
    const hand = tapHand(farm, tap);
    // One rule (note 27): a soil-work item is used where it fits and the tap
    // only walks where it does not. Other items keep the old rule.
    const fit = hand
      ? "other"
      : tapUse(farm.state, farm.map, held, tap.x, tap.y, farm.mapId);
    // The letterbox stands on a tile one can walk over: a tap on it is still for the letters, not a walk.
    const stand =
      !!farm.map.serviceAt(tap.x, tap.y) && !farm.walkBlocked(tap.x, tap.y);
    const thing =
      hand ||
      stand ||
      (tapObject(farm, tap.x, tap.y) && farm.walkBlocked(tap.x, tap.y));
    const exit = !!farm.map.exitAt(tap.x, tap.y);
    // A tapper goes on a tree, whose tile is blocked (note 92).
    const tapper = held.kind === "item" && isTapperItem(held.id);
    // The prompt says "Tap", and the farmer stands in front of what it names: a tap on them does it (note 148).
    if (
      fresh &&
      dx === 0 &&
      dy === 0 &&
      fit !== "use" &&
      !hand &&
      farm.actionPrompt()
    ) {
      cancelTap(farm);
      return farm.action();
    }
    if (
      fit === "use" &&
      (tapper ||
        !farm.walkBlocked(tap.x, tap.y) ||
        farm.map.isWater(tap.x, tap.y))
    ) {
      if (bedWork(held)) {
        if (fresh) drawing = true;
        // One bed after the other, in the order they were touched (`nextWork`): a new one no longer drops the one being
        // walked to. A finger drawn on over the pond is not asking for water.
        // Water farther out than the bank is filled from the bank nearest to it (player 29).
        if (!farm.map.isWater(tap.x, tap.y)) {
          lineUp(farm, tap);
          if (fresh && !tipped && ++singles > TIP_AFTER) {
            tipped = true;
            farm.message = "Draw a finger along a row to do it in one go.";
          }
        } else if (fresh)
          lineUp(
            farm,
            nearestBank(
              {
                width: farm.map.width,
                height: farm.map.height,
                blocked: (x, y) => farm.walkBlocked(x, y),
              },
              here,
              tap,
              (x, y) => farm.map.isWater(x, y),
            )?.water ?? tap,
          );
        if (!fresh) {
          learn(farm.state, "row");
          tipped = true;
          if (work) work.drawn = true;
          // It came from open ground, where it was still a walk.
          if (!drawing && !farm.tapActUses) {
            farm.tapPath = [];
            farm.tapAct = undefined;
            farm.tapMark = undefined;
          }
          drawing = true;
        }
        return;
      }
      // A drag uses each new tile beside the farmer at once.
      if (beside) {
        cancelTap(farm);
        farm.keyAim();
        farm.facing = facingFrom({ x: dx, y: dy }, farm.facing);
        farm.tapMark = { ...tap, bad: false, until: farm.time.now + 300 };
        farm.use();
        return;
      }
      const grid = {
        width: farm.map.width,
        height: farm.map.height,
        blocked: (x: number, y: number) => farm.walkBlocked(x, y),
      };
      const plan = planUse(grid, here, tap);
      if (plan) return void startRoute(farm, plan, tap, false);
      cancelTap(farm);
      farm.tapMark = { ...tap, bad: true, until: farm.time.now + 700 };
      if (fresh) {
        farm.message = "No way there from here.";
        farm.render();
      }
      return;
    }
    const bed = bedWork(held) && farm.store.soil.plotAt(tap.x, tap.y);
    // A finger that begins on a bed, wet or dry, or comes to one, works beds: it does not lead the farmer off.
    if (!fresh && bed) drawing = true;
    if (!fresh && drawing) return;
    if (fresh && drawn && bed) return void (drawing = true);
    if (fresh) {
      // A second tap on a bed that is done already is a slip, not a wish to leave the rest.
      const done = fit === "walk" && farm.store.soil.plotAt(tap.x, tap.y);
      if (done && bedWork(held) && working(farm)) return;
      dropWork();
    }
    if (fresh && beside && (fit === "other" || thing || exit)) {
      // A tap beside the farmer: face it and use the held tool.
      cancelTap(farm);
      farm.keyAim();
      farm.facing = facingFrom({ x: dx, y: dy }, farm.facing);
      farm.tapMark = { ...tap, bad: false, until: farm.time.now + 300 };
      const person = personMeant(farm, tap);
      if (person) meetTapped(farm, { id: person, again: 0, over: across });
      else if (thing) actOn(farm, tap);
      else if (exit) farm.action();
      else farm.use();
      return;
    }
    if (
      fresh &&
      !thing &&
      !exit &&
      creature === undefined &&
      !personMeant(farm, tap)
    ) {
      if (followLight(farm, tap)) return;
      if (farm.trailTiles().length > 0 && !trailTold && ++walks === TRAIL_TIP)
        farm.message = lightTip(farm);
    }
    let plan = planAt(farm, tap);
    if (stand || (hand && !farm.walkBlocked(tap.x, tap.y))) {
      // Walk beside an open tile, then pick by hand (not use the held item).
      const beside = planUse(
        {
          width: farm.map.width,
          height: farm.map.height,
          blocked: (x, y) => farm.walkBlocked(x, y),
        },
        here,
        tap,
      );
      plan = beside ? { ...beside, use: false } : stand ? plan : undefined;
    }
    if (!plan && fresh) {
      // No way there: go as near as one can, and with the rod to the water's edge (note 148).
      const grid = {
        width: farm.map.width,
        height: farm.map.height,
        blocked: (x: number, y: number) => farm.walkBlocked(x, y),
      };
      const isWater = (x: number, y: number) => farm.map.isWater(x, y);
      const bank =
        isWater(tap.x, tap.y) && held.kind === "item" && rodById(held.id)
          ? nearestBank(grid, here, tap, isWater)
          : undefined;
      if (bank && bank.at.x === here.x && bank.at.y === here.y) {
        // On the bank already: turn to the water and cast.
        cancelTap(farm);
        farm.keyAim();
        farm.facing = facingFrom(
          { x: bank.water.x - here.x, y: bank.water.y - here.y },
          farm.facing,
        );
        farm.tapMark = { ...tap, bad: false, until: farm.time.now + 300 };
        farm.use();
        return;
      }
      const near = bank ? bank.water : nearestReach(grid, here, tap);
      // Open water is no thing to act on, so the way to it is planned as a use of the rod: walk there and cast.
      plan = near && (bank ? planUse(grid, here, near) : planAt(farm, near));
      if (
        farm.openAir &&
        held.kind === "tool" &&
        held.tool === "axe" &&
        farm.map.isBlocked(tap.x, tap.y) &&
        !isWater(tap.x, tap.y)
      )
        farm.message = reasonText(
          farm.map.isThickWoods(tap.x, tap.y)
            ? "woods too thick"
            : "not for wood",
        );
      if (plan) return void startRoute(farm, plan, near!, !bank);
    }
    if (!plan) {
      cancelTap(farm);
      farm.tapMark = { ...tap, bad: true, until: farm.time.now + 700 };
      // The red square is gone in a moment: a player tapped the river four times while an hour went by (note 148).
      if (fresh) {
        farm.message = "No way there from here.";
        farm.render();
      }
      return;
    }
    startRoute(farm, plan, tap, fit === "walk");
    if (
      fresh &&
      fit !== "use" &&
      !hand &&
      !thing &&
      !flowerTold &&
      farm.openAir &&
      paintedFlowerAt(tap.x, tap.y)
    ) {
      flowerTold = true;
      farm.message = PAINTED_FLOWER;
      farm.render();
    }
  };
  let last = "";
  const onDown = (
    p: Phaser.Input.Pointer,
    over: Phaser.GameObjects.GameObject[],
  ): void => {
    if (!mine(p, over)) return;
    farm.tapDown = true;
    const t = tileAtPointer(farm, p);
    if (p.wasTouch && worldTip(farm.state, farm.map, farm.mapId, t.x, t.y)) {
      // Wait: a held finger shows the tile's tip, a quick tap acts on it.
      pending = { at: farm.time.now, x: p.x, y: p.y };
      return;
    }
    if (heldAt(farm.state, farm.selected).kind === "tool") sayWatered(farm, p);
    // A finger that wobbles on the same tile is not a drag.
    last = `${t.x},${t.y}`;
    aimAtTap(p, true);
    drawnTo = { x: p.x, y: p.y };
  };
  const settle = (act: boolean, drawn = false): void => {
    const w = pending;
    pending = undefined;
    // Where the finger came down, not where a quick one has got to by now.
    if (w && act) {
      if (!drawn) sayWatered(farm, w);
      aimAtTap(w, true, drawn);
      drawnTo = { x: w.x, y: w.y };
    }
  };
  let pending: { at: number; x: number; y: number } | undefined;
  /** Where the finger was at the last look, to fill in what a quick one passed over. */
  let drawnTo: ScreenSpot | undefined;
  const onMove = (p: Phaser.Input.Pointer): void => {
    if (pending) {
      // A drag off the tile is a move, not a press.
      if (Math.hypot(p.x - pending.x, p.y - pending.y) > 12) settle(true, true);
      else return;
    }
    if (!farm.tapDown || !p.isDown || farm.hud.covers(p.x, p.y)) return;
    if (drawing && drawnTo) {
      const from = drawnTo;
      const far = Math.hypot(p.x - from.x, p.y - from.y);
      const steps = Math.ceil(far / (farm.cameras.main.zoom * 4));
      for (let i = 1; i < steps; i++)
        aimAtTap(
          {
            x: from.x + ((p.x - from.x) * i) / steps,
            y: from.y + ((p.y - from.y) * i) / steps,
          },
          false,
        );
      drawnTo = { x: p.x, y: p.y };
    }
    const t = tileAtPointer(farm, p);
    const k = `${t.x},${t.y}`;
    if (k === last) return;
    last = k;
    aimAtTap(p, false);
  };
  const onUp = (): void => {
    if (pending) settle(!isLongPress(farm.time.now - pending.at));
    farm.tapDown = false;
    last = "";
  };
  farm.input.on("pointerdown", onDown);
  farm.input.on("pointermove", onMove);
  farm.input.on("pointerup", onUp);
  farm.events.once("shutdown", () => {
    farm.input.off("pointerdown", onDown);
    farm.input.off("pointermove", onMove);
    farm.input.off("pointerup", onUp);
  });
}

/** True when a tap on the tile picks by hand: ripe crop, forage, fruit, or the horse. */
export function tapHand(farm: FarmScene, tile: Vec): boolean {
  // A tap on the mirror looks in it; the axe or pickaxe still takes it down (note 158).
  if (mirrorAt(farm, tile) && !isLiftTool(heldAt(farm.state, farm.selected)))
    return true;
  if (roomThing(farm, tile)) return true;
  if (presentAt(farm.villagers, tile.x, tile.y)) return true;
  if (petAtTile(farm, tile)) return true;
  if (animalIdAtTile(farm, tile) !== undefined) return true;
  if (farm.growsHere && tapPick(farm.state, farm.map, tile.x, tile.y))
    return true;
  const spot = farm.horseSpot();
  return (
    !farm.state.animals.mounted &&
    !!spot &&
    spot.x === tile.x &&
    spot.y === tile.y
  );
}

/**
 * True when a tap on the thing at this tile does what Action does, not what the
 * held tool does: the prompt of a tap scheme must not promise otherwise.
 */
export function tapActs(farm: FarmScene, tile: Vec): boolean {
  if (tapHand(farm, tile)) return true;
  const here = tileOf(farm.pos, PLAYER, farm.map.tileSize);
  if (tile.x === here.x && tile.y === here.y) return true;
  if (farm.map.exitAt(tile.x, tile.y)) return true;
  if (liftsDresser(farm, tile)) return false;
  const held = heldAt(farm.state, farm.selected);
  const blocked = farm.walkBlocked(tile.x, tile.y);
  if (!tapObject(farm, tile.x, tile.y) || !blocked) return false;
  // A tree or rock takes its tool, and a held thing that fits there is used on it.
  if (farm.treeAt(tile.x, tile.y) || farm.rocks()?.at(tile.x, tile.y))
    return false;
  const tapper = held.kind === "item" && isTapperItem(held.id);
  return !(
    tapUse(farm.state, farm.map, held, tile.x, tile.y, farm.mapId) === "use" &&
    (tapper || farm.map.isWater(tile.x, tile.y))
  );
}

const liftsDresser = (farm: FarmScene, tile: Vec): boolean =>
  isHouseMap(farm.mapId) &&
  isDresser(farm.state.furniture.at(farm.mapId, tile.x, tile.y)) &&
  isLiftTool(heldAt(farm.state, farm.selected));

/** Whether the home mirror hangs on this tile. */
export const mirrorAt = (farm: FarmScene, tile: Vec): boolean =>
  isHouseMap(farm.mapId) &&
  farm.state.furniture.wallAt(farm.mapId, tile.x, tile.y)?.id === MIRROR;

/** Act on a tile beside the farmer: the axe for a tree, the pickaxe for a rock. */
export function actOn(farm: FarmScene, tile: Vec): void {
  // A big chest held and a smaller placed chest tapped: swap it in, as X does.
  const held = heldAt(farm.state, farm.selected);
  if (
    held.kind === "item" &&
    swapsOnTap(farm.state, farm.mapId, tile.x, tile.y, held.id)
  )
    return farm.use();
  if (tapHand(farm, tile)) return farm.action();
  // The axe or pickaxe tapped on a dresser takes it up; any other tap opens it (note 169).
  if (liftsDresser(farm, tile)) return farm.use();
  const tree = farm.treeAt(tile.x, tile.y);
  const rock = farm.rocks()?.at(tile.x, tile.y);
  // A branch lies in the way like a tree: a tap on one did nothing at all, axe in hand (note 148, player n3).
  const twig = farm.growsHere && !!farm.state.twigs.at(tile.x, tile.y);
  if (tree || rock || twig) {
    // Find the tool by what it is: the first one in the pack, wherever it sits.
    const at = findTool(farm.state.inventory, rock ? "pickaxe" : "axe");
    if (at < 0) return farm.action();
    farm.select(at);
    farm.tapSwinging = true;
    farm.heldMs = 0;
    farm.use();
  } else farm.action();
}

/**
 * The mouse on a person, a door, a sign or a wild plant some way off: the farmer goes there and does it, as for a finger.
 * "Too far to reach" was all a click got, a step away from someone (note 148, player n14). False where no way leads.
 */
export function walkUp(farm: FarmScene, tap: Vec): boolean {
  const open = !farm.walkBlocked(tap.x, tap.y);
  const beside =
    open && (!!farm.map.serviceAt(tap.x, tap.y) || tapHand(farm, tap))
      ? planUse(
          {
            width: farm.map.width,
            height: farm.map.height,
            blocked: (x, y) => farm.walkBlocked(x, y),
          },
          tileOf(farm.pos, PLAYER, farm.map.tileSize),
          tap,
        )
      : undefined;
  const plan = beside ? { ...beside, use: false } : planAt(farm, tap);
  if (!plan) return false;
  cancelTap(farm);
  startRoute(farm, plan, tap, false);
  return true;
}

/** Walk up to a tile and do there what the hand is for: a click some steps off with seeds, a tool or an axe. */
export function goUse(farm: FarmScene, tap: Vec): boolean {
  const held = heldAt(farm.state, farm.selected);
  if (tapUse(farm.state, farm.map, held, tap.x, tap.y, farm.mapId) !== "use")
    return walkUp(farm, tap);
  const plan = planUse(
    {
      width: farm.map.width,
      height: farm.map.height,
      blocked: (x, y) => farm.walkBlocked(x, y),
    },
    tileOf(farm.pos, PLAYER, farm.map.tileSize),
    tap,
  );
  if (!plan) return walkUp(farm, tap);
  cancelTap(farm);
  startRoute(farm, plan, tap, false);
  return true;
}

/** A click on a tree or a rock some way off: as near to it as the farmer can get (note 148, player n26). */
export function walkNear(farm: FarmScene, tap: Vec): boolean {
  const near = nearestReach(
    {
      width: farm.map.width,
      height: farm.map.height,
      blocked: (x, y) => farm.walkBlocked(x, y),
    },
    tileOf(farm.pos, PLAYER, farm.map.tileSize),
    tap,
  );
  return !!near && walkUp(farm, near);
}

/** Follow a planned route and draw its target: white to use, grey to only walk. */
export function startRoute(
  farm: FarmScene,
  plan: TapPlan,
  tap: Vec,
  walkOnly: boolean,
): void {
  tapAnimal = tapCreature(farm, tap);
  // It waits for the player: about 5 tiles a second, and some to spare.
  if (tapAnimal !== undefined)
    settleAnimal(farm, tapAnimal, 2000 + plan.path.length * 300);
  // A person stops and waits too: walking on, they were gone before the player got there.
  const person = personMeant(farm, tap);
  tapPerson = person ? { id: person, again: 0, over: across } : undefined;
  if (person)
    farm.walkers.hold(person, Math.min(10000, 2000 + plan.path.length * 300));
  farm.tapPath = plan.path;
  farm.tapAct = plan.act;
  farm.tapActUses = !!plan.use;
  farm.tapSwinging = false;
  farm.tapStuckMs = 0;
  farm.tapMark = {
    ...tap,
    bad: false,
    walk: walkOnly && !plan.act,
    until: Infinity,
  };
  if (plan.path.length === 0 && plan.act) arrive(farm);
}

/** The farmer is where the route ended: face the target and act on it. */
export function arrive(farm: FarmScene, walked = false): void {
  const act = farm.tapAct;
  const uses = farm.tapActUses;
  farm.tapAct = undefined;
  farm.tapActUses = false;
  farm.tapMark = undefined;
  const animal = tapAnimal;
  tapAnimal = undefined;
  const person = tapPerson;
  tapPerson = undefined;
  if (!act) return;
  if (person && meetTapped(farm, person)) return;
  if (animal !== undefined) {
    // Animals move while the player walks: pet it where it is now, else do nothing (never use the old tile).
    const at = animalBesidePlayer(farm, animal);
    if (!at) return;
    const me = tileOf(farm.pos, PLAYER, farm.map.tileSize);
    farm.keyAim();
    if (at.x !== me.x || at.y !== me.y)
      farm.facing = facingFrom({ x: at.x - me.x, y: at.y - me.y }, farm.facing);
    animalAction(farm, at);
    return;
  }
  const here = tileOf(farm.pos, PLAYER, farm.map.tileSize);
  const dx = act.x - here.x;
  const dy = act.y - here.y;
  farm.keyAim();
  if (dx !== 0 || dy !== 0)
    farm.facing = facingFrom({ x: dx, y: dy }, farm.facing);
  if (dx === 0 && dy === 0) return void farm.action();
  if (uses) return farm.use();
  // A tap from afar only walks up to a machine: the prompt then says what the next tap does. Without it a look at a
  // jar took it off the ground (note 148).
  if (walked && farm.liftsAt(act)) return;
  actOn(farm, act);
}

/** Talk to the tapped person where they are now, or walk on to them. False when they have left the map. */
function meetTapped(farm: FarmScene, who: TapPerson): boolean {
  const at = farm.villagers.find((v) => v.id === who.id);
  if (!at) return false;
  const me = tileOf(farm.pos, PLAYER, farm.map.tileSize);
  const to = who.over ?? at;
  const d = { x: to.x - me.x, y: to.y - me.y };
  if (Math.abs(d.x) + Math.abs(d.y) <= 1) {
    farm.keyAim();
    if (d.x !== 0 || d.y !== 0) farm.facing = facingFrom(d, farm.facing);
    farm.wantedId = who.id;
    farm.action();
    farm.wantedId = undefined;
    return true;
  }
  if (who.over || who.again >= FOLLOW) return true;
  const plan = planUse(
    {
      width: farm.map.width,
      height: farm.map.height,
      blocked: (x, y) => farm.walkBlocked(x, y),
    },
    me,
    at,
  );
  if (!plan || plan.path.length === 0) return true;
  startRoute(farm, { ...plan, use: false }, { x: at.x, y: at.y }, false);
  if (tapPerson) tapPerson.again = who.again + 1;
  return true;
}

/** The push for this frame along the route, and the end of it on arrival. */
export function tapVector(farm: FarmScene, dt: number): Vec {
  const next = farm.tapPath[0];
  if (!next) return { x: 0, y: 0 };
  const ts = farm.map.tileSize;
  const tx = (next.x + 0.5) * ts;
  const ty = (next.y + 0.5) * ts + PLAYER.h / 2;
  const dx = tx - farm.pos.x;
  const dy = ty - farm.pos.y;
  const dist = Math.hypot(dx, dy);
  // At `?speed=N` (dev builds) one slow frame can cover more than a tile. Counting that as arrived would
  // end a route a tile short, so there the last push of a step is cut to land on it.
  const reach = SPEED * dt * DEV_SPEED;
  const fast = DEV_SPEED > 1;
  if (dist <= (fast ? 2 : Math.max(2, reach))) {
    farm.tapPath.shift();
    farm.tapStuckMs = 0;
    if (farm.tapPath.length === 0) arrive(farm, true);
    else if (fast) return tapVector(farm, dt);
    return { x: 0, y: 0 };
  }
  if (fast && dist < reach) return { x: dx / reach, y: dy / reach };
  return { x: dx / dist, y: dy / dist };
}

/**
 * The tap-duration scheme (note 27): a touch on the right half, released under
 * 0.25 s, is Use; held longer it is Action. No drawn button. A rod at the water is used as the finger lands.
 */
export function initTapDuration(farm: FarmScene): void {
  let down: { id: number; at: number; x: number; y: number } | undefined;
  const onDown = (p: Phaser.Input.Pointer): void => {
    const half = p.x > farm.scale.gameSize.width / 2;
    if (!half || farm.hud.covers(p.x, p.y) || farm.controls.claims?.(p)) return;
    // At the water the finger that goes down draws the rod back (note 168).
    if (atWater(farm)) return farm.use();
    down = { id: p.id, at: farm.time.now, x: p.x, y: p.y };
  };
  const onUp = (p: Phaser.Input.Pointer): void => {
    if (!down || down.id !== p.id) return;
    const ms = farm.time.now - down.at;
    const still = Math.hypot(p.x - down.x, p.y - down.y) <= 12;
    down = undefined;
    // Held on a crop, chest or machine it was being read (its tip is up): lifting the finger does nothing.
    const t = tileAtPointer(farm, p);
    if (
      still &&
      isLongPress(ms) &&
      worldTip(farm.state, farm.map, farm.mapId, t.x, t.y)
    )
      return;
    if (tapIsAction(ms)) farm.action();
    else farm.use();
  };
  farm.input.on("pointerdown", onDown);
  farm.input.on("pointerup", onUp);
  farm.events.once("shutdown", () => {
    farm.input.off("pointerdown", onDown);
    farm.input.off("pointerup", onUp);
  });
}
