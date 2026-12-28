import { FARM_STORE } from "./mapstore";
import { dateOf } from "./calendar";
import { variantHash } from "./dualgrid";
import type { GameState } from "./save";
import type { FarmMap } from "./map";
import type { Spot } from "./forage";

/**
 * Wild goods by the farm's gate to Hearthwell in the first days (note 148, players n5 and n6). The farm's own wild spots
 * all lie off the way from the house to the gate, so a new player could walk it for five days, with the hall and the
 * gifts both asking for wild things, and never meet one.
 */
export const WAYSIDE_DAYS = 10;
/** How near the gate they lie: inside the picture of a player who comes by. */
const NEAR = 3;
const FAR = 14;
const DEEP = 7;
const OTHERS = ["leek", "dandelion", "horseradish"] as const;

/** The day's goods: a daffodil for the hall or a friend, and two of the rest in turn. */
export const waysideGoods = (day: number): string[] => [
  "daffodil",
  OTHERS[day % 3]!,
  OTHERS[(day + 1) % 3]!,
];

const isFree = (g: GameState, map: FarmMap, { x, y }: Spot): boolean =>
  !map.isBlocked(x, y) &&
  !map.serviceAt(x, y) &&
  !g.farm.plotAt(x, y) &&
  !g.trees.at(x, y) &&
  !g.fruitTrees.at(x, y) &&
  !g.weeds.at(x, y) &&
  !g.rocks.at(x, y) &&
  !g.twigs.at(x, y) &&
  !g.grass.at(x, y) &&
  !g.sprinklers.at(x, y) &&
  !g.machines.at(x, y) &&
  !g.placed.covering(FARM_STORE, x, y) &&
  !g.chests.onFarm(x, y) &&
  !g.forage.itemAt(x, y) &&
  g.ground.at(x, y).length === 0;

/** Lay them out, after the farm's own goods of the day. It draws no luck, so nothing else of the night changes. */
export function layWayside(g: GameState, map: FarmMap): void {
  const { day } = g.day.clock;
  if (dateOf(day).season !== "spring" || day > WAYSIDE_DAYS) return;
  if (g.hall.complete("spring-foraging")) return;
  const gate = map.exits.find((e) => e.id === "hearthwell");
  if (!gate) return;
  const order = (s: Spot) => variantHash(s.x, s.y, day);
  const spots = map
    .tillableTiles()
    .filter((s) => {
      const dx = Math.abs(s.x - gate.x);
      const dy = Math.abs(s.y - gate.y);
      return (
        Math.max(dx, dy) >= NEAR && dx <= FAR && dy <= DEEP && isFree(g, map, s)
      );
    })
    .sort((a, b) => order(a) - order(b));
  const laid: Spot[] = [];
  for (const id of waysideGoods(day)) {
    const at = spots.find((s) =>
      laid.every((l) => Math.abs(l.x - s.x) + Math.abs(l.y - s.y) >= 3),
    );
    if (!at) return;
    laid.push(at);
    g.forage.lay(at.x, at.y, id);
  }
}
