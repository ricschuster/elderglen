import moved from "../content/relayout-farm.json";
import { tileBlockedNoHorse } from "./blocking";
import { cabinDoorTile, cabinMailboxTile, cabinRect } from "./cabins";
import { mapWithCabins } from "./cabinmap";
import { cabinBlockers } from "./cabinmove";
import type { Spot } from "./forage";
import { seedId } from "./items";
import type { FarmMap } from "./map";
import { FARM_STORE } from "./mapstore";
import { placeableById } from "./placeables";
import {
  buildingFrontAt,
  buildingRects,
  cabinAt,
  clearSoilUnder,
  doorAt,
  footprintAt,
  mapWithDoors,
  placedFootprint,
  placementBlockers,
  standingAt,
  type Blocker,
  type Placeable,
  keepsFront,
} from "./placement";
import { pondBlockers } from "./pond";
import { FISH_POND, POND_FOOTPRINT } from "./pondsite";
import { ringKeeps } from "./ringspot";
import type { GameState } from "./save";
import { tileKey } from "./tilekey";
import { SEED_STAGE } from "./trees";

/**
 * The farm's half of `relayout.ts` (note 147 F1): a farm map whose `layoutRev` went up. The farm is
 * the player's, so nothing is rebuilt: only what stands on ground the new map closes moves, to the
 * nearest tile that can be walked to, holds nothing and shuts nothing off. A crop with no soil left
 * comes back as its seed, or as the crop if it was ripe. Pure rules.
 */

interface Rect extends Spot {
  w: number;
  h: number;
}

/** Large stumps the new map puts elsewhere, by farm map: `[x, y, new x, new y]`, from revision 1. */
const STUMPS = moved.stumps as Record<string, number[][]>;

/** Open ground behind a house's roof, by farm map: `[x, y, w, h]`. Nothing is put down there, out of sight. */
const HIDDEN = moved.hidden as Record<string, number[]>;

/** The tile before a door that has moved, by farm map: whatever stands there goes, and nothing is put there. */
const DOORSTEPS = moved.doorsteps as Record<string, number[][]>;

const isDoorstep = (id: string, x: number, y: number): boolean =>
  (DOORSTEPS[id] ?? []).some(([dx, dy]) => dx === x && dy === y);

const inRect = (r: Rect, x: number, y: number) =>
  x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h;

const tilesOf = (r: Rect): Spot[] => {
  const out: Spot[] = [];
  for (let y = r.y; y < r.y + r.h; y++)
    for (let x = r.x; x < r.x + r.w; x++) out.push({ x, y });
  return out;
};

/** Every top left tile of the map, nearest first, then in reading order. */
function byDistance(map: FarmMap, from: Spot): Spot[] {
  const far = (t: Spot) => Math.abs(t.x - from.x) + Math.abs(t.y - from.y);
  return tilesOf({ x: 0, y: 0, w: map.width, h: map.height }).sort(
    (a, b) => far(a) - far(b) || a.y - b.y || a.x - b.x,
  );
}

/** What may stand under a building's new place: it is moved off in turn. Anything else keeps the building away. */
const MOVABLE = new Set([
  "a rock",
  "a tree",
  "a fruit tree",
  "a tea bush",
  "weeds",
  "a twig",
  "a growing crop",
  "a sprinkler",
  "a machine",
  "something on the ground",
  "forage",
  "a chest",
]);

/** The nearest place with nothing in the way, else the nearest with only things that can move. */
function siteFor(
  map: FarmMap,
  from: Spot,
  blockers: (x: number, y: number) => Blocker[],
): Spot | undefined {
  let second: Spot | undefined;
  for (const t of byDistance(map, from)) {
    const found = blockers(t.x, t.y);
    if (found.length === 0) return t;
    if (!second && found.every((b) => MOVABLE.has(b.why))) second = t;
  }
  return second;
}

/** Move each building the new walls cut into, with its door and mailbox. Returns the ground they took. */
function moveBuildings(g: GameState, raw: FarmMap, id: string): Rect[] {
  const shut = (tiles: Spot[]) =>
    tiles.some((t) => raw.isBlocked(t.x, t.y) || isDoorstep(id, t.x, t.y));
  const taken: Rect[] = [];
  for (const b of [
    "coop",
    "barn",
    "stable",
    "silo",
    "greenhouse",
  ] as Placeable[]) {
    const r = placedFootprint(g, b, id);
    if (!r) continue;
    const door = doorAt(b, r.x, r.y);
    const front = keepsFront(b) ? [{ x: door.x, y: door.y + 1 }] : [];
    if (!shut([...tilesOf(r), ...front])) continue;
    const to = siteFor(raw, r, (x, y) =>
      placementBlockers(g, raw, id, b, x, y),
    );
    if (!to) continue;
    if (b === "greenhouse") g.greenhouseSite = { x: to.x, y: to.y };
    else g.animals.sites[b] = { x: to.x, y: to.y };
    const d = doorAt(b, to.x, to.y);
    taken.push(footprintAt(b, to.x, to.y), { x: d.x, y: d.y + 1, w: 1, h: 1 });
  }
  for (const c of g.cabins?.cabins ?? []) {
    const door = cabinDoorTile(c);
    const front = { x: door.x, y: door.y + 1 };
    if (!shut([...tilesOf(cabinRect(c)), front, cabinMailboxTile(c)])) continue;
    const to = siteFor(raw, c, (x, y) => cabinBlockers(g, raw, id, c.id, x, y));
    if (!to) continue;
    Object.assign(c, { x: to.x, y: to.y });
    const m = cabinMailboxTile(c);
    const d = cabinDoorTile(c);
    taken.push(
      cabinRect(c),
      { ...m, w: 1, h: 1 },
      { x: d.x, y: d.y + 1, w: 1, h: 1 },
    );
  }
  for (const p of [...g.placed.each(FARM_STORE)]) {
    if (p.id !== FISH_POND) continue;
    if (!shut(tilesOf({ x: p.x, y: p.y, ...POND_FOOTPRINT }))) continue;
    g.placed.remove(FARM_STORE, p.x, p.y);
    const to =
      siteFor(raw, p, (x, y) =>
        pondBlockers(g, raw, id, x, y).map((b) =>
          b.why === "the ground is not clear" &&
          raw.isTillable(b.x, b.y) &&
          !g.trees.at(b.x, b.y)?.large
            ? { ...b, why: "a tree" }
            : b,
        ),
      ) ?? p;
    g.placed.add(FARM_STORE, { ...p, x: to.x, y: to.y });
    const owner = g.buildOwners?.[`pond:${p.x},${p.y}`];
    if (g.buildOwners && owner !== undefined) {
      delete g.buildOwners[`pond:${p.x},${p.y}`];
      g.buildOwners[`pond:${to.x},${to.y}`] = owner;
    }
    taken.push({ x: to.x, y: to.y, ...POND_FOOTPRINT });
  }
  for (const r of taken) clearSoilUnder(g, r);
  return taken;
}

/** Something to set down again. */
interface Owned extends Spot {
  /** Its footprint in tiles. */
  size: readonly [number, number];
  blocks: boolean;
  /** What it needs of its own tile besides being free. */
  needs?: (t: Spot) => boolean;
  put: (at: Spot) => void;
  /** With no tile anywhere: what comes back as goods instead. Absent: it stays where it was. */
  goods?: () => [string, number][];
}

/** Take everything off the tiles `shut` names, as a list to set down again. */
function liftOff(
  g: GameState,
  id: string,
  shut: (x: number, y: number) => boolean,
  soilAt: (t: Spot) => boolean,
): { owned: Owned[]; goods: (Spot & { item: string; n: number })[] } {
  const owned: Owned[] = [];
  const one = [1, 1] as const;
  const over = (p: Spot, [w, h]: readonly [number, number]) =>
    tilesOf({ x: p.x, y: p.y, w, h }).some((t) => shut(t.x, t.y));
  const on = <T extends Spot>(list: Iterable<T>): T[] =>
    [...list].filter((p) => over(p, one));

  for (const c of on(g.chests.each(id))) {
    g.chests.remove(id, c.x, c.y);
    owned.push({
      ...{ x: c.x, y: c.y, size: one, blocks: true },
      put: (at) => {
        const added = g.chests.add(id, at.x, at.y, c.id);
        if (added) Object.assign(added, c, { x: at.x, y: at.y });
      },
    });
  }
  for (const m of on(g.machines.each())) {
    if (m.map !== undefined) continue;
    g.machines.remove(m.x, m.y);
    owned.push({
      ...{ x: m.x, y: m.y, size: one, blocks: true },
      put: (at) => g.machines.add({ ...m, x: at.x, y: at.y }),
    });
  }
  for (const p of [...g.placed.each(FARM_STORE)]) {
    const def = placeableById(p.id);
    const size = def?.footprint ?? one;
    if (p.id === FISH_POND || !over(p, size)) continue;
    g.placed.remove(FARM_STORE, p.x, p.y);
    owned.push({
      ...{ x: p.x, y: p.y, size, blocks: def?.blocksWalking ?? true },
      put: (at) => g.placed.add(FARM_STORE, { ...p, x: at.x, y: at.y }),
    });
  }
  for (const s of on(g.sprinklers.each())) {
    g.sprinklers.remove(s.x, s.y);
    owned.push({
      ...{ x: s.x, y: s.y, size: one, blocks: true },
      put: (at) => {
        g.sprinklers.add(at.x, at.y, s.id);
        Object.assign(sprinklerAt(g, at) ?? {}, s, { x: at.x, y: at.y });
      },
    });
  }
  for (const t of on(g.fruitTrees.each())) {
    g.fruitTrees.remove(t.x, t.y);
    owned.push({
      ...{ x: t.x, y: t.y, size: one, blocks: true },
      put: (at) => {
        g.fruitTrees.add(at.x, at.y, t.id);
        Object.assign(g.fruitTrees.at(at.x, at.y)!, t, { x: at.x, y: at.y });
      },
    });
  }
  for (const t of on(g.teaBushes.each())) {
    g.teaBushes.remove(t.x, t.y);
    owned.push({
      ...{ x: t.x, y: t.y, size: one, blocks: true },
      put: (at) => {
        g.teaBushes.add(at.x, at.y);
        Object.assign(g.teaBushes.at(at.x, at.y)!, t, { x: at.x, y: at.y });
      },
    });
  }
  // No tree on the farm says who planted it, so every one is kept. The large stumps have moved by now.
  for (const t of on(g.trees.each())) {
    if (t.large) continue;
    g.trees.remove(t.x, t.y);
    owned.push({
      ...{ x: t.x, y: t.y, size: one },
      blocks: t.stump || t.stage > SEED_STAGE,
      put: (at) => {
        g.trees.add(at.x, at.y, t.stage);
        Object.assign(g.trees.at(at.x, at.y)!, t, { x: at.x, y: at.y });
      },
    });
  }
  const plots = g.farm.save();
  // Also a plot on open ground that is soil no longer: a road may cross the field now.
  for (const { x, y, plot } of [...g.farm.each()]) {
    if (!shut(x, y) && soilAt({ x, y })) continue;
    const ripe = g.farm.isRipe(x, y);
    delete plots[tileKey(x, y)];
    if (!plot.crop && !plot.fertilizer) continue;
    owned.push({
      ...{ x, y, size: one, blocks: false },
      needs: soilAt,
      put: (at) => {
        const now = g.farm.save();
        now[tileKey(at.x, at.y)] = plot;
        g.farm.load(now);
      },
      goods: () => [
        ...(plot.crop
          ? [
              [ripe ? plot.crop.id : seedId(plot.crop.id), 1] as [
                string,
                number,
              ],
            ]
          : []),
        ...(plot.fertilizer ? [[plot.fertilizer, 1] as [string, number]] : []),
      ],
    });
  }
  g.farm.load(plots);
  for (const t of on(g.grass.each())) {
    g.grass.remove(t.x, t.y);
    owned.push({
      ...{ x: t.x, y: t.y, size: one, blocks: false },
      needs: (at) => !g.grass.at(at.x, at.y),
      put: (at) => g.grass.add(at.x, at.y),
    });
  }
  // Wild litter is nobody's.
  for (const r of on(g.rocks.each())) g.rocks.remove(r.x, r.y);
  for (const w of on(g.weeds.each())) g.weeds.remove(w.x, w.y);
  for (const t of on(g.twigs.each())) g.twigs.remove(t.x, t.y);
  const goods = on(g.ground.each()).map((p) => ({
    ...{ x: p.x, y: p.y, item: p.id, n: p.count },
  }));
  g.ground.load(g.ground.save().filter((p) => !shut(p.x, p.y)));
  return { owned, goods };
}

const sprinklerAt = (g: GameState, at: Spot) =>
  [...g.sprinklers.each()].find((s) => s.x === at.x && s.y === at.y);

/** Bring the farm of a loaded save up to its map `raw`. Returns the tiles that can be walked to. */
export function relayoutFarm(
  g: GameState,
  id: string,
  raw: FarmMap,
): { map: FarmMap; reach: ReadonlySet<string> } {
  const isShut = (map: FarmMap, x: number, y: number) =>
    tileBlockedNoHorse(
      { state: g, map, mapId: id, rocks: g.rocks, festivalShut: () => false },
      x,
      y,
    );
  const build = () => mapWithCabins(g, mapWithDoors(g, raw, id));
  let map = build();
  /** The tiles that block now, read again after each change (`look`). */
  let blocked = new Set<string>();
  const look = () => {
    blocked = new Set(
      byDistance(map, { x: 0, y: 0 })
        .filter((t) => isShut(map, t.x, t.y))
        .map((t) => tileKey(t.x, t.y)),
    );
    reach = walk();
  };
  let reach = new Set<string>();
  /** Tiles walked to from the map's entries. `solid` stands in the way too. */
  const walk = (solid: ReadonlySet<string> = new Set()): Set<string> => {
    const seen = new Set<string>();
    const queue: Spot[] = [];
    const visit = (x: number, y: number) => {
      const k = tileKey(x, y);
      if (seen.has(k) || solid.has(k) || blocked.has(k)) return;
      if (x < 0 || y < 0 || x >= map.width || y >= map.height) return;
      seen.add(k);
      queue.push({ x, y });
    };
    for (const e of map.entries) if (!e.requires) visit(e.x, e.y);
    for (let i = 0; i < queue.length; i++) {
      const { x, y } = queue[i]!;
      visit(x + 1, y);
      visit(x - 1, y);
      visit(x, y + 1);
      visit(x, y - 1);
    }
    return seen;
  };

  const [hx, hy, hw, hh] = HIDDEN[id] ?? [];
  const hidden =
    hx === undefined ? undefined : { x: hx, y: hy!, w: hw!, h: hh! };
  const litter = (t: Spot) =>
    !!g.rocks.at(t.x, t.y) || g.weeds.at(t.x, t.y) || g.twigs.at(t.x, t.y);
  /** Litter that would have to go first is allowed only when `clearing`. */
  const free = (t: Spot, clearing: boolean): boolean => {
    if (!map.canPlantTree(t.x, t.y) || buildingFrontAt(g, id, t.x, t.y))
      return false;
    if (hidden && inRect(hidden, t.x, t.y)) return false;
    if (isDoorstep(id, t.x, t.y)) return false;
    if (clearing && litter(t)) {
      // Only the litter itself may be in the way, and a neighbour must be walked to.
      return (
        !g.trees.at(t.x, t.y) &&
        !g.fruitTrees.at(t.x, t.y) &&
        !g.teaBushes.at(t.x, t.y) &&
        !g.sprinklers.at(t.x, t.y) &&
        !g.machines.at(t.x, t.y) &&
        !g.chests.at(id, t.x, t.y) &&
        !g.placed.covering(FARM_STORE, t.x, t.y) &&
        !g.farm.plotAt(t.x, t.y) &&
        !ringKeeps(g, t.x, t.y) &&
        !cabinAt(g, id, t.x, t.y) &&
        [1, -1].some(
          (d) =>
            reach.has(tileKey(t.x + d, t.y)) ||
            reach.has(tileKey(t.x, t.y + d)),
        )
      );
    }
    return (
      standingAt(g, id, t.x, t.y) === undefined && reach.has(tileKey(t.x, t.y))
    );
  };
  const clear = (tiles: Spot[]) => {
    for (const t of tiles) {
      g.rocks.remove(t.x, t.y);
      g.weeds.remove(t.x, t.y);
      g.twigs.remove(t.x, t.y);
    }
  };
  const fits = (o: Omit<Owned, "put">, at: Spot, clearing: boolean) => {
    const tiles = tilesOf({ x: at.x, y: at.y, w: o.size[0], h: o.size[1] });
    if (!tiles.every((t) => free(t, clearing) && (o.needs?.(t) ?? true)))
      return false;
    if (!o.blocks) return true;
    const solid = new Set(tiles.map((t) => tileKey(t.x, t.y)));
    const lost = tiles.filter((t) => reach.has(tileKey(t.x, t.y))).length;
    const after = walk(solid);
    // Nothing is shut off, and what was set down before can still be got at.
    return (
      after.size === reach.size - lost &&
      setDown.every((r) =>
        tilesOf({ x: r.x - 1, y: r.y, w: r.w + 2, h: r.h })
          .concat(tilesOf({ x: r.x, y: r.y - 1, w: r.w, h: r.h + 2 }))
          .some((t) => after.has(tileKey(t.x, t.y))),
      )
    );
  };
  const setDown: Rect[] = [];
  const settle = (o: Owned, first?: Spot): boolean => {
    const order = byDistance(map, first ?? o);
    const at =
      (first && fits(o, first, true) ? first : undefined) ??
      order.find((t) => fits(o, t, false)) ??
      order.find((t) => fits(o, t, true));
    if (!at) return false;
    clear(tilesOf({ x: at.x, y: at.y, w: o.size[0], h: o.size[1] }));
    o.put(at);
    if (o.blocks)
      setDown.push({ x: at.x, y: at.y, w: o.size[0], h: o.size[1] });
    look();
    return true;
  };

  // The large stumps first: they keep their state, whole or growing back.
  for (const [x, y, nx, ny] of STUMPS[id] ?? []) {
    const t = [...g.trees.each()].find(
      (s) => s.large && s.x === x && s.y === y,
    );
    if (!t) continue;
    g.trees.remove(t.x, t.y);
    look();
    const put = (at: Spot) => {
      g.trees.add(at.x, at.y, t.stage);
      Object.assign(g.trees.at(at.x, at.y)!, t, { x: at.x, y: at.y });
    };
    const o: Owned = {
      ...{ x: t.x, y: t.y, size: [2, 2], blocks: true, put },
      needs: (s) => !map.isTillable(s.x, s.y),
    };
    // Off the soil if there is room, else on it: back where it was it would stand in the house.
    const first = { x: nx!, y: ny! };
    if (!settle(o, first) && !settle({ ...o, needs: undefined }, first)) put(t);
  }

  const taken = moveBuildings(g, raw, id);
  map = build();
  const shut = (x: number, y: number) =>
    raw.isBlocked(x, y) ||
    isDoorstep(id, x, y) ||
    taken.some((r) => inRect(r, x, y));
  const { owned, goods } = liftOff(g, id, shut, (t) =>
    map.isTillable(t.x, t.y),
  );
  look();
  for (const o of owned.sort((a, b) => a.y - b.y || a.x - b.x)) {
    if (settle(o)) continue;
    if (o.goods)
      for (const [item, n] of o.goods())
        goods.push({ x: o.x, y: o.y, item, n });
    else o.put(o);
  }
  // Goods may lie on a road or among crops, but not in a doorway or under a cabin nobody owns yet.
  const housed = [
    ...buildingRects(g, id),
    ...(g.cabins?.cabins ?? []).map((c) => cabinRect(c)),
  ];
  for (const p of goods) {
    const at = byDistance(map, p).find(
      (t) =>
        reach.has(tileKey(t.x, t.y)) &&
        !map.exitAt(t.x, t.y) &&
        !(hidden && inRect(hidden, t.x, t.y)) &&
        !housed.some((r) => inRect(r, t.x, t.y)),
    );
    g.ground.drop(at?.x ?? p.x, at?.y ?? p.y, p.item, p.n);
  }
  return { map, reach };
}
