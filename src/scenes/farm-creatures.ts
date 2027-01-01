import { isFarmMap } from "../core/farmtypes";
import { CreaturePush, boxOverlaps, type Aside } from "../core/creature-block";
import {
  facingTile,
  laneRound,
  move,
  roundCorner,
  tileOf,
  type Vec,
} from "../core/movement";
import { heldAt } from "../core/toolbar";
import { DEV_SPEED, PLAYER } from "./farm-consts";
import { animalTiles, moveAnimalAside } from "./farm-animals";
import { movePetAside, petTiles } from "./farm-pet";
import type { FarmScene } from "./FarmScene";

// Farm animals and the pet block the player (note 140 A4c, ruling 11). They are solid where they
// stand now (and on the tile they are walking to), never on their old slot. Walking into one for
// 0.3 s makes it step aside; with nowhere to go, or after about 1 s, the player walks through it.

const PET_ID = -1;
const key = (x: number, y: number): number => y * 4096 + x;

const pushes = new WeakMap<FarmScene, CreaturePush>();
const pushOf = (farm: FarmScene): CreaturePush => {
  let p = pushes.get(farm);
  if (!p) pushes.set(farm, (p = new CreaturePush()));
  return p;
};

/** Every tile held by a creature on this map: tile key to creature id (the pet is -1). */
function heldTiles(farm: FarmScene): Map<number, number> {
  const m = new Map<number, number>();
  for (const t of animalTiles(farm)) m.set(key(t.x, t.y), t.id);
  for (const t of petTiles(farm)) m.set(key(t.x, t.y), PET_ID);
  return m;
}

/** A test for tap routes: true on a tile a creature holds. Undefined when none is about. */
export function creatureTileTest(
  farm: FarmScene,
): ((x: number, y: number) => boolean) | undefined {
  const held = heldTiles(farm);
  if (held.size === 0) return undefined;
  const ts = farm.map.tileSize;
  return (x, y) =>
    held.has(key(x, y)) && !boxOverlaps(farm.pos, PLAYER, ts, x, y);
}

/** True while the player pushes a creature and waits for it to step aside (the tap walker is patient). */
export function creatureWaiting(farm: FarmScene): boolean {
  return pushOf(farm).waiting;
}

/** How long a farmer pushes at a thing before stepping round it, so that walking up to it to use it still stops there. */
const ROUND_AFTER_MS = 300;
const round: { ms: number; side: -1 | 0 | 1 } = { ms: 0, side: 0 };

/** How long a farmer pushes at litter with no way round before being told what it is (note 148, player m19). */
const STUCK_AFTER_MS = 600;
let stuckMs = 0;

/** Say once what stands in the way, and what clears it. */
function tellStuck(farm: FarmScene, dtMs: number, stuck: boolean): void {
  if (!stuck) return void (stuckMs = 0);
  const before = stuckMs;
  stuckMs += dtMs;
  if (before >= STUCK_AFTER_MS || stuckMs < STUCK_AFTER_MS) return;
  const { x, y } = facingTile(farm.pos, PLAYER, farm.facing, farm.map.tileSize);
  if (farm.rocks()?.at(x, y))
    farm.message = "A rock is in the way. The pickaxe breaks it.";
  else if (isFarmMap(farm.mapId) && farm.state.twigs.at(x, y))
    farm.message = "A branch is in the way. The axe clears it.";
}

/** In front of what the tool in hand clears, the farmer stands longer: most likely they mean to use it. */
const WORK_AFTER_MS = 1200;

/** Whether the tool in hand clears what lies on this tile. */
export function clears(farm: FarmScene, { x, y }: Vec): boolean {
  const held = heldAt(farm.state, farm.selected);
  if (held.kind !== "tool") return false;
  const g = farm.state;
  if (held.tool === "axe") return g.twigs.at(x, y) || !!g.trees.at(x, y);
  if (held.tool === "pickaxe") return !!farm.rocks()?.at(x, y);
  return held.tool === "scythe" && g.weeds.at(x, y);
}

/** A farmer who keeps pushing at one stone, post or wall end by the keys or the stick walks round it (note 148). */
function stepRound(
  farm: FarmScene,
  dtMs: number,
  from: Vec,
  to: Vec,
  delta: Vec,
  blocked: (x: number, y: number) => boolean,
): Vec {
  const ts = farm.map.tileSize;
  const push = Math.abs(delta.x) + Math.abs(delta.y);
  const gone = Math.hypot(to.x - from.x, to.y - from.y);
  const side = laneRound(to, delta, PLAYER, ts, blocked);
  const still = push > 0 && gone <= push / 2 && farm.tapPath.length === 0;
  tellStuck(farm, dtMs, still);
  if (!still || side === 0) {
    round.ms = 0;
    return to;
  }
  if (round.ms === 0) {
    // Something to use: the player means to stand here.
    if (farm.actionPrompt()) return to;
    round.side = side;
  }
  round.ms += dtMs;
  const ahead = facingTile(to, PLAYER, farm.facing, ts);
  if (round.ms < (clears(farm, ahead) ? WORK_AFTER_MS : ROUND_AFTER_MS))
    return to;
  const slide = round.side * push;
  return move(
    to,
    delta.x === 0 ? { x: slide, y: 0 } : { x: 0, y: slide },
    PLAYER,
    ts,
    blocked,
  );
}

/**
 * The player's walk for one frame, with creatures in the way. `delta` is the move (pixels), `v` the
 * wanted direction. A tile the feet box already overlaps never blocks, so nobody is stuck when a
 * creature and the player touch.
 */
export function walkAmongCreatures(
  farm: FarmScene,
  dtMs: number,
  v: Vec,
  delta: Vec,
): Vec {
  const ts = farm.map.tileSize;
  const held = heldTiles(farm);
  const push = pushOf(farm);
  const start = { ...farm.pos };
  const pass = push.passing();
  /** What refuses a tile: a wall (`null`), a creature (its id), or nothing. A look only, no push. */
  const holder = (x: number, y: number): number | null | undefined => {
    if (farm.tileBlocked(x, y)) return null;
    // A player already on a door's tile (an old save) can still walk off it.
    if (farm.walkBlocked(x, y) && !boxOverlaps(start, PLAYER, ts, x, y))
      return null;
    const id = held.get(key(x, y));
    if (
      id === undefined ||
      pass.has(id) ||
      boxOverlaps(start, PLAYER, ts, x, y)
    )
      return undefined;
    return id;
  };
  let inWay: number | undefined;
  const blocked = (x: number, y: number): boolean => {
    const h = holder(x, y);
    if (typeof h === "number") inWay = h;
    return h !== undefined;
  };
  let pos = farm.pos;
  for (let i = 0; i < DEV_SPEED; i++) {
    const to = move(pos, delta, PLAYER, ts, blocked);
    pos = roundCorner(pos, to, delta, PLAYER, ts, blocked);
  }
  if (inWay === undefined)
    // It looks lanes ahead: a creature seen there is not one the farmer pushes at.
    pos = stepRound(
      farm,
      dtMs,
      start,
      pos,
      delta,
      (x, y) => holder(x, y) !== undefined,
    );
  else round.ms = 0;
  const overlapping = new Set<number>();
  for (const [k, id] of held)
    if (boxOverlaps(pos, PLAYER, ts, k % 4096, Math.floor(k / 4096)))
      overlapping.add(id);
  const pushing = v.x !== 0 || v.y !== 0;
  const here = tileOf(pos, PLAYER, ts);
  const ask = (id: number): Aside =>
    id === PET_ID
      ? movePetAside(farm, here, (x, y) => held.get(key(x, y)) !== undefined)
      : moveAnimalAside(farm, id, here);
  const moved = pos.x !== start.x || pos.y !== start.y;
  push.tick(dtMs, pushing ? inWay : undefined, overlapping, ask, moved);
  return pos;
}
