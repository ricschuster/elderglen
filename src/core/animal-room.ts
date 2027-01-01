// The things in the coop and the barn that are worked by hand (note 167, "Coop and barn: the room"): the feeding
// bench, the hopper, the incubator and the heater. One rule for the Action button, a held item and a guest's
// intent: `roomThing` says what a press on a tile would do without changing anything, and `run` does it.
// Free of Phaser and the DOM.
import {
  animalsIn,
  BARN_MAP,
  capacityOf,
  collect,
  COOP_MAP,
  depositHay,
  hasHeater,
  HATCHES,
  HAY,
  hungryCount,
  heaterProblem,
  heaterSpot,
  incubatorProblem,
  isBuilt,
  layHay,
  pickUpHeater,
  placeHeater,
  putEgg,
  siloCapacity,
  takeHay,
  tierOf,
  waitingList,
} from "./animals";
import { farmPlan, INCUBATOR_PIECE } from "./farm-interior";
import { COOP_HEATER, itemById } from "./items";
import { itemWords } from "./itemwords";
import type { FarmMap } from "./map";
import { splitQuality } from "./quality";
import type { GameState } from "./save";

export type RoomKind = "bench" | "hopper" | "incubator" | "heater" | "floor";

/** What a press on a thing in the room does. */
export interface RoomPress {
  kind: RoomKind;
  /** The prompt's words. */
  words: string;
  /** What is said: the outcome when `run` is there, else why nothing happens. */
  line: string;
  cue?: string;
  /** Changes the state. Absent when there is nothing to do. */
  run?: () => void;
}

/** The hover words of a thing in the room. */
export interface RoomTip {
  name: string;
  text: string;
}

const HAY_CUE = "item.pickup";

/** The building whose inside a map is. */
export function roomBuilding(mapId: string): "coop" | "barn" | undefined {
  return mapId === COOP_MAP ? "coop" : mapId === BARN_MAP ? "barn" : undefined;
}

/** The places of the feeding bench, left to right. */
export function benchPlaces(
  map: FarmMap,
  mapId: string,
): { x: number; y: number }[] {
  const kind = farmPlan(mapId)?.bench;
  return map.services
    .filter((s) => s.kind === kind)
    .map(({ x, y }) => ({ x, y }))
    .sort((a, b) => a.x - b.x);
}

/** True on the tile the building's heater stands on: it blocks the way. */
export function heaterBlocks(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): boolean {
  const b = roomBuilding(mapId);
  if (!b || !hasHeater(g.animals, b)) return false;
  const at = heaterSpot(g.animals, b);
  return at.x === x && at.y === y;
}

/** Which thing stands on a tile of the coop or barn. */
export function roomKindAt(
  g: GameState,
  map: FarmMap,
  mapId: string,
  x: number,
  y: number,
): Exclude<RoomKind, "floor"> | undefined {
  const b = roomBuilding(mapId);
  const plan = farmPlan(mapId);
  if (!b || !plan) return undefined;
  if (heaterBlocks(g, mapId, x, y)) return "heater";
  const places = benchPlaces(map, mapId);
  if (places.some((p) => p.x === x && p.y === y)) return "bench";
  if (y !== places[0]?.y) return undefined;
  const has = (piece: string) =>
    plan.fixtures.some((f) => f.piece === piece && f.x === x);
  if (g.animals.silo && has("hopper")) return "hopper";
  // The drawn tier counts from 0: the big coop's incubator is a tier 1 piece.
  const box = plan.fixtures.find((f) => f.piece === INCUBATOR_PIECE);
  if (box?.x === x && tierOf(g.animals, b) > box.tier) return "incubator";
  return undefined;
}

/** How many rows over its foot each thing's picture reaches. */
const TALL: Partial<Record<RoomKind, number>> = {
  bench: 1,
  hopper: 2,
  incubator: 1,
  heater: 1,
};

/** The foot of the thing whose picture covers a tile: a finger lands on the picture, not on the tile at its foot. */
export function roomFoot(
  g: GameState,
  map: FarmMap,
  mapId: string,
  x: number,
  y: number,
): { x: number; y: number } | undefined {
  if (!roomBuilding(mapId)) return undefined;
  for (let up = 0; up <= 2; up++) {
    const kind = roomKindAt(g, map, mapId, x, y + up);
    if (up > 0 && !map.isBlocked(x, y)) return undefined;
    if (kind && (TALL[kind] ?? 0) >= up) return { x, y: y + up };
  }
  return undefined;
}

/** Why the held heater cannot stand on this tile, or undefined if it can. */
export function heaterSpotProblem(
  g: GameState,
  map: FarmMap,
  mapId: string,
  x: number,
  y: number,
): string | undefined {
  const b = roomBuilding(mapId);
  if (!b) return "Only a coop or a barn takes a heater.";
  const why = heaterProblem(g, b);
  if (why) return why;
  const wall = (tx: number, ty: number) =>
    map.isBlocked(tx, ty) || !!map.serviceAt(tx, ty);
  if (wall(x, y)) return "The heater needs a free spot on the floor.";
  if (map.exitAt(x, y) || map.entries.some((e) => e.x === x && e.y === y))
    return "It would stand in the doorway.";
  // A gap one tile wide is the only way through: nobody is shut in behind the heater.
  if (
    (wall(x - 1, y) && wall(x + 1, y)) ||
    (wall(x, y - 1) && wall(x, y + 1) && !map.exitAt(x, y + 1))
  )
    return "It would block the way.";
  return undefined;
}

/** How much hay a bench holds: one in each place, and never less than one for each animal the building houses. */
export function benchSize(g: GameState, map: FarmMap, mapId: string): number {
  const b = roomBuilding(mapId);
  if (!b) return 0;
  return Math.max(
    benchPlaces(map, mapId).length,
    capacityOf(b, tierOf(g.animals, b)),
  );
}

const plural = (n: number, one: string, many: string) =>
  `${n} ${n === 1 ? one : many}`;

function benchPress(
  g: GameState,
  b: "coop" | "barn",
  place: number,
  size: number,
  held: string | undefined,
): RoomPress {
  const goods = waitingList(g, b);
  const laid = g.animals.bench[b];
  const hay = g.inventory.count(HAY) + g.animals.hay;
  // One hay a press, until the bench is full (as Stardew).
  if (laid < size && hay > 0 && (held === HAY || !goods[place])) {
    const short = hungryCount(g, b) - 1;
    return {
      kind: "bench",
      words: "Put out hay",
      line:
        `${laid + 1} of ${size} hay on the bench.` +
        (short > 0 ? ` ${short} still hungry.` : ""),
      cue: HAY_CUE,
      run: () => void layHay(g, b),
    };
  }
  const take = goods[place] ?? goods[0];
  if (take) {
    const name = itemWords(take.item);
    const fits = g.inventory.room(take.item) > 0;
    return {
      kind: "bench",
      words: `Take the ${name}`,
      line: fits
        ? `You take the ${name}.`
        : "Your pack is full. Make room for it first.",
      cue: "item.pickup",
      ...(fits ? { run: () => void collect(g, take.id) } : {}),
    };
  }
  const line =
    animalsIn(g, b).length === 0
      ? "No animals yet. The keeper in the Forest sells young animals."
      : laid >= size
        ? "The bench is full of hay."
        : hungryCount(g, b) > 0
          ? "Out of hay. The keeper sells hay."
          : "Everyone has food.";
  return { kind: "bench", words: "Look at the feeding bench", line };
}

function hopperPress(
  g: GameState,
  b: "coop" | "barn",
  size: number,
  held: string | undefined,
): RoomPress {
  const cap = siloCapacity(g);
  const carried = g.inventory.count(HAY);
  if (held === HAY) {
    const n = Math.min(carried, cap - g.animals.hay);
    return n > 0
      ? {
          kind: "hopper",
          words: "Tip the hay in",
          line: `${n} hay into the silo (${g.animals.hay + n}/${cap}).`,
          cue: HAY_CUE,
          run: () => void depositHay(g),
        }
      : { kind: "hopper", words: "Tip the hay in", line: "The silo is full." };
  }
  // What the bench has room for, less what is carried: the hopper is for feeding, not for emptying the silo.
  const n = Math.min(
    size - g.animals.bench[b] - carried,
    g.animals.hay,
    g.inventory.room(HAY),
  );
  if (n > 0)
    return {
      kind: "hopper",
      words: "Take hay",
      line: `You take ${n} hay from the silo (${g.animals.hay - n}/${cap}).`,
      cue: HAY_CUE,
      run: () => void takeHay(g, n),
    };
  return {
    kind: "hopper",
    words: "Look at the hopper",
    line: `The silo holds ${g.animals.hay} of ${cap} hay. Hold hay to fill it.`,
  };
}

function incubatorPress(g: GameState, held: string | undefined): RoomPress {
  const egg = held === undefined ? undefined : splitQuality(held).base;
  if (!g.animals.incubator && egg && HATCHES[egg]) {
    const why = incubatorProblem(g, egg);
    const words = `Put the ${itemWords(egg)} in the incubator`;
    return why
      ? { kind: "incubator", words, line: why }
      : {
          kind: "incubator",
          words,
          line: "The egg is in the incubator.",
          cue: "item.pickup",
          run: () => void putEgg(g, egg, held),
        };
  }
  return {
    kind: "incubator",
    words: "Look at the incubator",
    line: incubatorText(g),
  };
}

function incubatorText(g: GameState): string {
  const inc = g.animals.incubator;
  if (!inc) return "Empty. Hold an egg to put it in.";
  const name = itemById(inc.egg)?.name ?? "Egg";
  return inc.daysLeft > 0
    ? `${name}: ${plural(inc.daysLeft, "night", "nights")} left.`
    : `${name}: ready, but the coop is full.`;
}

/**
 * What a press on a tile of the coop or barn does with the held item, or undefined where nothing stands. With a
 * heater in hand the open floor is a place for it.
 */
export function roomPress(
  g: GameState,
  map: FarmMap,
  mapId: string,
  x: number,
  y: number,
  held?: string,
): RoomPress | undefined {
  const b = roomBuilding(mapId);
  if (!b || !isBuilt(g.animals, b)) return undefined;
  const kind = roomKindAt(g, map, mapId, x, y);
  if (kind === "bench")
    return benchPress(
      g,
      b,
      benchPlaces(map, mapId).findIndex((p) => p.x === x),
      benchSize(g, map, mapId),
      held,
    );
  if (kind === "hopper")
    return hopperPress(g, b, benchSize(g, map, mapId), held);
  if (kind === "incubator") return incubatorPress(g, held);
  if (kind === "heater") {
    const fits = g.inventory.room(COOP_HEATER) > 0;
    return {
      kind,
      words: "Pick up the heater",
      line: fits ? "You take the heater up." : "Your pack is full.",
      cue: "item.pickup",
      ...(fits ? { run: () => void pickUpHeater(g, b) } : {}),
    };
  }
  if (held !== COOP_HEATER || map.isBlocked(x, y)) return undefined;
  const why = heaterSpotProblem(g, map, mapId, x, y);
  return {
    kind: "floor",
    words: "Put the heater down",
    line: why ?? "The heater is in. It keeps them warm in winter.",
    cue: "item.pickup",
    ...(why ? {} : { run: () => void placeHeater(g, b, { x, y }) }),
  };
}

/** The words over a thing in the room, for a resting mouse or a held finger. */
export function roomTip(
  g: GameState,
  map: FarmMap,
  mapId: string,
  x: number,
  y: number,
): RoomTip | undefined {
  const at = roomFoot(g, map, mapId, x, y);
  const b = roomBuilding(mapId);
  if (!at || !b) return undefined;
  switch (roomKindAt(g, map, mapId, at.x, at.y)) {
    case "bench": {
      const n = hungryCount(g, b);
      return {
        name: "Feeding bench",
        text:
          `${g.animals.bench[b]} of ${benchSize(g, map, mapId)} hay. ` +
          (n > 0
            ? `${n} hungry. You carry ${g.inventory.count(HAY)} hay.`
            : "Everyone has food."),
      };
    }
    case "hopper":
      return {
        name: "Hopper",
        text: `${g.animals.hay} of ${siloCapacity(g)} hay in the silo.`,
      };
    case "incubator":
      return { name: "Incubator", text: incubatorText(g) };
    case "heater":
      return { name: "Heater", text: "Keeps the animals warm in winter." };
    default:
      return undefined;
  }
}
