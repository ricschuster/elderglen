import type Phaser from "phaser";
import {
  animalSheet,
  animalSlots,
  animalsIn,
  BARN_FOOTPRINT,
  BARN_MAP,
  COOP_FOOTPRINT,
  COOP_MAP,
  GATE_TILES,
  GROW_DAYS,
  isBuilt,
  pet,
  siteOf,
  SPECIES,
  type Animal,
  type Building,
} from "../core/animals";
import {
  animalSpeed,
  chooseRest,
  facingFrame,
  facingOf,
  pickTile,
  spreadTiles,
  STAY_CHANCE,
  walkFrameMs,
  walkReach,
  wayOff,
  type Facing,
  type Tile,
} from "../core/animal-wander";
import { boxOverlaps } from "../core/creature-block";
import { asideTiles } from "../core/creature-block";
import { isFarmMap } from "../core/farmtypes";
import {
  isYardCow,
  YARD_BELOW,
  YARD_COWS,
  YARD_MAP,
  YARD_STALL,
  yardCowsOut,
} from "../core/yard-cows";
import { PLAYER } from "./farm-consts";
import { findPath } from "../core/pathing";
import { animalCell, animalTexture } from "./art-animal";
import { heartAt, petNight } from "./farm-pet";
import { audio } from "../audio/engine";
import { animalCue } from "../core/audio";
import { tapPick } from "../core/tapuse";
import { GuestSession } from "../net/session";
import {
  askRunner,
  becomeFollower,
  becomeRunner,
  herdRole,
  placeFromRows,
  runAsks,
  sendHerd,
  updateFollower,
  waitingForRows,
  type HerdRole,
} from "./farm-animals-net";
import { sortDepth } from "./depth";
import { FollowShadow } from "./shadows";
import type { FarmScene } from "./FarmScene";

// The farm animals as moving sprites (note 140 A4b): they walk, rest, graze and sleep out on the farm
// map and on the floor of the coop and barn. Wandering is drawing only: it lives here, is never saved
// and never changes the rules state. `animalHerd` holds one actor per animal in sight on this map.

type Purpose = "wander" | "home" | "slot";
type Mode = "rest" | "walk" | "sleep";

interface Pt {
  x: number;
  y: number;
}

export interface AnimalActor {
  id: number;
  building: Building;
  sprite: Phaser.GameObjects.Image;
  shadow: FollowShadow;
  /** The small white product mark (indoors). */
  mark?: Phaser.GameObjects.Rectangle;
  /** Feet, in pixels. */
  x: number;
  y: number;
  route: Pt[];
  face: Facing;
  purpose: Purpose;
  mode: Mode;
  graze: boolean;
  /** The herd clock (ms) the current rest ends. */
  until: number;
  /** True between leaving a tile centre and reaching the next one. */
  committed: boolean;
  alpha: number;
  fade: -1 | 0 | 1;
  /** Walking off a tile that stopped being open ground: it may cross crops, never anything solid. */
  leaving: boolean;
  /** The herd clock before which it does not look for a way off again. */
  retry: number;
  /** The herd clock a walk home found no route. */
  stuck?: number;
  /** Walking one tile aside because the player pushed it (A4c): it keeps sleeping or resting after. */
  aside: boolean;
  /** Petted or tapped mid-step (A4d): it finishes the step, then stands this long (ms) facing the player. */
  hold: number;
  cell: number;
}

export interface AnimalHerd {
  map: string;
  indoor: boolean;
  actors: Map<number, AnimalActor>;
  /** Whether each animal was out at the last sync, to see an animal turn out. */
  seen: Map<number, boolean>;
  /** The herd clock in ms: it runs on `dt`, so a test can run it faster than the frame. */
  t: number;
  searches: number;
  random: () => number;
  solidMemo: Map<number, boolean>;
  freeMemo: Map<number, boolean>;
  occupied: Map<number, number>;
  player: Pt;
  /** Feet of the other players on this map, and the tiles they stand on (A4e): animals keep off them too. */
  others: Pt[];
  otherTiles: Set<number>;
  /** Who wanders this herd: nobody in single player ("solo"), the runner, or a follower who draws the runner's rows (A4e). */
  role: HerdRole;
  /** The actors have been made (a herd waits for the runner's rows first when others are on the map). */
  spawned: boolean;
  /** When each ask went to the runner (ms, real time), so a push does not flood it. */
  askAt: Map<number, number>;
}

const SEARCHES_PER_FRAME = 1;
/** How long a petted animal stands still (ms). */
const PET_REST_MS = 3000;
const WANDER_LIMIT = 300;
const HOME_LIMIT = 2500;
export const FADE_MS = 600;
export const key = (x: number, y: number): number => y * 4096 + x;

export function tileAt(ts: number, x: number, y: number): Tile {
  return { x: Math.floor(x / ts), y: Math.floor((y - 1) / ts) };
}

/** The building of the map being drawn: the room the player is in, or the one standing on this farm. */
function indoorBuilding(farm: FarmScene): Building | undefined {
  return farm.mapId === COOP_MAP
    ? "coop"
    : farm.mapId === BARN_MAP
      ? "barn"
      : undefined;
}

/** The forest map: the keeper's cows walk its yard (note 140 A5). */
const inYard = (farm: FarmScene): boolean => farm.mapId === YARD_MAP;

/** Animals the herd draws that are not in `state.animals`: the yard cows on their map. */
const extrasOf = (farm: FarmScene): readonly Animal[] =>
  inYard(farm) ? YARD_COWS : [];

/**
 * The tile below a building's gate (where an animal steps out), the gate tile itself, and `dx`, the pixels
 * the walk in and out is moved sideways from tile centres (the yard's stall is two tiles wide: the cows
 * pass at the middle of both).
 */
function gateOf(
  farm: FarmScene,
  b: "coop" | "barn",
): { gate: Tile; below: Tile; dx: number } | undefined {
  if (inYard(farm))
    return b === "barn"
      ? {
          gate: { x: YARD_BELOW.x, y: YARD_STALL.y },
          below: { x: YARD_BELOW.x, y: YARD_BELOW.y },
          dx: -farm.map.tileSize / 2,
        }
      : undefined;
  const s = siteOf(farm.state, b, farm.mapId);
  if (!s || !isBuilt(farm.state.animals, b)) return undefined;
  const h = b === "coop" ? COOP_FOOTPRINT.h : BARN_FOOTPRINT.h;
  const list = GATE_TILES[b] as readonly number[];
  const gx = s.x + list[Math.floor(list.length / 2)]!;
  const gy = s.y + h - 1;
  return { gate: { x: gx, y: gy }, below: { x: gx, y: gy + 1 }, dx: 0 };
}

function solid(farm: FarmScene, h: AnimalHerd, x: number, y: number): boolean {
  const k = key(x, y);
  let v = h.solidMemo.get(k);
  if (v === undefined) {
    const m = farm.map;
    v = h.indoor
      ? m.isBlocked(x, y) || !!m.serviceAt(x, y)
      : x < 0 ||
        y < 0 ||
        x >= m.width ||
        y >= m.height ||
        farm.tileBlocked(x, y);
    h.solidMemo.set(k, v);
  }
  return v;
}

/** Open ground an animal may stand on or pass: never blocked, a crop, an exit, or (indoors) the door. */
function free(farm: FarmScene, h: AnimalHerd, x: number, y: number): boolean {
  const k = key(x, y);
  let v = h.freeMemo.get(k);
  if (v === undefined) {
    const m = farm.map;
    v =
      !solid(farm, h, x, y) &&
      !m.exitAt(x, y) &&
      !(h.indoor && m.entries.some((e) => e.x === x && e.y === y)) &&
      (h.indoor || !farm.store.soil.plotAt(x, y)?.crop);
    h.freeMemo.set(k, v);
  }
  return v;
}

/** `free`, and room for a long body: a barn animal keeps a tile from walls on both sides (not on a slot). */
function fits(
  farm: FarmScene,
  h: AnimalHerd,
  a: AnimalActor,
  x: number,
  y: number,
): boolean {
  if (!free(farm, h, x, y)) return false;
  if (a.cell < 32) return true;
  if (
    h.indoor &&
    slotTile(farm, a.id)?.x === x &&
    slotTile(farm, a.id)?.y === y
  )
    return true;
  return !solid(farm, h, x - 1, y) && !solid(farm, h, x + 1, y);
}

/** A tile a route may cross: outside any open ground (a lane between two buildings), inside `fits`. */
function passes(
  farm: FarmScene,
  h: AnimalHerd,
  a: AnimalActor,
  x: number,
  y: number,
): boolean {
  return h.indoor ? fits(farm, h, a, x, y) : free(farm, h, x, y);
}

function slotTile(farm: FarmScene, id: number): Tile | undefined {
  const b = indoorBuilding(farm);
  if (!b) return undefined;
  const s = animalSlots(farm.state, b).find((o) => o.animal.id === id);
  return s ? { x: s.x, y: s.y } : undefined;
}

export function pxOf(ts: number, t: Tile): Pt {
  return { x: (t.x + 0.5) * ts, y: (t.y + 1) * ts - 1 };
}

function makeActor(
  farm: FarmScene,
  an: Animal,
  at: Tile,
  mode: Mode,
  fadeIn: boolean,
): AnimalActor {
  const ts = farm.map.tileSize;
  const p = pxOf(ts, at);
  const cell = animalCell(animalSheet(an));
  const sprite = farm.add
    .image(p.x, p.y, animalTexture(farm, an), "down-0")
    .setOrigin(0.5, 1);
  farm.uiCamera.ignore(sprite);
  const grown = an.age >= GROW_DAYS;
  const shadow = new FollowShadow(
    farm,
    Math.round(cell * (grown ? 0.9 : 0.55)),
    farm.uiCamera,
  );
  const a: AnimalActor = {
    id: an.id,
    building: SPECIES[an.species].building,
    sprite,
    shadow,
    x: p.x,
    y: p.y,
    route: [],
    face: "down",
    purpose: "wander",
    mode,
    graze: false,
    until: 0,
    committed: false,
    leaving: false,
    aside: false,
    hold: 0,
    retry: 0,
    alpha: fadeIn ? 0 : 1,
    fade: fadeIn ? 1 : 0,
    cell,
  };
  return a;
}

function destroyActor(a: AnimalActor): void {
  a.sprite.destroy();
  a.shadow.destroy();
  a.mark?.destroy();
}

/** Remove every actor (map change, shutdown). */
export function clearAnimals(farm: FarmScene): void {
  const h = farm.animalHerd;
  if (h) for (const a of h.actors.values()) destroyActor(a);
  farm.animalHerd = undefined;
}

function newHerd(farm: FarmScene, random: () => number): AnimalHerd {
  const herd: AnimalHerd = {
    map: farm.mapId,
    indoor: indoorBuilding(farm) !== undefined,
    actors: new Map(),
    seen: new Map(),
    t: 0,
    searches: 0,
    random,
    solidMemo: new Map(),
    freeMemo: new Map(),
    occupied: new Map(),
    player: { x: -1, y: -1 },
    others: [],
    otherTiles: new Set(),
    role: "solo",
    spawned: false,
    askAt: new Map(),
  };
  farm.events.once("shutdown", () => {
    if (farm.animalHerd === herd) farm.animalHerd = undefined;
  });
  return herd;
}

/** The animals this map shows: out ones on the farm, the ones at home in the room. */
function inSight(farm: FarmScene): Animal[] {
  if (inYard(farm)) return yardCowsOut(farm.state);
  const b = indoorBuilding(farm);
  if (b) {
    const slots = new Set(animalSlots(farm.state, b).map((s) => s.animal.id));
    return animalsIn(farm.state, b).filter(
      (a) => !a.outside && slots.has(a.id),
    );
  }
  if (!isFarmMap(farm.mapId)) return [];
  return farm.state.animals.animals.filter(
    (a) =>
      a.outside && gateOf(farm, SPECIES[a.species].building as "coop" | "barn"),
  );
}

function spawnOutside(farm: FarmScene, h: AnimalHerd, list: Animal[]): void {
  const ppl = (x: number, y: number): boolean =>
    free(farm, h, x, y) && !playerTile(h, x, y);
  for (const b of ["coop", "barn"] as const) {
    const g = gateOf(farm, b);
    const mine = list.filter((a) => SPECIES[a.species].building === b);
    if (!g || mine.length === 0) continue;
    // Barn animals are long: they start where both sides are clear.
    const room = (x: number, y: number): boolean =>
      b === "coop" || (!solid(farm, h, x - 1, y) && !solid(farm, h, x + 1, y));
    const spots = spreadTiles(
      g.below,
      mine.length,
      h.random,
      (x, y) => ppl(x, y) && room(x, y),
    );
    mine.forEach((an, i) => {
      const a = makeActor(farm, an, spots[i]!, "rest", false);
      a.until = h.t + h.random() * 3000;
      h.actors.set(an.id, a);
    });
  }
}

/** Start an animal at a building's gate (or the room's door) and let it walk in or out. */
function spawnAtDoor(farm: FarmScene, h: AnimalHerd, an: Animal): void {
  const ts = farm.map.tileSize;
  const b = SPECIES[an.species].building;
  let from: Tile;
  let first: Tile | undefined;
  if (h.indoor) {
    const e = farm.map.entry("door");
    if (!e) return;
    from = { x: Math.floor(e.x), y: Math.floor(e.y) };
  } else {
    const g = gateOf(farm, b as "coop" | "barn");
    if (!g) return;
    from = g.gate;
    first = g.below;
  }
  const a = makeActor(farm, an, from, "walk", true);
  if (!h.indoor) {
    const dx = gateOf(farm, b as "coop" | "barn")?.dx ?? 0;
    a.x += dx;
    if (first) a.route = [{ ...pxOf(ts, first), x: pxOf(ts, first).x + dx }];
  } else if (first) a.route = [pxOf(ts, first)];
  else a.mode = "rest";
  a.until = h.t + 400;
  h.actors.set(an.id, a);
}

function spawnIndoor(farm: FarmScene, h: AnimalHerd, an: Animal): void {
  const s = slotTile(farm, an.id);
  if (!s) return;
  const night = petNight(farm.state);
  const a = makeActor(farm, an, s, night ? "sleep" : "rest", false);
  a.purpose = night ? "slot" : "wander";
  a.until = h.t + h.random() * 4000;
  h.actors.set(an.id, a);
}

export function actorTile(farm: FarmScene, a: AnimalActor): Tile {
  return tileAt(farm.map.tileSize, a.x, a.y);
}

function stepOk(
  farm: FarmScene,
  h: AnimalHerd,
  a: AnimalActor,
  t: Tile,
): boolean {
  if (a.leaving ? solid(farm, h, t.x, t.y) : !passes(farm, h, a, t.x, t.y))
    return false;
  if (playerTile(h, t.x, t.y)) return false;
  // Nor onto a tile a player's feet box touches: the player is not held back by a tile it overlaps.
  if (boxOverlaps(farm.pos, PLAYER, farm.map.tileSize, t.x, t.y)) return false;
  for (const o of h.others)
    if (boxOverlaps(o, PLAYER, farm.map.tileSize, t.x, t.y)) return false;
  if (a.purpose === "slot") return true;
  const o = h.occupied.get(key(t.x, t.y));
  return o === undefined || o === a.id;
}

/** A tile a player (this one or another on the map) stands on. */
function playerTile(h: AnimalHerd, x: number, y: number): boolean {
  return (x === h.player.x && y === h.player.y) || h.otherTiles.has(key(x, y));
}

function toPoints(farm: FarmScene, tiles: Tile[]): Pt[] {
  return tiles.map((t) => pxOf(farm.map.tileSize, t));
}

/** Stand still for `ms`, looking at the player (A4d). */
function stand(h: AnimalHerd, a: AnimalActor, ms: number): void {
  a.hold = 0;
  a.route = [];
  a.mode = "rest";
  a.graze = false;
  a.until = h.t + ms;
  const dx = h.player.x - a.x;
  const dy = h.player.y - a.y;
  if (dx !== 0 || dy !== 0) a.face = facingOf(dx, dy);
}

function startRest(h: AnimalHerd, a: AnimalActor): void {
  const r = chooseRest(h.random);
  a.mode = "rest";
  a.graze = r.kind === "graze";
  a.until = h.t + r.ms;
}

/** Plan the next walk for an actor at rest (one search; the caller has counted it). */
function plan(
  farm: FarmScene,
  h: AnimalHerd,
  a: AnimalActor,
  an: Animal,
): void {
  const ts = farm.map.tileSize;
  const from = actorTile(farm, a);
  const grid = (allow?: Tile) => ({
    width: farm.map.width,
    height: farm.map.height,
    blocked: (x: number, y: number): boolean =>
      !(allow && allow.x === x && allow.y === y) &&
      (!passes(farm, h, a, x, y) ||
        playerTile(h, x, y) ||
        (a.purpose !== "slot" && (h.occupied.get(key(x, y)) ?? a.id) !== a.id)),
  });
  // A crop was sown (or a thing placed) under it: the shortest way back to open ground.
  if (!h.indoor && a.purpose === "wander" && !free(farm, h, from.x, from.y)) {
    const taken = (x: number, y: number): boolean =>
      playerTile(h, x, y) || h.occupied.has(key(x, y));
    const path = wayOff(
      from,
      (x, y) => !solid(farm, h, x, y) && !taken(x, y),
      (x, y) => fits(farm, h, a, x, y),
    );
    if (path) {
      a.route = toPoints(farm, path);
      a.mode = "walk";
      a.leaving = true;
    } else {
      startRest(h, a);
      a.retry = h.t + 2000;
    }
    return;
  }
  if (a.purpose === "wander") {
    // Mostly it stays where it is: a new rest or graze on the same spot. Never in its own gate's mouth.
    if (!atGateMouth(farm, h, a) && h.random() < STAY_CHANCE) {
      startRest(h, a);
      return;
    }
    const reach = walkReach(an.age < GROW_DAYS);
    const slots = h.indoor
      ? new Set(
          animalSlots(farm.state, indoorBuilding(farm)!).map((s) =>
            key(s.x, s.y),
          ),
        )
      : undefined;
    const t = pickTile(
      from,
      h.random,
      (x, y) =>
        fits(farm, h, a, x, y) &&
        !h.occupied.has(key(x, y)) &&
        !(
          a.cell >= 32 &&
          (h.occupied.has(key(x - 1, y)) || h.occupied.has(key(x + 1, y)))
        ) &&
        !playerTile(h, x, y) &&
        !slots?.has(key(x, y)),
      reach.min,
      reach.max,
    );
    const path = t && findPath(grid(), from, t, WANDER_LIMIT);
    if (path && path.length > 0) {
      a.route = toPoints(farm, path);
      a.mode = "walk";
    } else a.until = h.t + 500 + h.random() * 1000; // No luck: stay as it is and look again soon.
    return;
  }
  if (a.purpose === "slot") {
    const s = slotTile(farm, a.id);
    const path = s && findPath(grid(s), from, s, WANDER_LIMIT * 3);
    if (!path) {
      a.stuck ??= h.t;
      a.until = h.t + 1500;
      if (s && h.t - a.stuck > 8000) {
        const p = pxOf(ts, s);
        a.x = p.x;
        a.y = p.y;
      }
      return;
    }
    a.stuck = undefined;
    if (path.length === 0) {
      a.mode = "sleep";
      return;
    }
    a.route = toPoints(farm, path);
    a.mode = "walk";
    return;
  }
  // Home: to the gate tile's front, then into the gate; indoors to the door tile.
  let targets: Tile[];
  let end: Tile | undefined;
  let dx = 0;
  if (h.indoor) {
    const e = farm.map.entry("door");
    targets = e ? [{ x: Math.floor(e.x), y: Math.floor(e.y) }] : [];
  } else {
    const g = gateOf(farm, a.building as "coop" | "barn");
    // The yard has one way in: its last step is shifted to the middle of the stall's two tiles.
    targets = g
      ? g.dx
        ? [g.below]
        : [
            g.below,
            { x: g.below.x - 1, y: g.below.y },
            { x: g.below.x + 1, y: g.below.y },
          ]
      : [];
    end = g?.gate;
    dx = g?.dx ?? 0;
  }
  for (const t of targets) {
    const path = findPath(grid(t), from, t, HOME_LIMIT);
    if (!path) continue;
    const pts = toPoints(farm, path);
    if (dx && pts.length > 0) pts[pts.length - 1]!.x += dx;
    if (end) pts.push({ ...pxOf(ts, end), x: pxOf(ts, end).x + dx });
    a.route = pts;
    a.mode = "walk";
    a.stuck = undefined;
    return;
  }
  a.stuck ??= h.t;
  a.until = h.t + 1500;
}

function arrive(farm: FarmScene, h: AnimalHerd, a: AnimalActor): void {
  a.leaving = false;
  a.aside = false;
  if (a.hold && a.purpose === "wander") return stand(h, a, a.hold);
  a.hold = 0;
  if (a.purpose === "home") a.fade = -1;
  else if (a.purpose === "slot") {
    // Pushed off its slot: it stays a few seconds, then walks back (not at once, not through the player).
    const s = slotTile(farm, a.id);
    const at = actorTile(farm, a);
    if (s && (s.x !== at.x || s.y !== at.y)) {
      a.mode = "rest";
      a.until = h.t + 4000;
    } else a.mode = "sleep";
  } else {
    startRest(h, a);
    // Just out of the gate: it walks on, so it does not stand in the way of the next one.
    if (atGateMouth(farm, h, a)) a.until = h.t;
  }
}

/** True on the tile in front of the animal's own gate, outdoors. */
function atGateMouth(farm: FarmScene, h: AnimalHerd, a: AnimalActor): boolean {
  if (h.indoor) return false;
  const g = gateOf(farm, a.building as "coop" | "barn");
  const t = actorTile(farm, a);
  return !!g && g.below.x === t.x && g.below.y === t.y;
}

function offScreen(farm: FarmScene, a: AnimalActor): boolean {
  return !farm.cameras.main.worldView.contains(a.x, a.y - 8);
}

function update(
  farm: FarmScene,
  h: AnimalHerd,
  a: AnimalActor,
  an: Animal,
  wanted: boolean,
  dt: number,
): boolean {
  const ts = farm.map.tileSize;
  const night = petNight(farm.state);
  const gone = !wanted;
  if (a.mode !== "walk") a.aside = false;
  if (!a.committed) {
    if (gone && a.purpose !== "home") {
      a.purpose = "home";
      a.leaving = false;
      a.route = [];
      a.mode = "rest";
      a.until = 0;
      a.stuck = undefined;
    } else if (!gone) {
      if (a.purpose === "home") {
        a.purpose = h.indoor && night ? "slot" : "wander";
        a.fade = 1;
        a.until = 0;
        a.mode = "rest";
      }
      if (h.indoor) {
        if (night && a.purpose !== "slot") {
          a.purpose = "slot";
          a.route = [];
          a.mode = "rest";
          a.until = 0;
        } else if (!night && a.purpose === "slot") {
          a.purpose = "wander";
          a.mode = "rest";
          a.until = h.t + h.random() * 2500;
        }
      } else if (night && a.mode !== "sleep" && !a.aside) {
        a.leaving = false;
        a.route = [];
        a.mode = "sleep";
      } else if (!night && a.mode === "sleep") {
        a.mode = "rest";
        a.until = h.t + h.random() * 3000;
      }
    }
  }
  const now = h.t;
  if (a.fade !== 0) {
    a.alpha = Math.max(
      0,
      Math.min(1, a.alpha + (a.fade * dt * 1000) / FADE_MS),
    );
    if (a.fade > 0 && a.alpha >= 1) a.fade = 0;
    if (a.fade < 0 && a.alpha <= 0) return false;
  }
  // The farm changed under it (a crop planted, a thing placed): step off at once.
  if (
    !h.indoor &&
    a.mode === "rest" &&
    !a.committed &&
    a.purpose === "wander" &&
    a.fade >= 0 &&
    now >= a.retry &&
    !free(farm, h, actorTile(farm, a).x, actorTile(farm, a).y)
  )
    a.until = 0;
  if (a.mode === "rest" && a.route.length === 0 && now >= a.until) {
    if (a.purpose === "home" && a.stuck !== undefined) {
      if (now - a.stuck > 5000 || offScreen(farm, a)) a.fade = -1;
    }
    if (a.fade >= 0 && h.searches < SEARCHES_PER_FRAME) {
      h.searches++;
      // Whoever searched goes to the back, so no animal can keep the others waiting.
      h.actors.delete(a.id);
      h.actors.set(a.id, a);
      plan(farm, h, a, an);
    }
  }
  if (a.mode === "walk" && a.route.length > 0) {
    const t = a.route[0]!;
    if (!a.committed) {
      const tt = tileAt(ts, t.x, t.y);
      const finalGate =
        a.purpose === "home" &&
        !h.indoor &&
        a.route.length === 1 &&
        a.fade === 0 &&
        isGateTile(farm, a, tt);
      const spawnStep = a.fade > 0;
      if (!finalGate && !spawnStep && !stepOk(farm, h, a, tt)) {
        a.route = [];
        a.mode = "rest";
        a.leaving = false;
        a.retry = now + 500;
        a.until = now + 300 + h.random() * 600;
        return true;
      }
      a.committed = true;
    }
    const dx = t.x - a.x;
    const dy = t.y - a.y;
    const d = Math.hypot(dx, dy);
    const far = a.purpose === "home" && !h.indoor && a.route.length > 12;
    const sp = animalSpeed(an.age < GROW_DAYS, far);
    const step = sp * dt;
    if (d > 0.01) a.face = facingOf(dx, dy);
    if (d <= step) {
      a.x = t.x;
      a.y = t.y;
      a.route.shift();
      a.committed = false;
      if (a.route.length === 0) arrive(farm, h, a);
    } else {
      a.x += (dx / d) * step;
      a.y += (dy / d) * step;
    }
  }
  return true;
}

function isGateTile(farm: FarmScene, a: AnimalActor, t: Tile): boolean {
  const g = gateOf(farm, a.building as "coop" | "barn");
  return !!g && g.gate.x === t.x && g.gate.y === t.y;
}

/** By its feet. A yard cow in the stall mouth stands in front of the farmstead picture, whose foot line is a pixel lower. */
function actorDepth(farm: FarmScene, a: AnimalActor): number {
  const d = sortDepth(a.y);
  if (!isYardCow(a.id)) return d;
  return Math.max(d, sortDepth((YARD_STALL.y + 1) * farm.map.tileSize) + 0.005);
}

function draw(
  farm: FarmScene,
  h: AnimalHerd,
  a: AnimalActor,
  an: Animal,
): void {
  const k = animalTexture(farm, an);
  if (a.sprite.texture.key !== k) a.sprite.setTexture(k);
  a.cell = animalCell(animalSheet(an));
  const now = h.t;
  const ms = walkFrameMs(a.cell, animalSpeed(an.age < GROW_DAYS, false));
  const { row, flip } = facingFrame(a.face);
  const stand = row === "up" ? "down" : row;
  let frame: string;
  // Fading out at the gate it keeps its back to the player: it has gone in, it does not turn round.
  const goingIn = a.fade < 0 && a.purpose === "home" && row === "up";
  if (a.mode === "sleep") frame = `sleep-${Math.floor(now / 1200) % 2}`;
  else if (a.mode === "walk" && a.route.length > 0)
    frame = `${row}-${Math.floor(now / ms) % 4}`;
  else if (a.graze) frame = `graze-${stand}-${Math.floor(now / 700) % 2}`;
  else frame = `${goingIn ? row : stand}-0`;
  a.sprite
    .setFrame(frame)
    .setFlipX(a.mode !== "sleep" && flip)
    .setPosition(a.x, a.y)
    .setDepth(actorDepth(farm, a))
    .setAlpha(a.alpha);
  a.shadow.place(a.x, a.y - 1, true, 1);
  a.shadow.image.setAlpha(a.alpha);
  if (h.indoor && an.product) {
    if (!a.mark) {
      a.mark = farm.add.rectangle(0, 0, 4, 3, 0xffffff).setOrigin(0.5, 0);
      farm.uiCamera.ignore(a.mark);
    }
    a.mark.setPosition(a.x, a.y + 1).setDepth(sortDepth(a.y) + 0.01);
    a.mark.setAlpha(a.alpha);
  } else if (a.mark) {
    a.mark.destroy();
    a.mark = undefined;
  }
}

/** Each frame: keep one actor per animal in sight, and walk, rest, graze and sleep them. */
export function syncAnimals(
  farm: FarmScene,
  dt: number,
  random: () => number = Math.random,
): void {
  const sight =
    isFarmMap(farm.mapId) || indoorBuilding(farm) !== undefined || inYard(farm);
  let h = farm.animalHerd;
  if (h && (h.map !== farm.mapId || !sight)) {
    clearAnimals(farm);
    h = undefined;
  }
  if (!sight) return;
  if (!h) h = farm.animalHerd = newHerd(farm, random);
  h.t += dt * 1000;
  // The yard with no cow out and none still walking: nothing to do, and a cow turning out walks from the stall.
  if (inYard(farm) && h.actors.size === 0 && inSight(farm).length === 0) {
    h.spawned = true;
    for (const c of YARD_COWS) h.seen.set(c.id, false);
    return;
  }
  h.searches = 0;
  h.solidMemo.clear();
  h.freeMemo.clear();
  h.occupied.clear();
  const me = farm.hereTile();
  h.player = { x: me.x, y: me.y };
  // Two players (A4e): one per map runs the herd, the others draw its rows; nobody spawns before the rows are here.
  const was = h.role;
  h.role = herdRole(farm, h);
  if (waitingForRows(farm, h)) return;
  const extras = extrasOf(farm);
  const byId = new Map(
    [...farm.state.animals.animals, ...extras].map((a) => [a.id, a]),
  );
  const want = inSight(farm);
  const wantIds = new Set(want.map((a) => a.id));
  if (!h.spawned) {
    h.spawned = true;
    if (h.indoor) for (const an of want) spawnIndoor(farm, h, an);
    else spawnOutside(farm, h, want);
    if (placeFromRows(farm, h) && h.role === "runner") becomeRunner(farm, h);
  } else {
    if (was !== h.role && was !== "solo") {
      if (h.role === "runner") becomeRunner(farm, h);
      else if (was === "runner") {
        becomeFollower(h);
        sendHerd(farm, h, true);
      }
    }
    for (const an of want) {
      if (h.actors.has(an.id)) continue;
      const was = h.seen.get(an.id);
      if (h.indoor ? was !== false : was !== true) spawnAtDoor(farm, h, an);
      else if (h.indoor) spawnIndoor(farm, h, an);
    }
  }
  for (const an of farm.state.animals.animals) h.seen.set(an.id, an.outside);
  for (const an of extras) h.seen.set(an.id, wantIds.has(an.id));
  for (const a of h.actors.values()) {
    const t = actorTile(farm, a);
    h.occupied.set(key(t.x, t.y), a.id);
  }
  if (h.role === "runner") {
    farm.net?.herd.drop(h.map);
    runAsks(farm);
  }
  const rows =
    h.role === "follower"
      ? farm.net?.herd.sample(h.map, performance.now())
      : undefined;
  for (const [id, a] of [...h.actors]) {
    const an = byId.get(id);
    // Sold or removed: gone at once. An animal not in sight any more walks home first.
    if (!an) {
      destroyActor(a);
      h.actors.delete(id);
      continue;
    }
    const keep =
      h.role === "follower"
        ? updateFollower(farm, h, a, wantIds.has(id), dt, rows)
        : update(farm, h, a, an, wantIds.has(id), dt);
    if (!keep) {
      destroyActor(a);
      h.actors.delete(id);
      continue;
    }
    draw(farm, h, a, an);
  }
  if (h.role === "runner") sendHerd(farm, h, false);
}

/** The animal standing on a tile of this map, if any (for A4c blocking and A4d petting). */
export function animalAtTile(
  farm: FarmScene,
  x: number,
  y: number,
): Animal | undefined {
  const h = farm.animalHerd;
  if (!h) return undefined;
  for (const a of h.actors.values()) {
    if (a.fade < 0 || isYardCow(a.id)) continue;
    const t = actorTile(farm, a);
    if (t.x === x && t.y === y)
      return farm.state.animals.animals.find((an) => an.id === a.id);
  }
  return undefined;
}

/** The tile an animal's actor is on now, if it is in sight. */
export function animalTileOf(farm: FarmScene, id: number): Tile | undefined {
  const a = farm.animalHerd?.actors.get(id);
  return a ? actorTile(farm, a) : undefined;
}

/** What an animal holds for the player: its tile, and the next one while it walks there (A4c). */
export function animalTiles(
  farm: FarmScene,
): { id: number; x: number; y: number }[] {
  const h = farm.animalHerd;
  const out: { id: number; x: number; y: number }[] = [];
  if (!h) return out;
  const ts = farm.map.tileSize;
  for (const a of h.actors.values()) {
    if (a.fade < 0 || isYardCow(a.id)) continue;
    const t = actorTile(farm, a);
    out.push({ id: a.id, ...t });
    const n = a.committed ? a.route[0] : undefined;
    if (n) {
      const nt = tileAt(ts, n.x, n.y);
      if (nt.x !== t.x || nt.y !== t.y) out.push({ id: a.id, ...nt });
    }
  }
  return out;
}

/**
 * Ask an animal to step one tile aside from `from` (the player's tile): to a side, else straight
 * ahead (`asideTiles`). "ok" it will step; "moving" it is walking, homeward or fading in (wait for it);
 * "stuck" it has nowhere to go (the caller lets the player through, ruling 11). A sleeping or
 * resting animal steps and then rests or sleeps again.
 */
export function moveAnimalAside(
  farm: FarmScene,
  id: number,
  from: Tile,
): "ok" | "moving" | "stuck" {
  const h = farm.animalHerd;
  const a = h?.actors.get(id);
  if (!h || !a) return "stuck";
  // A follower cannot move it: it asks the runner, and the push rule's limit lets the player through if nothing comes.
  if (h.role === "follower") {
    askRunner(farm, h, id, { kind: "aside", id, x: from.x, y: from.y });
    return "moving";
  }
  if (a.committed || a.purpose === "home" || a.fade !== 0) return "moving";
  if (a.mode === "walk" && a.route.length > 0) return "moving";
  const at = actorTile(farm, a);
  const best = asideTiles(at, from).find((t) => stepOk(farm, h, a, t));
  if (!best) return "stuck";
  a.route = toPoints(farm, [best]);
  a.mode = "walk";
  a.graze = false;
  a.aside = true;
  return "ok";
}

/** The animal a faced tile means for petting: it stands there, or beside a plain tile the player is near. */
function strokeTarget(farm: FarmScene, front: Tile): number | undefined {
  const me = farm.hereTile();
  const plain =
    !farm.map.serviceAt(front.x, front.y) &&
    !tapPick(farm.state, farm.map, front.x, front.y);
  let best: { id: number; d: number; far: number } | undefined;
  for (const t of animalTiles(farm)) {
    const d = Math.max(Math.abs(t.x - front.x), Math.abs(t.y - front.y));
    const far = Math.max(Math.abs(t.x - me.x), Math.abs(t.y - me.y));
    if (far > 1 && d > 0) continue;
    if (d > 1 || (d === 1 && !plain)) continue;
    if (!best || d < best.d || (d === best.d && far < best.far))
      best = { id: t.id, d, far };
  }
  return best?.id;
}

/** Where an animal is now, if it is within a tile of the player (a tap that walked up to it). */
export function animalBesidePlayer(
  farm: FarmScene,
  id: number,
): Tile | undefined {
  const me = farm.hereTile();
  return animalTiles(farm).find(
    (t) =>
      t.id === id && Math.max(Math.abs(t.x - me.x), Math.abs(t.y - me.y)) <= 1,
  );
}

/** The tile an animal will stand on once its step is done. */
export function animalNextTile(farm: FarmScene, id: number): Tile | undefined {
  const t = animalTiles(farm).filter((o) => o.id === id);
  const last = t[t.length - 1];
  return last && { x: last.x, y: last.y };
}

/** The animal drawn on a tile now (its next one too while it walks there), for a tap. */
export function animalIdAtTile(
  farm: FarmScene,
  tile: Tile,
): number | undefined {
  return animalTiles(farm).find((t) => t.x === tile.x && t.y === tile.y)?.id;
}

/**
 * The animal drawn under a world point (its body, not only the tile at its feet), the front one first.
 * A finger lands on the picture, and a walking animal is often half off its tile.
 */
export function animalIdAtPoint(
  farm: FarmScene,
  x: number,
  y: number,
): number | undefined {
  const margin = 3;
  let best: AnimalActor | undefined;
  for (const a of farm.animalHerd?.actors.values() ?? []) {
    if (a.fade < 0 || isYardCow(a.id)) continue;
    if (Math.abs(x - a.x) > a.cell / 2 + margin) continue;
    if (y > a.y + margin || y < a.y - a.cell * 0.85 - margin) continue;
    if (!best || a.y > best.y) best = a;
  }
  return best?.id;
}

/**
 * It stops where it is for `ms` (after the step it is on) and looks at the player: when petted, and
 * when tapped, so it is still there when the player has walked up to it.
 */
export function settleAnimal(
  farm: FarmScene,
  id: number,
  ms = PET_REST_MS,
): void {
  const h = farm.animalHerd;
  const a = h?.actors.get(id);
  if (h && a && h.role === "follower") {
    askRunner(farm, h, id, { kind: "wait", id, ms });
    return;
  }
  if (!h || !a || a.mode === "sleep" || a.purpose !== "wander" || a.fade !== 0)
    return;
  if (a.committed) {
    a.route = a.route.slice(0, 1);
    a.hold = ms;
  } else stand(h, a, ms);
}

/** The heart, the sounds and the line for a pet that was taken (not the speech box: it pauses the farm). */
function strokeDone(farm: FarmScene, id: number, first: boolean): void {
  const an = farm.state.animals.animals.find((x) => x.id === id);
  const a = farm.animalHerd?.actors.get(id);
  if (!an) return;
  if (first) {
    if (a) heartAt(farm, a.x, a.y - Math.min(a.sprite.height, 30));
    audio.sfx("animal.pet");
    farm.time.delayedCall(180, () => audio.sfx(animalCue(an.species)));
    farm.message = `You pet ${an.name}. It looks pleased.`;
  } else farm.message = `${an.name} has had enough fuss for today.`;
  settleAnimal(farm, id);
  farm.render();
}

/**
 * Action facing an animal (A4d): pet it where it stands, once a day each. A guest asks the host, which
 * cannot tell where the animal stands (wandering is drawing only until A4e) and so checks only the map.
 * True when an animal took the press.
 */
/** The animal the Action button on this tile would stroke. Changes nothing. */
export function animalFaced(farm: FarmScene, front: Tile) {
  const id = strokeTarget(farm, front);
  return farm.state.animals.animals.find((x) => x.id === id);
}

export function animalAction(farm: FarmScene, front: Tile): boolean {
  const id = strokeTarget(farm, front);
  const an = farm.state.animals.animals.find((x) => x.id === id);
  if (id === undefined || !an) return false;
  const first = !an.petted;
  if (farm.net instanceof GuestSession) {
    farm.net.ask({ kind: "animal-stroke", id, map: farm.mapId }, (why) => {
      if (why) {
        farm.message = why;
        farm.render();
      } else strokeDone(farm, id, first);
    });
    return true;
  }
  pet(farm.state, id);
  strokeDone(farm, id, first);
  return true;
}
