import weddingSpots from "../content/wedding-spots.json";
import courtshipData from "../content/courtship.json";
import { dateOf } from "./calendar";
import { clockText } from "./clock";
import { festivalDayToday } from "./festivals";
import {
  COURT_HEARTS,
  MARRIAGE_HOUSE_TIER,
  PROPOSE_HEARTS,
  TOKEN_PRICE,
} from "./marriage";
import { bondOf } from "./playermarriage";
import { HEART, isCandidate } from "./friendship";
import type { Cmd, HeartEvent } from "./heartevents";
import type { GameState } from "./save";
import type { Marriage } from "./marriage";
import { parseTime, villagerById } from "./villagers";
import { isRaining } from "./weather";
import { momentLine } from "./spousevoice";
import { setFlag } from "./worldflags";

/**
 * Courtship, the proposal and the wedding (note 12, slice 2, #935). Pure rules
 * on top of `Marriage` (slice 1) and `Friendship`. Everything per person is
 * data (the candidate flag and heart cap in `villagers.json`), so all 14
 * candidates work the same. What they say is in `spouse-voices.json`.
 */

export const BOUQUET = courtshipData.bouquet.id;
export const TOKEN = courtshipData.token.id;
export const SELLER_NAME = courtshipData.seller.name;
export const SELLER_OPEN = parseTime(courtshipData.seller.opens);
export const SELLER_CLOSE = parseTime(courtshipData.seller.closes);

// ---- The rain peddler ------------------------------------------------------

/** The peddler comes out on rain and storm days only. */
export const sellerHere = (g: Pick<GameState, "weather">): boolean =>
  isRaining(g.weather);

/** What he sells: the promise token. */
export const sellerStock = (): string[] => [TOKEN];

/** Why the stall cannot be used now, or "" when it can. */
export function sellerProblem(
  g: Pick<GameState, "weather" | "day">,
  minutes = g.day.clock.minutes,
): string {
  if (!sellerHere(g))
    return "A hooded peddler is said to put up a stall when it rains. Nobody is here today.";
  if (minutes < SELLER_OPEN)
    return `The ${SELLER_NAME.toLowerCase()} is still putting up the awning. Back at ${clockText(SELLER_OPEN)}.`;
  if (minutes >= SELLER_CLOSE)
    return `The ${SELLER_NAME.toLowerCase()} has packed up for the night.`;
  return "";
}

/** The token's price (5,000g). */
export const tokenPrice = (): number => TOKEN_PRICE;

/** Buy the token. One at a time: false when closed, too dear, already held or the pack is full. */
export function buyToken(g: GameState): boolean {
  if (sellerProblem(g) || g.inventory.count(TOKEN) > 0) return false;
  if (g.money < TOKEN_PRICE || !g.inventory.add(TOKEN, 1)) return false;
  g.money -= TOKEN_PRICE;
  return true;
}

// ---- The gifts -------------------------------------------------------------

export interface CourtResult {
  message: string;
  /** True when the item left the pack. */
  consumed: boolean;
}

const nameOf = (id: string): string => villagerById(id)?.name ?? id;

/** Whether another player than the one acting is engaged or married to `id` (note 12 step 7: off limits to the rest). */
export function heldByAnother(g: GameState, id: string): boolean {
  const me = g.players.localId;
  return g.players.each().some((p) => p.id !== me && p.marriage.holds(id));
}

/**
 * Give the bouquet or the token to a villager. Returns undefined when `held` is
 * neither, so the caller goes on with an ordinary gift. A refusal keeps the
 * item and says why, gently.
 */
export function courtGift(
  g: GameState,
  id: string,
  held: string | undefined,
): CourtResult | undefined {
  if (held !== BOUQUET && held !== TOKEN) return undefined;
  const name = nameOf(id);
  const m = g.marriage;
  const no = (message: string): CourtResult => ({ message, consumed: false });
  if (g.inventory.count(held) < 1) return undefined;
  if (!isCandidate(id))
    return no(`${name} smiles kindly. This is not a gift for a friend.`);
  // One spouse per villager (note 12 step 7): a villager promised or wed to another player is off limits.
  // The hearts stay as they are, and a bouquet already given still counts for the cap.
  if (heldByAnother(g, id))
    return no(`${name} is promised to someone else, and smiles sadly.`);
  // One spouse in all (the player bond book): a player promised or wed to a player is spoken for too.
  const bond = bondOf(g.playerMarriage, g.players.localId);
  if (bond && bond.stage !== "proposed")
    return no(`${name} smiles, but your heart is spoken for.`);
  const points = g.friendship.points(id);
  if (held === BOUQUET) {
    if (m.isPartner(id))
      return no(`${name} already has your bouquet. Thank you again.`);
    if (m.stage !== "none")
      return no(`${name} smiles, but your heart is spoken for.`);
    if (points < COURT_HEARTS * HEART)
      return no(
        `${name} is touched, but you do not know each other well enough yet.`,
      );
    if (
      !m.court(id, points) ||
      !(g.friendship.hasBouquet(id) || g.friendship.giveBouquet(id))
    )
      return no(`${name} cannot take it.`);
    g.inventory.remove(held, 1);
    setFlag(g, `bouquet-${id}`);
    // An ex can be courted again (owner, 2026-11-16): hearts are as the divorce left them, the ex mark is lifted.
    if (m.isEx(id)) {
      m.setEx(id, false);
      g.friendship.setExes(m.exes);
    }
    return {
      message: `${momentLine(id, "bouquet", name)} You are courting ${name} now.`,
      consumed: true,
    };
  }
  if (m.stage === "courting" && m.spouse === id) {
    if (points < PROPOSE_HEARTS * HEART)
      return no(`${name} holds your hands, but asks for a little more time.`);
    if (g.houseTier < MARRIAGE_HOUSE_TIER)
      return no(
        `${name} folds your fingers back round the token. Your cottage has no kitchen and no room for two. Ask the carpenter for a bigger house first.`,
      );
    if (!m.engage(id, points, g.day.clock.day))
      return no(`${name} cannot take it.`);
    g.inventory.remove(held, 1);
    setFlag(g, `token-${id}`);
    // Others who were dating them keep their hearts but are free to court someone else.
    for (const p of g.players.each())
      if (
        p.id !== g.players.localId &&
        p.marriage.stage === "courting" &&
        p.marriage.spouse === id
      )
        p.marriage.end();
    return {
      message: `${momentLine(id, "token", name)} The wedding is in three days.`,
      consumed: true,
    };
  }
  return no(
    m.isPartner(id)
      ? `${name} is already promised to you.`
      : `${name} is not courting you. Give a bouquet first.`,
  );
}

// ---- The wedding -----------------------------------------------------------

/** Why today's wedding cannot take place (a festival or a rain day), or "". */
export function weddingBlock(g: Pick<GameState, "weather" | "day">): string {
  const day = g.day.clock.day;
  if (festivalDayToday(day)) return "festival";
  if (isRaining(g.weather)) return "rain";
  return "";
}

/**
 * The morning check. Returns "go" when the wedding is today and may start,
 * "postponed" when it was today and a festival or rain put it off a day, or
 * "none".
 */
export function weddingMorning(g: GameState): "go" | "postponed" | "none" {
  const day = g.day.clock.day;
  if (!g.marriage.weddingToday(day)) return "none";
  const why = weddingBlock(g);
  if (why) {
    g.marriage.postpone(day, why);
    return "postponed";
  }
  return "go";
}

/**
 * The morning report line while engaged to a villager, in single player and multiplayer
 * (owner, 2026-11-21). `today` is the day just begun. None on the wedding day itself, where
 * the wedding scene follows the report. When a festival or rain put the wedding off today
 * (`putOffDay`), it says so and names the reason (owner, 2026-11-21). `playerEngaged` is set when
 * the player's two-player engaged notice already shows, so the line is not doubled.
 */
export function engagedReportLine(
  m: Pick<Marriage, "stage" | "spouse" | "weddingDay"> &
    Partial<Pick<Marriage, "putOffDay" | "putOffWhy">>,
  today: number,
  playerEngaged = false,
): string | undefined {
  if (playerEngaged || m.stage !== "engaged" || !m.spouse) return undefined;
  const left = m.weddingDay - today;
  const name = nameOf(m.spouse);
  if (m.putOffDay === today && left >= 1) {
    const why =
      m.putOffWhy === "festival"
        ? "a festival is on"
        : m.putOffWhy === "rain"
          ? "it is raining"
          : "";
    return `The wedding with ${name} is put off a day${why ? `: ${why}` : ""}.`;
  }
  if (left < 1) return undefined;
  return left === 1
    ? `You are engaged to ${name}. The wedding is tomorrow.`
    : `You are engaged to ${name}. The wedding is in ${left} days.`;
}

/**
 * The calendar mark for the wedding day (note 84): a journal line while engaged,
 * a "married since" line afterwards, or "" otherwise. A festival or a rain day moves the day, and this follows it.
 */
export function weddingMark(g: Pick<GameState, "marriage" | "day">): string {
  const m = g.marriage;
  // Once married the journal keeps a line, so the day is not forgotten (owner, 2026-11-20).
  if (m.married && m.spouse) {
    const { season, dayOfSeason, year } = dateOf(m.weddingDay);
    return `Married to ${nameOf(m.spouse)} since ${season} ${dayOfSeason}, year ${year}.`;
  }
  if (m.stage !== "engaged" || !m.spouse) return "";
  const { season, dayOfSeason } = dateOf(m.weddingDay);
  const left = m.weddingDay - g.day.clock.day;
  const when =
    left <= 0 ? "today" : left === 1 ? "tomorrow" : `in ${left} days`;
  return `Wedding with ${nameOf(m.spouse)}: ${season} ${dayOfSeason}, ${when}. A festival or a rain day puts it off a day.`;
}

export const weddingId = (spouse: string): string => `wedding-${spouse}`;
export const isWeddingId = (id: string): boolean => id.startsWith("wedding-");

/** The marks kept for the first two former spouses (the stage layer of `hearthwell`). */
const EX_MARKS = [
  { mark: "green_front", toward: "up" },
  { mark: "green_back", toward: "down" },
];

/** Where the village stands at a wedding: a tile each, in loose groups either side of the aisle. */
export const WEDDING_SPOTS = weddingSpots.spots as unknown as Readonly<
  Record<string, readonly [number, number]>
>;

/** Everybody who watches a wedding: former spouses on their own marks, the village at its spots. */
function placeGuests(spouse: string, exes: readonly string[]): Cmd[] {
  const kept = exes.slice(0, EX_MARKS.length);
  const at = [
    ...kept.map((who, i) => ({ who, ...EX_MARKS[i]! })),
    ...Object.entries(WEDDING_SPOTS)
      .filter(([who]) => who !== spouse && !kept.includes(who))
      .map(([who, [x, y]]) => ({
        who,
        mark: `@${x},${y}`,
        toward: y < weddingSpots.aisle ? "down" : "up",
      })),
  ];
  return at.flatMap(({ who, mark, toward }): Cmd[] => [
    { cmd: "place", who, mark },
    { cmd: "face", who, toward },
  ]);
}

/**
 * The wedding as a scene for the heart event runner (note 62, note 84): the
 * two ledgers have been read on the festival green, and the one being married
 * speaks in their own words, with the village looking on. Not in the heart
 * event files: built from the id. `exes` are the former spouses who come.
 */
export function weddingEvent(
  spouse: string,
  exes: readonly string[] = [],
): HeartEvent {
  const name = nameOf(spouse);
  const scene: Cmd[] = [
    { cmd: "fade", to: "black" },
    { cmd: "place", who: "player", mark: "green_left" },
    { cmd: "place", who: spouse, mark: "green_right" },
    ...placeGuests(spouse, exes),
    // The camera starts on the player, who stands to one side.
    { cmd: "pan", to: "green_centre", ms: 1 },
    { cmd: "fade", to: "clear" },
    {
      cmd: "say",
      who: spouse,
      line: momentLine(spouse, "vow", name),
    },
    {
      cmd: "say",
      who: "player",
      line: "I will. Write that down.",
    },
    { cmd: "emote", who: spouse, emote: "smile" },
    {
      cmd: "say",
      who: spouse,
      line: momentLine(spouse, "after", name),
    },
    { cmd: "fade", to: "black" },
  ];
  return {
    id: weddingId(spouse),
    villager: spouse,
    place: "hw:green",
    hearts: PROPOSE_HEARTS,
    scene,
  };
}

/**
 * The wedding scene is over: the pair are married, the spouse's heart cap lifts
 * and the spouse room appears. The day is free, so nothing else changes.
 */
export function finishWedding(g: GameState): boolean {
  const spouse = g.marriage.spouse;
  if (!spouse || !g.marriage.marry(g.day.clock.day)) return false;
  g.friendship.setSpouse(spouse);
  return true;
}
