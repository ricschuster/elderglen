import rev1Trees from "../content/relayout-rev1.json";
import { maps } from "../content/maps";
import { homeWorld, newWorld, type World } from "./areas";
import { farmTypeById } from "./farmtypes";
import { relayoutFarm } from "./relayoutfarm";
import type { PlacedChest } from "./chests";
import type { Spot } from "./forage";
import { logCleared } from "./logs";
import type { FarmMap, WaterKind } from "./map";
import type { PlacedItem } from "./placedstore";
import { placeableById } from "./placeables";
import { potKindOf } from "./fishing";
import type { PlacedPot } from "./pots";
import type { GameState } from "./save";
import { spawnTableOf } from "./spawns";
import { HEAVY_TAPPER, goodOfTree, tapReady, TAPPER } from "./tapper";
import { tileKey } from "./tilekey";
import { holdsOf } from "./worldflags";
import { MATURE_STAGE, SEED_STAGE, type Tree } from "./trees";

/**
 * A reshaped area map keeps old saves working (note 147 E3). A map raises its
 * `layoutRev` property; on the first load of a save made before that, the
 * area's natural things are rebuilt from the new map, and everything the player
 * owns or placed stays, or moves to the nearest tile where it can be. Nothing
 * owned is ever dropped. The next save records the new revision. Pure rules.
 * The home farm is not rebuilt: see `relayoutfarm.ts`.
 */

/** Where revision 1 of each map had its trees: a tree elsewhere in such a save was planted. */
export type OldTreeSpots = Readonly<Record<string, number[][]>>;

/** How a map stands when the named conditions hold. */
export type MapOf = (id: string, holds: ReadonlySet<string>) => FarmMap;

const fromRegistry: MapOf = (id, holds) => maps.getWith(id, holds);

/** Bring every area of a loaded save up to its map's layout. `saved` holds the revisions the save was made with. */
export function relayoutSave(
  g: GameState,
  saved: Readonly<Record<string, number>>,
  mapOf: MapOf = fromRegistry,
  oldSpots: OldTreeSpots = rev1Trees,
): void {
  const holds = holdsOf(g);
  for (const id of Object.keys(g.areas)) {
    const map = mapOf(id, holds);
    const rev = saved[id] ?? 1;
    if (map.layoutRev > rev)
      relayoutArea(g, id, g.areas[id]!, map, rev, oldSpots);
  }
  const farm = farmTypeById(g.farmType).map;
  const map = mapOf(farm, holds);
  if (map.layoutRev > (saved[farm] ?? 1)) {
    const now = relayoutFarm(g, farm, map);
    movePeople(g, farm, now.map, holds, homeWorld(g), now.reach);
  }
  relayoutVillage(g, holds, mapOf);
  for (const id of Object.keys(g.areas))
    ashore(g, id, g.areas[id]!, mapOf(id, holds), holds);
}

/**
 * The woods that can be felled since note 165: a save made before has them as a wall, so their
 * trees come in once, on the areas not in `had`. No `layoutRev`, since a rebuild would stand
 * felled trees up again. Nothing lands on a tree, the player's things, the player or the horse.
 */
export function openOldWoods(
  g: GameState,
  had: ReadonlySet<string>,
  mapOf: MapOf = fromRegistry,
): void {
  const holds = holdsOf(g);
  const horse = g.animals.horse.parked;
  for (const [id, w] of Object.entries(g.areas)) {
    const map = mapOf(id, holds);
    if (had.has(id) || map.openWoods.size === 0) continue;
    for (const s of map.trees) {
      const { x, y } = s;
      if (!map.openWoods.has(tileKey(x, y))) continue;
      const taken =
        w.trees.at(x, y) ||
        w.rocks.at(x, y) ||
        w.twigs.at(x, y) ||
        w.weeds.at(x, y) ||
        g.chests.get(id, x, y) ||
        g.placed.get(id, x, y) ||
        w.ground.each().some((p) => p.x === x && p.y === y) ||
        (g.at?.map === id && g.at.x === x && g.at.y === y) ||
        (horse?.map === id && horse.x === x && horse.y === y);
      if (taken || !w.trees.add(x, y, s.stage)) continue;
      if (s.kind) w.trees.at(x, y)!.kind = s.kind;
    }
  }
}

/**
 * Water a map has gained without a new `layoutRev` (note 138, the fisher's inlet), since a rebuild
 * would stand felled trees up again. What the player owns there comes to the nearest open tile and
 * the litter goes. Looked over on every load; what stands on land is not moved.
 */
function ashore(
  g: GameState,
  id: string,
  w: World,
  map: FarmMap,
  holds: ReadonlySet<string>,
): void {
  const wet = (t: Spot) => map.isWater(t.x, t.y);
  for (const r of w.rocks.save()) if (wet(r)) w.rocks.remove(r.x, r.y);
  for (const p of [...w.weeds.save()]) if (wet(p)) w.weeds.remove(p.x, p.y);
  for (const p of [...w.twigs.save()]) if (wet(p)) w.twigs.remove(p.x, p.y);

  const taken = new Set<string>();
  const land = (from: Spot): Spot => {
    const at =
      nearest(map, from, (t) => {
        const k = tileKey(t.x, t.y);
        return (
          !taken.has(k) &&
          map.canPlantTree(t.x, t.y) &&
          !w.trees.at(t.x, t.y) &&
          !w.rocks.at(t.x, t.y) &&
          !w.twigs.at(t.x, t.y) &&
          !g.chests.get(id, t.x, t.y) &&
          !g.placed.get(id, t.x, t.y)
        );
      }) ?? from;
    taken.add(tileKey(at.x, at.y));
    return { x: at.x, y: at.y };
  };

  for (const t of [...w.trees.each()].filter(wet)) {
    w.trees.remove(t.x, t.y);
    const at = land(t);
    if (w.trees.add(at.x, at.y, t.stage))
      Object.assign(w.trees.at(at.x, at.y)!, t, at);
  }
  for (const c of [...g.chests.each(id)].filter(wet)) {
    g.chests.remove(id, c.x, c.y);
    const at = land(c);
    const added = g.chests.add(id, at.x, at.y, c.id);
    if (added) Object.assign(added, c, at);
  }
  for (const p of [...g.placed.each(id)].filter(wet)) {
    g.placed.remove(id, p.x, p.y);
    g.placed.add(id, { ...p, ...land(p) });
  }
  const piles = w.ground.save();
  if (piles.some(wet)) {
    w.ground.load(piles.filter((p) => !wet(p)));
    for (const p of piles.filter(wet)) {
      const at = land(p);
      w.ground.drop(at.x, at.y, p.id, p.count);
    }
  }
  const horse = g.animals.horse.parked;
  if ((g.at?.map === id && wet(g.at)) || (horse?.map === id && wet(horse)))
    movePeople(
      g,
      id,
      map,
      holds,
      w,
      reachFrom(map, holds, () => false),
    );
}

/**
 * A reshaped map without a world of its own (Hearthwell, note 147 W2) saves no revision: all that is
 * kept there is the crab pots, the resume spot and a parked horse. They are looked over on every load,
 * and one that stands well is not moved.
 */
function relayoutVillage(
  g: GameState,
  holds: ReadonlySet<string>,
  mapOf: MapOf,
): void {
  const id = "hearthwell";
  const map = mapOf(id, holds);
  if (map.layoutRev < 2) return;
  const w = newWorld(map);
  const reach = reachFrom(map, holds, () => false);
  movePots(g, id, map, reach);
  movePeople(g, id, map, holds, w, reach);
}

const SIDES = [
  [1, 0],
  [-1, 0],
  [0, 1],
  [0, -1],
] as const;

const byPlace = (a: Spot, b: Spot): number => a.y - b.y || a.x - b.x;

/** The tile nearest to `from` that passes, by steps and then reading order. */
function nearest(
  map: FarmMap,
  from: Spot,
  ok: (t: Spot) => boolean,
): Spot | undefined {
  const far = (t: Spot) => Math.abs(t.x - from.x) + Math.abs(t.y - from.y);
  const all: Spot[] = [];
  for (let y = 0; y < map.height; y++)
    for (let x = 0; x < map.width; x++) all.push({ x, y });
  all.sort((a, b) => far(a) - far(b) || byPlace(a, b));
  return all.find(ok);
}

/** Tiles walked to from the map's entries, four ways, with `solid` in the way. */
function reachFrom(
  map: FarmMap,
  holds: ReadonlySet<string>,
  solid: (x: number, y: number) => boolean,
): Set<string> {
  const seen = new Set<string>();
  const queue: Spot[] = [];
  const visit = (x: number, y: number) => {
    const k = tileKey(x, y);
    if (seen.has(k) || map.isBlocked(x, y) || solid(x, y)) return;
    seen.add(k);
    queue.push({ x, y });
  };
  for (const e of map.entries)
    if (e.requires === undefined || holds.has(e.requires)) visit(e.x, e.y);
  for (let i = 0; i < queue.length; i++)
    for (const [dx, dy] of SIDES) visit(queue[i]!.x + dx, queue[i]!.y + dy);
  return seen;
}

/** Something of the player's to be set down on land. */
interface Owned extends Spot {
  /** Stands in the way of walking. */
  blocks: boolean;
  /** Goods may lie on a path or an exit; anything that stands may not. */
  loose: boolean;
  put: (at: Spot) => void;
}

function relayoutArea(
  g: GameState,
  id: string,
  w: World,
  map: FarmMap,
  rev: number,
  oldSpots: OldTreeSpots,
): void {
  const holds = holdsOf(g);
  const fresh = newWorld(map);
  const grows = spawnTableOf(id) !== undefined;
  const old = new Set((oldSpots[id] ?? []).map(([x, y]) => tileKey(x!, y!)));
  // A tree of the same kind where the new map has one is the map's, whoever put it there.
  const onSpot = (t: Tree) =>
    map.trees.some(
      (s) =>
        s.x === t.x && s.y === t.y && (s.kind ?? "oak") === (t.kind ?? "oak"),
    );
  const planted = (t: Tree) =>
    !t.large &&
    (t.planted === true ||
      t.kind === "mahogany" ||
      (rev === 1 && !old.has(tileKey(t.x, t.y)) && !onSpot(t)));

  // Goods by the tile they lay on, so one pile's tile stays one tile.
  const goods = new Map<string, Spot & { list: [string, number][] }>();
  const addGoods = (x: number, y: number, item: string, n: number) => {
    const k = tileKey(x, y);
    const at = goods.get(k) ?? { x, y, list: [] };
    at.list.push([item, n]);
    goods.set(k, at);
  };
  for (const p of w.ground.each()) addGoods(p.x, p.y, p.id, p.count);

  const trees: Tree[] = [];
  const grown: Tree[] = [];
  for (const t of w.trees.each()) {
    if (planted(t)) {
      trees.push(t);
      continue;
    }
    const now = fresh.trees.at(t.x, t.y);
    const spot = map.trees.some((s) => s.x === t.x && s.y === t.y);
    if (t.tap) {
      const holdsIt =
        now &&
        spot &&
        !now.cosmetic &&
        !now.stump &&
        now.stage === MATURE_STAGE &&
        (now.kind ?? "oak") === (t.kind ?? "oak");
      if (holdsIt) now.tap = t.tap;
      else {
        addGoods(t.x, t.y, t.tap.heavy ? HEAVY_TAPPER : TAPPER, 1);
        if (tapReady(g, t)) addGoods(t.x, t.y, goodOfTree(t).item, 1);
      }
    }
    // A seed the night put down (the Quarry) is a grown thing, not the map's.
    if (grows && !spot) grown.push({ ...t, tap: undefined });
  }

  const owned: Owned[] = [];
  for (const t of trees.sort(byPlace))
    owned.push({
      x: t.x,
      y: t.y,
      blocks: t.stump || t.stage > SEED_STAGE,
      loose: false,
      put: (at) => {
        if (fresh.trees.add(at.x, at.y, t.stage))
          Object.assign(fresh.trees.at(at.x, at.y)!, t, at);
      },
    });

  const chests: PlacedChest[] = [...g.chests.each(id)].sort(byPlace);
  for (const c of chests) g.chests.remove(id, c.x, c.y);
  for (const c of chests)
    owned.push({
      x: c.x,
      y: c.y,
      blocks: true,
      loose: false,
      put: (at) => {
        const added = g.chests.add(id, at.x, at.y, c.id);
        if (added) Object.assign(added, c, at);
      },
    });

  const placed: PlacedItem[] = [...g.placed.each(id)].sort(byPlace);
  for (const p of placed) g.placed.remove(id, p.x, p.y);
  for (const p of placed)
    owned.push({
      x: p.x,
      y: p.y,
      blocks: placeableById(p.id)?.blocksWalking ?? true,
      loose: false,
      put: (at) => g.placed.add(id, { ...p, x: at.x, y: at.y }),
    });

  const ground = fresh.ground;
  for (const pile of [...goods.values()].sort(byPlace))
    owned.push({
      x: pile.x,
      y: pile.y,
      blocks: false,
      loose: true,
      put: (at) => {
        for (const [item, n] of pile.list) ground.drop(at.x, at.y, item, n);
      },
    });

  // Everything that stands in the way: the map's trees, an uncleared log, then each owned thing as it is set down.
  const solid = new Set<string>();
  const shut = (x: number, y: number) => {
    const log = map.logAt(x, y);
    return (
      solid.has(tileKey(x, y)) ||
      fresh.trees.blocks(x, y) ||
      (log !== undefined && !logCleared(g, log))
    );
  };
  let reach = reachFrom(map, holds, shut);
  const taken = new Set<string>();
  const free = (t: Spot, o: Owned): boolean => {
    const k = tileKey(t.x, t.y);
    if (taken.has(k) || !reach.has(k) || fresh.trees.at(t.x, t.y)) return false;
    if (map.gateAt(t.x, t.y)) return false;
    if (!o.loose && !map.canPlantTree(t.x, t.y)) return false;
    if (!o.blocks) return true;
    // It must not shut anything else off.
    solid.add(k);
    const size = reachFrom(map, holds, shut).size;
    solid.delete(k);
    return size === reach.size - 1;
  };
  const bare = (t: Spot) =>
    !fresh.rocks.at(t.x, t.y) &&
    !fresh.weeds.at(t.x, t.y) &&
    !fresh.twigs.at(t.x, t.y);
  const settle = (o: Owned, at: Spot) => {
    const k = tileKey(at.x, at.y);
    // The map's litter gives way to what is owned.
    fresh.rocks.remove(at.x, at.y);
    fresh.weeds.remove(at.x, at.y);
    fresh.twigs.remove(at.x, at.y);
    taken.add(k);
    o.put({ x: at.x, y: at.y });
    if (o.blocks && reach.has(k)) {
      solid.add(k);
      reach = reachFrom(map, holds, shut);
    }
  };
  // Those that can stay take their tiles first, so a moved one never pushes them out.
  const moving: Owned[] = [];
  for (const o of owned)
    if (free(o, o)) settle(o, o);
    else moving.push(o);
  for (const o of moving)
    settle(
      o,
      nearest(map, o, (t) => bare(t) && free(t, o)) ??
        nearest(map, o, (t) => free(t, o)) ??
        // No tile anywhere: better where it was than gone.
        o,
    );

  for (const r of w.rocks.save())
    if (
      grows &&
      !taken.has(tileKey(r.x, r.y)) &&
      map.canPlantTree(r.x, r.y) &&
      !fresh.trees.at(r.x, r.y)
    )
      fresh.rocks.add(r.x, r.y, r.kind, r.hits);
  for (const t of grown)
    if (
      !taken.has(tileKey(t.x, t.y)) &&
      map.canPlantTree(t.x, t.y) &&
      !fresh.rocks.at(t.x, t.y) &&
      fresh.trees.add(t.x, t.y, t.stage)
    )
      Object.assign(fresh.trees.at(t.x, t.y)!, t);

  // Forage, artifact spots and creatures start over: the load scatters forage again.
  Object.assign(w, fresh, { creatures: undefined, creaturesDay: undefined });

  movePots(g, id, map, reach);
  movePeople(g, id, map, holds, w, reach);
}

/** Crab pots stay on water of their kind that can be reached, else go to the nearest such tile. */
function movePots(
  g: GameState,
  id: string,
  map: FarmMap,
  reach: ReadonlySet<string>,
): void {
  const pots: PlacedPot[] = [...g.pots.each(id)].sort(byPlace);
  for (const p of pots) g.pots.remove(id, p.x, p.y);
  const water = (t: Spot): WaterKind | undefined =>
    !g.pots.get(id, t.x, t.y) &&
    SIDES.some(([dx, dy]) => reach.has(tileKey(t.x + dx, t.y + dy)))
      ? map.waterKindAt(t.x, t.y)
      : undefined;
  const set = (p: PlacedPot, at: Spot) => {
    const kind = water(at);
    const added = g.pots.add(id, at.x, at.y, kind ? potKindOf(kind) : p.kind);
    if (added)
      Object.assign(added, {
        ...(p.bait ? { bait: p.bait } : {}),
        ...(p.catch ? { catch: p.catch } : {}),
      });
  };
  const same = (p: PlacedPot) => (t: Spot) => {
    const kind = water(t);
    return kind !== undefined && potKindOf(kind) === p.kind;
  };
  const moving: PlacedPot[] = [];
  for (const p of pots)
    if (same(p)(p)) set(p, p);
    else moving.push(p);
  for (const p of moving)
    set(
      p,
      nearest(map, p, same(p)) ??
        nearest(map, p, (t) => water(t) !== undefined) ??
        p,
    );
}

/** The player's resume spot and a horse left here: off blocked and cut off tiles. The pet has no saved place. */
function movePeople(
  g: GameState,
  id: string,
  map: FarmMap,
  holds: ReadonlySet<string>,
  w: World,
  reach: ReadonlySet<string>,
): void {
  const open = (t: Spot) =>
    reach.has(tileKey(t.x, t.y)) &&
    !w.rocks.at(t.x, t.y) &&
    !w.twigs.at(t.x, t.y);
  const entry = map.entries.find(
    (e) => e.requires === undefined || holds.has(e.requires),
  );
  const move = (from: Spot, taken?: Spot): Spot => {
    const clear = (t: Spot) =>
      open(t) && !(taken && t.x === taken.x && t.y === taken.y);
    if (clear(from)) return { x: from.x, y: from.y };
    const to =
      nearest(map, from, (t) => clear(t) && !map.exitAt(t.x, t.y)) ??
      entry ??
      from;
    return { x: to.x, y: to.y };
  };
  if (g.at?.map === id) g.at = { map: id, ...move(g.at) };
  const horse = g.animals.horse.parked;
  if (horse?.map === id)
    g.animals.horse.parked = {
      map: id,
      ...move(horse, g.at?.map === id ? g.at : undefined),
    };
}
