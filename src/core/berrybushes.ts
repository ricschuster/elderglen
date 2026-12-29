import data from "../content/berry-bushes.json";
import { areaMaps } from "./areas";
import { dateOf, type Season } from "./calendar";
import { maps } from "../content/maps";
import type { GameState } from "./save";
import { sceneryAt, type SceneryMark } from "./scenerymark";
import { tileKey } from "./tilekey";

/**
 * Berry bushes (`docs/design/152_berry_bushes.md`). For a few days in spring and in fall the leafy
 * bushes of the village and the wild maps fill with berries, and a shake brings them down. The
 * bushes are the maps' own scenery; only which ones are full is kept. Pure rules; the numbers are
 * data in `src/content/berry-bushes.json`.
 */
export const BERRY_FILL_CHANCE = data.fillChance;
export const BERRY_XP = data.xpPerBerry;

interface BerryDays {
  season: Season;
  from: number;
  to: number;
  berry: string;
}
export const BERRY_SEASONS = data.seasons as BerryDays[];

/** The berry the bushes bear on a day, if it is one of the berry days. */
export function berryOn(day: number): string | undefined {
  const { season, dayOfSeason } = dateOf(day);
  return BERRY_SEASONS.find(
    (s) => s.season === season && dayOfSeason >= s.from && dayOfSeason <= s.to,
  )?.berry;
}

/** The days a berry hangs on the bushes, for the guide. Undefined for goods that never do. */
export const berryDaysOf = (berry: string): BerryDays | undefined =>
  BERRY_SEASONS.find((s) => s.berry === berry);

/** Berries one shake brings down. */
export const berryCount = (foragingLevel: number): number =>
  1 + Math.floor(foragingLevel / data.levelsPerBerry);

/** The maps whose bushes bear: the wild ones and the village. */
export const berryMaps = (): string[] => [...areaMaps(), ...data.towns];

/** The bushes of a map that can bear, by their markers. */
export const bearers = (mapId: string): SceneryMark[] =>
  berryMaps().includes(mapId)
    ? maps.get(mapId).scenery.filter((m) => data.bushes.includes(m.art))
    : [];

/** The full bushes as saved, and as guests are told of them: the map and the tile of the marker. */
export type BerrySave = { map: string; x: number; y: number }[];

/** Which bushes of the valley hang full of berries. */
export class BerryBushes {
  private full = new Map<string, Set<string>>();

  save(): BerrySave {
    return [...this.full].flatMap(([map, keys]) =>
      [...keys].map((k) => {
        const [x, y] = k.split(",").map(Number) as [number, number];
        return { map, x, y };
      }),
    );
  }

  /** Set from a save or the network. Anything that is not a bearing bush is skipped. */
  load(raw: unknown): void {
    this.full.clear();
    if (!Array.isArray(raw)) return;
    for (const e of raw as unknown[]) {
      if (typeof e !== "object" || e === null) continue;
      const { map, x, y } = e as { map?: unknown; x?: unknown; y?: unknown };
      if (
        typeof map === "string" &&
        bearers(map).some((m) => m.x === x && m.y === y)
      )
        this.fill(map, x as number, y as number);
    }
  }

  has(mapId: string, x: number, y: number): boolean {
    return this.full.get(mapId)?.has(tileKey(x, y)) === true;
  }

  fill(mapId: string, x: number, y: number): void {
    const keys = this.full.get(mapId) ?? new Set<string>();
    keys.add(tileKey(x, y));
    this.full.set(mapId, keys);
  }

  empty(mapId: string, x: number, y: number): void {
    this.full.get(mapId)?.delete(tileKey(x, y));
  }

  /**
   * Overnight, on the new day's date: in the berry days every empty bush may fill and a full one
   * stays full; on any other day the bushes are bare. No roll is made outside the berry days.
   */
  endDay(day: number, random: () => number): void {
    if (berryOn(day) === undefined) return this.full.clear();
    for (const mapId of berryMaps())
      for (const { x, y } of bearers(mapId))
        if (!this.has(mapId, x, y) && random() < BERRY_FILL_CHANCE)
          this.fill(mapId, x, y);
  }
}

/** The full bush standing on a tile, and its berry. A wide bush is reached from any tile of its foot. */
export function berryBushAt(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): { x: number; y: number; berry: string } | undefined {
  const berry = berryOn(g.day.clock.day);
  if (berry === undefined) return undefined;
  const bush = bearers(mapId).find(
    (m) => g.berries.has(mapId, m.x, m.y) && sceneryAt([m], x, y),
  );
  return bush && { x: bush.x, y: bush.y, berry };
}
