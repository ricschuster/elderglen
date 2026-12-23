// The headless player: the real core rules, plus the two things the scene
// supplies, a position on a map and the passing of game time (note 98).
import { holdsOf } from "../../src/core/worldflags";
import { counterShopId, counterShutLine } from "../../src/core/shophours";
import { SHOPS } from "../../src/core/villagers";
import { maps } from "../../src/content/maps";
import { HOUSE_MAP, houseVisibleTier, isHouseMap } from "../../src/core/house";
import { bedOf } from "../../src/core/homes";
import { LOCAL_PLAYER } from "../../src/core/players";
import { FarmMap } from "../../src/core/map";
import {
  floorLayout,
  floorMapJson,
  mineFloorOf,
  mineMapId,
} from "../../src/core/mines";
import type { GameState } from "../../src/core/save";
import { enterArea, isAreaMap, leaveArea } from "../../src/core/areas";
import {
  BARN_BUILT,
  BARN_MAP,
  COOP_BUILT,
  COOP_MAP,
  barnVisibleTier,
  coopVisibleTier,
  passAnimalTime,
} from "../../src/core/animals";

export interface Spot {
  x: number;
  y: number;
}

/** The scene's walking speed, in pixels per real second (`SPEED` in FarmScene). */
const SPEED = 80;
/** Game minutes per real second: a 7 s tick is 10 game minutes in FarmScene. */
const MINUTES_PER_SECOND = 10 / 7;

/**
 * Tunable time model. Walking is counted in four-way tiles, but the player
 * moves diagonally, so a tile costs less than its straight-line time.
 * `action` is the real time of one key press, turn and swing included. Screens
 * (shop, hall, bin) pause the farm, so they cost nothing.
 */
export const TIME = {
  diagonal: 0.9,
  action: 0.5,
  transition: 0.5,
};

const STEPS = [
  [1, 0],
  [-1, 0],
  [0, 1],
  [0, -1],
] as const;

interface Dist {
  width: number;
  height: number;
  d: Int32Array;
}

/** Breadth-first steps from `from` over the open tiles of a solid grid. */
function floodFrom(
  width: number,
  height: number,
  solid: Uint8Array,
  from: Spot,
): Dist {
  const d = new Int32Array(width * height).fill(-1);
  const queue = new Int32Array(width * height);
  let tail = 0;
  queue[tail++] = from.y * width + from.x;
  d[queue[0] as number] = 0;
  for (let i = 0; i < tail; i++) {
    const at = queue[i] as number;
    const x = at % width;
    const y = (at - x) / width;
    for (const [dx, dy] of STEPS) {
      const nx = x + dx;
      const ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
      const next = ny * width + nx;
      if (d[next] !== -1 || solid[next] === 1) continue;
      d[next] = (d[at] as number) + 1;
      queue[tail++] = next;
    }
  }
  return { width, height, d };
}

/** Steps to a tile, or undefined if it is off the map or unreachable. */
function steps(dist: Dist, x: number, y: number): number | undefined {
  if (x < 0 || y < 0 || x >= dist.width || y >= dist.height) return undefined;
  const v = dist.d[y * dist.width + x] as number;
  return v < 0 ? undefined : v;
}

/** Where the player is: a map, and a tile on it. */
export class Walker {
  mapId: string;
  pos: Spot;
  /** Whole game minutes still to pass; the clock moves in whole minutes. */
  private owed = 0;
  minutesWalked = 0;

  constructor(private readonly g: GameState) {
    this.mapId = HOUSE_MAP;
    this.pos = this.adjacentTo(this.map, bed(this.g));
  }

  private floorMaps = new Map<string, FarmMap>();

  get map(): FarmMap {
    const floor = mineFloorOf(this.mapId);
    if (floor === undefined)
      return maps.getWith(this.mapId, this.holds(), this.tierOf(this.mapId));
    // A mine floor is made from the day and the floor, as the scene does.
    const day = this.g.day.clock.day;
    const key = `${floor}@${day}`;
    let m = this.floorMaps.get(key);
    if (!m) {
      m = FarmMap.fromTiled(floorMapJson(floorLayout(floor, day)));
      this.floorMaps.set(key, m);
    }
    return m;
  }

  /** The holds the scene raises for the farm's buildings, on top of the world flags. */
  private holds(): Set<string> {
    const holds = holdsOf(this.g);
    if (this.g.animals.coopBuilt) holds.add(COOP_BUILT);
    if (this.g.animals.barnBuilt) holds.add(BARN_BUILT);
    return holds;
  }

  /** The look of a building a map shows: the house, coop and barn grow with their tier. */
  private tierOf(id: string): number {
    if (isHouseMap(id)) return houseVisibleTier(this.g.houseTier);
    if (id === COOP_MAP) return coopVisibleTier(this.g.animals.tier);
    if (id === BARN_MAP) return barnVisibleTier(this.g.animals.barnTier);
    return 0;
  }

  /** The mine floor the player is on, if any. */
  get floor(): number | undefined {
    return mineFloorOf(this.mapId);
  }

  /** Change map, swapping an outdoor area's own world (trees, rocks, forage, spots) into the state as the scene does. */
  private setMap(id: string): void {
    this.mapId = id;
    if (isAreaMap(id)) enterArea(this.g, id);
    else leaveArea(this.g);
  }

  /** Walk to the stairs in the mine hall and go down to a floor. */
  descend(floor: number): boolean {
    if (!this.goToService("mine", "stairs")) return false;
    const day = this.g.day.clock.day;
    this.g.mines.visit(floor, day);
    this.spend(TIME.transition);
    this.setMap(mineMapId(floor));
    this.pos = floorLayout(floor, day).arrive;
    return true;
  }

  /** Pass game minutes, as whole minutes on the clock. */
  spend(minutes: number): void {
    this.owed += minutes;
    const whole = Math.floor(this.owed);
    if (whole > 0) {
      this.owed -= whole;
      const from = this.g.day.clock.minutes;
      this.g.day.act(0, whole);
      // The animals walk out and in with the clock, as the game's tick does (note 140).
      passAnimalTime(this.g, from, this.g.day.clock.minutes);
    }
  }

  /** Four-way walking distances from `from`, -1 where it cannot be reached. */
  private distances(map: FarmMap, from: Spot): Dist {
    // Distances from a tile change only when the trees that block change (a map
    // with no soil has none of ours), so keep them per map and tree signature.
    const sig = map.hasSoil ? this.treeSig() : "";
    let memo = this.dists.get(map);
    if (!memo || memo.sig !== sig) {
      memo = { sig, solid: this.solidGrid(map), byFrom: new Map() };
      this.dists.set(map, memo);
    }
    const key = from.y * map.width + from.x;
    const hit = memo.byFrom.get(key);
    if (hit) return hit;
    const d = floodFrom(map.width, map.height, memo.solid, from);
    memo.byFrom.set(key, d);
    return d;
  }

  private readonly dists = new WeakMap<
    FarmMap,
    { sig: string; solid: Uint8Array; byFrom: Map<number, Dist> }
  >();

  /** The trees as far as blocking goes: changes when one is planted, grows, is felled or regrows. */
  private treeSig(): string {
    const parts: string[] = [];
    for (const t of this.g.trees.each())
      parts.push(
        `${t.x},${t.y},${t.stage},${t.stump ? 1 : 0},${t.large ? 1 : 0},${t.regrow ?? ""}`,
      );
    return parts.join(";");
  }

  /** 1 on every tile the player cannot walk: the map's own blocks, and trees on a map with soil. */
  private solidGrid(map: FarmMap): Uint8Array {
    const { width, height } = map;
    const solid = new Uint8Array(width * height);
    for (let y = 0; y < height; y++)
      for (let x = 0; x < width; x++)
        if (map.isBlocked(x, y) || (map.hasSoil && this.g.trees.blocks(x, y)))
          solid[y * width + x] = 1;
    return solid;
  }

  private walkMinutes(tiles: number): number {
    return (
      ((tiles * this.map.tileSize * TIME.diagonal) / SPEED) * MINUTES_PER_SECOND
    );
  }

  /** A walkable tile next to `target`, only used to place the player. */
  private adjacentTo(map: FarmMap, target: Spot): Spot {
    for (const [dx, dy] of [
      [0, 1],
      [1, 0],
      [-1, 0],
      [0, -1],
    ] as const) {
      const s = { x: target.x + dx, y: target.y + dy };
      if (!map.isBlocked(s.x, s.y)) return s;
    }
    return target;
  }

  /** Walk cost in minutes to stand beside each target, Infinity where there is no way. */
  costsNextTo(targets: Spot[]): number[] {
    const dist = this.distances(this.map, this.pos);
    return targets.map((t) =>
      this.walkMinutes(this.tilesNextTo(t, dist)?.tiles ?? Infinity),
    );
  }

  private tilesNextTo(
    target: Spot,
    dist: Dist = this.distances(this.map, this.pos),
  ): { tiles: number; at: Spot } | undefined {
    let best: { tiles: number; at: Spot } | undefined;
    for (const [dx, dy] of [
      [0, 0],
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
    ] as const) {
      const at = { x: target.x + dx, y: target.y + dy };
      const tiles = steps(dist, at.x, at.y);
      if (tiles !== undefined && (!best || tiles < best.tiles))
        best = { tiles, at };
    }
    return best;
  }

  /**
   * The first tree to fell so that a way out of this map opens again, when wild
   * trees have grown it shut. Undefined when every exit can be reached.
   */
  treeInTheWay(skip: ReadonlySet<string>): Spot | undefined {
    const map = this.map;
    const open = this.distances(map, this.pos);
    for (const e of map.exits) {
      if (e.map === "") continue;
      const tiles: Spot[] = [];
      for (let x = e.x; x < e.x + e.w; x++)
        for (let y = e.y; y < e.y + e.h; y++) tiles.push({ x, y });
      if (tiles.some((t) => steps(open, t.x, t.y) !== undefined)) continue;
      // The way there if no tree stood: its first tree from here is the one to fell.
      const solid = new Uint8Array(map.width * map.height);
      for (let y = 0; y < map.height; y++)
        for (let x = 0; x < map.width; x++)
          if (map.isBlocked(x, y) || skip.has(`${x},${y}`))
            solid[y * map.width + x] = 1;
      const through = floodFrom(map.width, map.height, solid, this.pos);
      let at = tiles.find((t) => steps(through, t.x, t.y) !== undefined);
      let first: Spot | undefined;
      while (at && (steps(through, at.x, at.y) as number) > 0) {
        if (this.g.trees.blocks(at.x, at.y)) first = at;
        const here: Spot = at;
        const d = steps(through, here.x, here.y) as number;
        at = STEPS.map(([dx, dy]) => ({ x: here.x + dx, y: here.y + dy })).find(
          (n) => steps(through, n.x, n.y) === d - 1,
        );
      }
      if (first) return first;
    }
    return undefined;
  }

  /** Walk to stand beside a tile on this map. False if it cannot be reached. */
  goNextTo(target: Spot): boolean {
    const way = this.tilesNextTo(target);
    if (!way) return false;
    this.minutesWalked += this.walkMinutes(way.tiles);
    this.spend(this.walkMinutes(way.tiles));
    this.pos = way.at;
    return true;
  }

  /** Walk onto the nearest tile of an exit, then arrive at its entry. */
  private through(exitId: string): void {
    const exit = this.map.exits.find((e) => e.id === exitId);
    if (!exit) throw new Error(`no exit ${exitId} on ${this.mapId}`);
    const dist = this.distances(this.map, this.pos);
    let best: { tiles: number; at: Spot } | undefined;
    for (let x = exit.x; x < exit.x + exit.w; x++)
      for (let y = exit.y; y < exit.y + exit.h; y++) {
        const tiles = steps(dist, x, y);
        if (tiles !== undefined && (!best || tiles < best.tiles))
          best = { tiles, at: { x, y } };
      }
    if (!best) throw new Error(`exit ${exitId} unreachable on ${this.mapId}`);
    this.minutesWalked += this.walkMinutes(best.tiles);
    this.spend(this.walkMinutes(best.tiles) + TIME.transition);
    // Climbing from one mine floor to the one above arrives at that floor's stair.
    const above = mineFloorOf(exit.map);
    const entry =
      above !== undefined
        ? floorLayout(above, this.g.day.clock.day).arrive
        : maps.get(exit.map, this.tierOf(exit.map)).entry(exit.entry);
    if (!entry) throw new Error(`no entry ${exit.entry} on ${exit.map}`);
    this.setMap(exit.map);
    this.pos = { x: entry.x, y: entry.y };
  }

  /**
   * Change to another map by the fewest doors, over the map graph: the farm
   * joins the house and the rest, and the Mines now lie farm, Forest, Mountain,
   * mine hall (note 74).
   */
  enter(dest: string): void {
    if (this.mapId === dest) return;
    // Climb out of the mine one floor at a time, by the ladder up.
    while (this.floor !== undefined) this.through("up");
    if (this.mapId === dest) return;
    const from = new Map<string, { prev: string; exit: string }>();
    const queue = [this.mapId];
    for (let i = 0; i < queue.length && !from.has(dest); i++) {
      const at = queue[i] as string;
      for (const e of maps.get(at).exits) {
        if (e.map === "" || !maps.ids.includes(e.map)) continue;
        if (e.map === this.mapId || from.has(e.map)) continue;
        from.set(e.map, { prev: at, exit: e.id });
        queue.push(e.map);
      }
    }
    if (!from.has(dest))
      throw new Error(`no way from ${this.mapId} to ${dest}`);
    const route: string[] = [];
    for (let at = dest; at !== this.mapId;) {
      const step = from.get(at) as { prev: string; exit: string };
      route.unshift(step.exit);
      at = step.prev;
    }
    for (const exit of route) this.through(exit);
  }

  /** `enter` that stays where it is when a door is grown over with trees today. */
  go(dest: string): void {
    try {
      this.enter(dest);
    } catch (e) {
      if (!String(e).includes("unreachable")) throw e;
    }
  }

  /** `enter`, but false when a door is grown over with trees today. */
  tryEnter(dest: string): boolean {
    try {
      this.enter(dest);
      return true;
    } catch {
      return false;
    }
  }

  /** Walk next to the player's bed piece in the house (note 134). */
  goToBed(): boolean {
    try {
      this.enter(HOUSE_MAP);
    } catch {
      return false;
    }
    return this.goNextTo(bed(this.g));
  }

  /** Walk to a service tile (the shop counter, the bin) and face it. */
  goToService(mapId: string, id: string): boolean {
    try {
      this.enter(mapId);
    } catch (e) {
      // A door grown over with trees cannot be reached today.
      return false;
    }
    const s = this.map.services.find((x) => x.id === id);
    return !!s && this.goNextTo(s) && this.counterOpen(s.kind);
  }

  /**
   * Shops keep the hours a player meets (note 79). Early in the day the player
   * waits at the counter; on a closed day or after hours there is nothing to buy.
   */
  private counterOpen(kind: string): boolean {
    const g = this.g;
    if (!counterShutLine(g, this.mapId, kind)) return true;
    const shop = SHOPS.find((x) => x.id === counterShopId(this.mapId, kind));
    if (!shop || g.day.clock.minutes >= shop.open) return false;
    const atOpening = {
      day: { clock: { day: g.day.clock.day, minutes: shop.open } },
      weather: g.weather,
      hall: g.hall,
    } as unknown as GameState;
    if (counterShutLine(atOpening, this.mapId, kind)) return false;
    this.spend(shop.open - g.day.clock.minutes);
    return !counterShutLine(g, this.mapId, kind);
  }

  /** Where the player wakes: beside the bed. Called when a day ends. */
  wake(): void {
    leaveArea(this.g);
    this.mapId = HOUSE_MAP;
    this.pos = this.adjacentTo(this.map, bed(this.g));
  }
}

/** The player's bed: the bed piece they wake on (note 134), or the no-bed fallback tile. */
function bed(g: GameState): Spot {
  return bedOf(g, LOCAL_PLAYER);
}
