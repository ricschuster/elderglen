import { clockText } from "./clock";
import { WEEKDAYS } from "./calendar";
import { festivalDayToday } from "./festivals";
import type { GameState } from "./save";
import {
  SHOPS,
  dayContext,
  shopState,
  villagerById,
  type ShopState,
} from "./villagers";

/**
 * Shop hours and festival closures at the counters and doors (note 79 "Shop
 * hours", note 77). The hours data and `shopState` already existed; this ties
 * them to the map's counters and shop doors. Pure rules, no Phaser.
 */

/** Counter service kind on a map, to the shop whose hours it keeps. */
const COUNTERS: Record<string, string> = {
  "general-store:shop": "store",
  "general-store:pack-stand": "store",
  "smithy:smithy": "smithy",
  "forge:smith": "forge",
  "sawmill:carpenter": "sawmill",
  "hatter:counter-hatter": "hatter",
  "library:counter-library": "library",
  "healer:counter-healer": "healer",
  "inn:counter-inn": "inn",
  "outpost:counter-outpost": "outpost",
  "forest-farmstead:keeper": "farmstead",
  "fisher-hut:fisher-shop": "delta-fisher",
  "beach-elf-house:pin-stall": "beach-stall",
  "general-store:furn-stand-human": "store",
  "healer:furn-stand-elf": "healer",
  "library:furn-stand-dwarf": "library",
  "hermit-tower:furn-stand-wizard": "hermit-corner",
};

/**
 * A shop door's map and exit id to the shop whose hours it keeps: the eight
 * Hearthwell lots and the four outlying shops (note 139 ruling 1).
 */
const DOORS: Record<string, string> = {
  "hearthwell:general-store": "store",
  "hearthwell:smithy": "smithy",
  "hearthwell:sawmill": "sawmill",
  "hearthwell:hatter": "hatter",
  "hearthwell:library": "library",
  "hearthwell:healer": "healer",
  "hearthwell:inn": "inn",
  "hearthwell:outpost": "outpost",
  "delta:fisher": "delta-fisher",
  "forest:farmstead": "farmstead",
  "delta:elf": "beach-stall",
  "mountain:forge": "forge",
};

/** Where a shop's front door is: the map it stands on and the id of its exit there. */
export function shopDoor(
  shopId: string,
): { map: string; exit: string } | undefined {
  const [map, exit] =
    Object.entries(DOORS)
      .find(([, shop]) => shop === shopId)?.[0]
      .split(":") ?? [];
  return map && exit ? { map, exit } : undefined;
}

/** The shop whose hours a counter keeps, if any. */
export const counterShopId = (
  mapId: string,
  kind: string,
): string | undefined => COUNTERS[`${mapId}:${kind}`];

type HoursState = Pick<GameState, "weather" | "hall">;

function stateAt(
  g: Pick<HoursState, "hall">,
  shop: (typeof SHOPS)[number],
  day: number,
  weather: GameState["weather"],
  minutes: number,
): ShopState {
  const f = festivalDayToday(day);
  return shopState(shop, dayContext(day, weather).weekday, weather, minutes, {
    hallDone: g.hall.bridgeMended,
    festival: !!f && minutes >= f.opens && minutes < f.closes,
  });
}

/** Weekdays in the order of `WEEKDAYS`, as somebody would say them. */
const DAY_NAMES = [
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
  "Sunday",
];

/**
 * When a shut counter opens next: later today, or the first day after it that it opens. Rain
 * days ahead are not known, so a shop that opens on its closed day in rain is not promised.
 */
function nextOpening(
  g: HoursState,
  shop: (typeof SHOPS)[number],
  day: number,
  minutes: number,
): string {
  for (let ahead = 0; ahead <= 14; ahead++) {
    const d = day + ahead;
    const weather = ahead === 0 ? g.weather : "sunny";
    const f = festivalDayToday(d);
    // A festival shuts the shop for its hours, so it may open again when the festival ends.
    const at = [shop.open, ...(f ? [f.closes] : [])].find(
      (t) =>
        (ahead > 0 || t > minutes) &&
        stateAt(g, shop, d, weather, t) === "open",
    );
    if (at === undefined) continue;
    const name = DAY_NAMES[WEEKDAYS.indexOf(dayContext(d, weather).weekday)]!;
    const when =
      ahead === 0
        ? ""
        : ahead === 1
          ? " tomorrow"
          : ahead < 7
            ? ` on ${name}`
            : ` on ${name} next week`;
    return ` It opens${when} at ${clockText(at)}.`;
  }
  return "";
}

/** The note on a shopkeeper whose counter is shut at this time, or "". */
export function shopNote(
  g: HoursState,
  id: string,
  day: number,
  minutes: number,
): string {
  const v = villagerById(id);
  const shop = v?.shop && SHOPS.find((s) => s.id === v.shop);
  if (!shop) return "";
  const state = stateAt(g, shop, day, g.weather, minutes);
  if (state === "open") return "";
  // "Sawmill and carpenter" is the sawmill in a sentence.
  const name = shop.name.toLowerCase().split(" and ")[0]!;
  const f = festivalDayToday(day);
  const opensToday =
    stateAt(g, shop, day, g.weather, shop.open) === "open" ||
    (f !== undefined && minutes >= f.opens);
  const how =
    f && minutes >= f.opens && minutes < f.closes
      ? ` is closed for the ${f.name}.`
      : !opensToday
        ? " is closed today."
        : state === "door"
          ? `${counterWord(name)} is closed, but the door is open.`
          : minutes < shop.open
            ? " is closed."
            : " is closed for the day.";
  return `The ${name}${how}${nextOpening(g, shop, day, minutes)}`;
}

/** " counter", unless the shop's name already ends in it (Cuthbert's post counter). */
const counterWord = (name: string): string =>
  name.endsWith("counter") ? "" : " counter";

function stateOf(g: GameState, shopId: string): ShopState | undefined {
  const shop = SHOPS.find((s) => s.id === shopId);
  if (!shop) return undefined;
  return stateAt(g, shop, g.day.clock.day, g.weather, g.day.clock.minutes);
}

const shutLine = (g: GameState, shopId: string, state: ShopState): string => {
  const shop = SHOPS.find((s) => s.id === shopId)!;
  const name = shop.name.toLowerCase();
  const clock = g.day.clock;
  const f = festivalDayToday(clock.day);
  if (f && clock.minutes >= f.opens && clock.minutes < f.closes)
    return `The ${name} is shut for the ${f.name}.`;
  if (state === "door")
    return `The ${name}${counterWord(name)} is shut. Only the door is open.`;
  if (dayContext(clock.day, g.weather).weekday === shop.closedDay)
    return `The ${name} is shut today.`;
  if (clock.minutes < shop.open)
    return `The ${name} opens at ${clockText(shop.open)}.`;
  return `The ${name} is shut for the day.`;
};

/** Why a counter cannot be used now ("" when it can, or when it keeps no hours). */
export function counterShutLine(
  g: GameState,
  mapId: string,
  kind: string,
): string {
  const id = counterShopId(mapId, kind);
  if (!id) return "";
  const state = stateOf(g, id);
  return !state || state === "open" ? "" : shutLine(g, id, state);
}

/** Why a shop door cannot be opened now ("" when it can, or when it is no shop door). */
export function doorShutLine(
  g: GameState,
  mapId: string,
  exitId: string,
): string {
  const id = DOORS[`${mapId}:${exitId}`];
  if (!id) return "";
  const state = stateOf(g, id);
  if (!state || state !== "closed") return "";
  const line = shutLine(g, id, state);
  // Something to do for whoever is early (note 148, player m6 stood at the door for an hour and a half).
  return mapId === "hearthwell" && / opens at /.test(line)
    ? `${line} The village hall is open already, and there is wild food to pick beside the roads.`
    : line;
}

/** The shop a door belongs to, if it is a shop door. */
export const doorShopId = (mapId: string, exitId: string): string | undefined =>
  DOORS[`${mapId}:${exitId}`];

/**
 * Whether a shop door stands open now (counter open, or only the door open):
 * walked through without a click (note 139 ruling 2). Undefined when the exit
 * is not a shop door.
 */
export function shopDoorOpen(
  g: GameState,
  mapId: string,
  exitId: string,
): boolean | undefined {
  const id = DOORS[`${mapId}:${exitId}`];
  if (!id) return undefined;
  const state = stateOf(g, id);
  return !!state && state !== "closed";
}

/** What a shop's door shows: the door overlay and whether the props stand out (note 139). */
export interface DoorLook {
  overlay: "shut" | "open";
  props: boolean;
}

/**
 * The door picture for a shop state (note 139 settled detail 1): closed shows the door shut
 * and no props; door shows the door open and no props; open shows the door open and the
 * props put out.
 */
export function doorLook(state: ShopState): DoorLook {
  return state === "closed"
    ? { overlay: "shut", props: false }
    : { overlay: "open", props: state === "open" };
}

/** The state of the shop whose door is `mapId:exitId` now, if it is a shop door. */
export function shopDoorState(
  g: GameState,
  mapId: string,
  exitId: string,
): ShopState | undefined {
  const id = DOORS[`${mapId}:${exitId}`];
  return id ? stateOf(g, id) : undefined;
}

/** The states of every shop door on a map, by exit id. */
export function shopDoorStates(
  g: GameState,
  mapId: string,
): Record<string, ShopState> {
  const out: Record<string, ShopState> = {};
  for (const key of Object.keys(DOORS)) {
    const at = key.indexOf(":");
    if (key.slice(0, at) !== mapId) continue;
    const exit = key.slice(at + 1);
    const s = shopDoorState(g, mapId, exit);
    if (s) out[exit] = s;
  }
  return out;
}
