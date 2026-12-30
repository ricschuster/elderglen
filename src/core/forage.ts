import type { Season } from "./calendar";
import forageData from "../content/forage.json";
import {
  forageAreaOf,
  forageCap,
  forageWeights,
  pickForage,
  tableCapOf,
  type ForageArea,
  type WeightedForage,
} from "./forageareas";
import { tileKey } from "./tilekey";

export interface ForageDef {
  id: string;
  name: string;
  seasons: Season[];
  sellPrice: number;
  /** Energy restored when eaten. Absent for goods that are not food. */
  energy?: number;
  /** Wild fruit can be preserved. Other forage cannot. */
  produce?: "fruit";
  /** A rare find: a small share of spawns in its season, not a common good. */
  rare?: boolean;
  /** An edible mushroom: the dehydrator takes it, and the mushroom cave grows it. */
  mushroom?: boolean;
  /** Hangs on bushes in its berry days only (note 152), so it never lies on the ground. */
  bush?: boolean;
  /** Turned up by tilling farm soil, not found on forage spots. */
  soil?: boolean;
}

export const FORAGE = forageData as ForageDef[];

export function forageById(id: string): ForageDef | undefined {
  return FORAGE.find((f) => f.id === id);
}

export interface Spot {
  x: number;
  y: number;
}

/** Most spots that hold wild goods on one day, as a share of candidate spots. */
export const MAX_FILL = 0.25;

/** Share of forage spawns that are a rare find, when one is in season. Placeholder (note 07). */
export const RARE_CHANCE = 0.05;

/** The day's wild goods as saved: rolled once, then stored (note 52). */
export type ForageSave = Array<{ x: number; y: number; id: string }>;

/** Wild goods lying on the ground. They reset each morning. */
export class ForageField {
  private found = new Map<string, string>();
  /** True once `load` has set the field from a save, so a load does not roll it again. */
  loaded = false;

  save(): ForageSave {
    return [...this.each()];
  }

  /** Set the field from a save. Anything malformed is skipped. */
  load(raw: unknown): void {
    if (!Array.isArray(raw)) return;
    this.found.clear();
    for (const e of raw) {
      if (typeof e !== "object" || e === null) continue;
      const { x, y, id } = e as { x: unknown; y: unknown; id: unknown };
      if (Number.isInteger(x) && Number.isInteger(y) && typeof id === "string")
        this.found.set(`${x as number},${y as number}`, id);
    }
    this.loaded = true;
  }

  itemAt(x: number, y: number): string | undefined {
    return this.found.get(tileKey(x, y));
  }

  /** Every good on the ground with its tile, for drawing. */
  *each(): Generator<{ x: number; y: number; id: string }> {
    for (const [k, id] of this.found) {
      const [x, y] = k.split(",").map(Number) as [number, number];
      yield { x, y, id };
    }
  }

  get count(): number {
    return this.found.size;
  }

  /** Clear yesterday's leftovers and scatter new goods for the season. */
  respawn(season: Season, spots: Spot[], random: () => number): void {
    this.found.clear();
    const inSeason = FORAGE.filter(
      (f) => f.seasons.includes(season) && !f.bush,
    );
    const options = inSeason.filter((f) => !f.rare);
    const rares = inSeason.filter((f) => f.rare);
    if (options.length === 0) return;
    const pool = [...spots];
    const target = Math.floor(random() * (pool.length * MAX_FILL + 1));
    for (let i = 0; i < target && pool.length > 0; i++) {
      const spot = pool.splice(
        Math.floor(random() * pool.length),
        1,
      )[0] as Spot;
      const pickFrom =
        rares.length > 0 && random() < RARE_CHANCE ? rares : options;
      const def = pickFrom[Math.floor(random() * pickFrom.length)] as ForageDef;
      this.found.set(tileKey(spot.x, spot.y), def.id);
    }
  }

  /**
   * Scatter the day's goods on a map with its own forage area: up to the area's
   * cap of points, each given a good from the weight table of its region
   * (`tableOf`), with no rare chance on top. Without an area for the map this
   * is the shared pool (`respawn`). `extra` goods are laid over the caps
   * (Tracker), only where the season grows something.
   */
  respawnArea(
    mapId: string,
    season: Season,
    spots: Spot[],
    tableOf: (spot: Spot) => string,
    random: () => number,
    area: ForageArea | undefined = forageAreaOf(mapId),
    extra = 0,
  ): void {
    if (area === undefined) {
      this.respawn(season, spots, random);
      const goods = FORAGE.filter(
        (f) => f.seasons.includes(season) && !f.bush && !f.rare,
      );
      this.layExtra(extra, spots, random, () =>
        goods.map((f) => ({ id: f.id, weight: 1 })),
      );
      return;
    }
    this.found.clear();
    // A patch fills every point of its region and stays out of the cap.
    const pool: Spot[] = [];
    for (const spot of spots) {
      const patch = area.patches?.[tableOf(spot)];
      if (patch === undefined) pool.push(spot);
      else {
        const id = patch[season];
        if (id !== undefined) this.found.set(tileKey(spot.x, spot.y), id);
      }
    }
    // A table with its own cap is filled to it, apart from the rest (the delta's
    // marsh, beach and tide pools). A fractional cap adds a point on that chance.
    const own = new Map<string, Spot[]>();
    const shared: Spot[] = [];
    for (const spot of pool) {
      const table = tableOf(spot);
      if (tableCapOf(area, table, season) === undefined) shared.push(spot);
      else own.set(table, [...(own.get(table) ?? []), spot]);
    }
    const fill = (spots: Spot[], target: number) => {
      const n = Math.min(target, spots.length);
      for (let i = 0; i < n; i++) {
        const spot = spots.splice(
          Math.floor(random() * spots.length),
          1,
        )[0] as Spot;
        const id = pickForage(
          forageWeights(area, tableOf(spot), season),
          random,
        );
        if (id !== undefined) this.found.set(tileKey(spot.x, spot.y), id);
      }
    };
    for (const [table, spots] of own) {
      const cap = tableCapOf(area, table, season) ?? 0;
      const whole = Math.floor(cap);
      fill(spots, whole + (random() < cap - whole ? 1 : 0));
    }
    fill(shared, forageCap(area, season));
    this.layExtra(extra, pool, random, (spot) => {
      const table = tableOf(spot);
      const cap = tableCapOf(area, table, season) ?? forageCap(area, season);
      return cap > 0 ? forageWeights(area, table, season) : [];
    });
  }

  /** Lay up to `n` more goods on free spots that grow something (`goodsAt`). */
  private layExtra(
    n: number,
    spots: Spot[],
    random: () => number,
    goodsAt: (spot: Spot) => WeightedForage[],
  ): void {
    const open = spots.filter(
      (s) => !this.itemAt(s.x, s.y) && goodsAt(s).length > 0,
    );
    for (let i = 0; i < n && open.length > 0; i++) {
      const spot = open.splice(Math.floor(random() * open.length), 1)[0]!;
      const id = pickForage(goodsAt(spot), random);
      if (id !== undefined) this.lay(spot.x, spot.y, id);
    }
  }

  /** Put one good on the ground. */
  lay(x: number, y: number, id: string): void {
    this.found.set(tileKey(x, y), id);
  }

  /** Pick up whatever lies at a spot. Returns the item id, if any. */
  collect(x: number, y: number): string | undefined {
    const id = this.itemAt(x, y);
    this.found.delete(tileKey(x, y));
    return id;
  }
}
