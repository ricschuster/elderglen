import { mapFiles, maps } from "../content/maps";
import { isKeepsake } from "./keepsakes";
import { MIRROR } from "./mirror";
import { childById, childrenOn, talkToChild } from "./children";
import { dateOf } from "./calendar";
import { clockText } from "./clock";
import { shopNote } from "./shophours";
import { courtGift } from "./courtship";
import {
  jealousyLine,
  kiss,
  kissLine,
  spouseId,
  spouseLine,
  villagerForDay,
} from "./spouse";
import { villagerNow, type FestivalOpts, type Look } from "./festivalroutes";
import { walkingAt } from "./walkers";
import { Friendship, isBirthday, type Taste } from "./friendship";
import type { GameState } from "./save";
import { giftNotice, talkLine, talkMoment } from "./villagertalk";
import {
  dayContext,
  lyingBed,
  shownName,
  villagerById,
  VILLAGERS,
  whereAt,
} from "./villagers";
import { tileKey } from "./tilekey";
import { isWeapon } from "./combat";
import { bootsById, ringById } from "./equipment";
import { RODS } from "./fishing";
import { HOMEWARD_PIN } from "./items";
import { isToolId } from "./toolitems";

/**
 * Villagers in the scenes (#599 slice 3, notes 79 and 80). Pure: who stands on
 * a map at a time, and what talking or giving them something does. The scene
 * only draws the result. What they say is in `villagertalk.ts` and, for the
 * person you married, `spousevoice.ts`.
 */

export interface Present {
  id: string;
  name: string;
  /** Tile on the map the scene is showing. */
  x: number;
  y: number;
  /** True when the tile is a stand-in until the maps place the person. */
  placeholder: boolean;
  /** True while a festival marcher is walking the parade (the scene walks the sprite, note 82). */
  marching?: boolean;
  /** Set while the person walks a leg between stops (note 79): the place between tiles, in tile units. */
  fx?: number;
  fy?: number;
  /** True while the person lies on their own bed (placeholder lying pose, note 80 "Bedtime"). */
  lying?: boolean;
  /** -1 left, 1 right, 0 unknown, while walking. */
  facing?: number;
  /** The way someone at a festival looks where they stand (note 147 W1). */
  look?: Look;
  /** The next tile on the way, while walking. */
  ahead?: { x: number; y: number };
}

export interface TownOpts extends FestivalOpts {
  /** Game minutes a person is behind their schedule (held by a talk or a jam, note 79 decisions 10 and 11). */
  lag?: Readonly<Record<string, number>>;
}

/**
 * The villagers standing on a map at a game-clock minute. Nobody asleep, in
 * transit or on another map is listed. Tiles are the schedule's (the place
 * table is partly placeholder, see `resolvePlace`).
 */
export function villagersOn(
  g: Pick<GameState, "weather"> &
    Partial<Pick<GameState, "marriage" | "houseTier" | "flags">>,
  mapId: string,
  day: number,
  minutes: number,
  opts: TownOpts = {},
): Present[] {
  const ctx = dayContext(day, g.weather);
  const out: Present[] = [];
  for (const row of VILLAGERS) {
    // The spouse keeps a route built from their own from the morning after the wedding (note 84).
    const v = villagerForDay(g, row, day, g.weather);
    // The festival layer comes first (note 79 selection order, note 82).
    const n = villagerNow(v, day, ctx, minutes, opts);
    if (n.festival) {
      if (n.festival.map !== mapId) continue;
      out.push({
        id: v.id,
        name: shownName(v),
        x: n.festival.x,
        y: n.festival.y,
        placeholder: false,
        ...(n.festival.state === "marching"
          ? { marching: true, fx: n.festival.fx, fy: n.festival.fy }
          : {}),
        ...(n.festival.look ? { look: n.festival.look } : {}),
      });
      continue;
    }
    const walking = walkingAt(v, ctx, minutes - (opts.lag?.[v.id] ?? 0));
    if (walking) {
      if (walking.map !== mapId) continue;
      out.push({
        id: v.id,
        name: shownName(v),
        x: walking.x,
        y: walking.y,
        placeholder: false,
        fx: walking.fx,
        fy: walking.fy,
        facing: walking.facing,
        ...(walking.ahead ? { ahead: walking.ahead } : {}),
      });
      continue;
    }
    const w = opts.lag?.[v.id]
      ? whereAt(v, ctx, minutes - opts.lag[v.id]!)
      : n.route;
    const bed = lyingBed(v, ctx, minutes - (opts.lag?.[v.id] ?? 0));
    if (bed) {
      if (bed.map !== mapId) continue;
      out.push({
        id: v.id,
        name: shownName(v),
        x: bed.x,
        y: bed.y,
        placeholder: false,
        lying: true,
      });
      continue;
    }
    if (w.asleep || w.where.transit || w.where.map !== mapId) continue;
    out.push({
      id: v.id,
      name: shownName(v),
      x: w.where.x,
      y: w.where.y,
      placeholder: w.where.placeholder,
    });
  }
  // The children walk their stage's route in the house (note 12, slice 5).
  if (g.marriage && "houseTier" in g)
    for (const c of childrenOn(
      g as Pick<GameState, "weather" | "marriage" | "houseTier">,
      mapId,
      day,
      minutes,
    ))
      out.push({ ...c, placeholder: false });
  return spreadOut(out, mapId);
}

/**
 * Nobody shares a tile (tablet play: two people on one tile and only one could
 * be talked to). The first on a tile, in list order, keeps it; the rest step to
 * the nearest free open tile, the same way every time.
 */
function spreadOut(list: Present[], mapId: string): Present[] {
  const m = mapId in mapFiles ? maps.get(mapId) : undefined;
  const taken = new Set(list.map((p) => tileKey(p.x, p.y)));
  const seen = new Set<string>();
  return list.map((p) => {
    const k = tileKey(p.x, p.y);
    if (!seen.has(k) || !m) {
      seen.add(k);
      return p;
    }
    for (let r = 1; r < m.width + m.height; r++)
      for (let dy = -r; dy <= r; dy++) {
        const dx = r - Math.abs(dy);
        for (const x of dx === 0 ? [p.x] : [p.x - dx, p.x + dx]) {
          const y = p.y + dy;
          const nk = tileKey(x, y);
          if (taken.has(nk) || m.isBlocked(x, y)) continue;
          taken.add(nk);
          seen.add(nk);
          return {
            ...p,
            x,
            y,
            ...(p.fx !== undefined ? { fx: x, fy: y } : {}),
          };
        }
      }
    return p;
  });
}

/**
 * Who Action talks to: the person on the faced tile, else the one beside it
 * nearest the player, ties to the one talked to last, then the lowest id.
 * `exactOnly` drops the second rule: a counter or other service on the faced tile
 * is opened even when a stallkeeper stands beside it (festival counters, #951).
 */
export function talkTarget(
  list: readonly Present[],
  face: { x: number; y: number },
  player: { x: number; y: number },
  lastId?: string,
  exactOnly = false,
): Present | undefined {
  const exact = presentAt(list, face.x, face.y);
  if (exact || exactOnly) return exact;
  const dist = (p: Present, a: { x: number; y: number }) =>
    Math.abs(p.x - a.x) + Math.abs(p.y - a.y);
  return list
    .filter((p) => dist(p, face) === 1)
    .sort(
      (a, b) =>
        dist(a, player) - dist(b, player) ||
        Number(b.id === lastId) - Number(a.id === lastId) ||
        (a.id < b.id ? -1 : 1),
    )[0];
}

/**
 * Give people who share a tile their own. A schedule stop is one tile, so a market or an
 * evening in the inn would draw many people as one sprite. The first keeps the tile; each
 * other moves to the nearest free tile (rings outward, up to 4 tiles away). Stable for the
 * same list, so nobody shuffles between minutes. Marchers and walkers between stops keep their place.
 */
export function spreadPresent(
  list: readonly Present[],
  isFree: (x: number, y: number) => boolean,
): Present[] {
  // People on the move (a marcher, or a walker between stops) keep their place and never claim a tile.
  const moving = (p: Present) => p.marching === true || p.fx !== undefined;
  const taken = new Set(
    list.filter((p) => !moving(p)).map((p) => tileKey(p.x, p.y)),
  );
  const seen = new Set<string>();
  return list.map((p) => {
    const key = tileKey(p.x, p.y);
    if (moving(p) || !seen.has(key)) {
      if (moving(p)) return p;
      seen.add(key);
      return p;
    }
    for (let r = 1; r <= 4; r++)
      for (let dy = -r; dy <= r; dy++)
        for (let dx = -r; dx <= r; dx++) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
          const x = p.x + dx;
          const y = p.y + dy;
          const k = tileKey(x, y);
          if (taken.has(k) || !isFree(x, y)) continue;
          taken.add(k);
          seen.add(k);
          return { ...p, x, y };
        }
    return p;
  });
}

/** The villager on a tile, if any. */
export const presentAt = (
  list: readonly Present[],
  x: number,
  y: number,
): Present | undefined =>
  list.find((p) => p.x === x && p.y === y) ??
  // A moving person is easy to miss by a tile: a tap near their drawn place counts (note 79 decision 11).
  list.find(
    (p) =>
      p.fx !== undefined &&
      Math.abs((p.fx ?? p.x) - x) <= 0.75 &&
      Math.abs((p.fy ?? p.y) - y) <= 0.75,
  );

export interface MeetResult {
  /** What they say, and nothing else. */
  message: string;
  /** System lines to show under it: a new heart, a birthday, a shut shop. */
  notes: string[];
  /** The gift item taken from the pack, if one was given. */
  consumed?: string;
  /** How the villager took the gift (for the sound of it). */
  taste?: Taste;
  /** True when the first kiss of the day was given: the scene shows hearts. */
  kiss?: boolean;
}

/**
 * Whether a thing in hand is handed over as a gift. What the farmer works, fights or dresses with never is: a tap on
 * the shopkeeper with the rod in hand gave the rod away for good (note 148, player 30).
 */
export const giftable = (id: string): boolean =>
  !isToolId(id) &&
  !isKeepsake(id) &&
  id !== MIRROR &&
  id !== HOMEWARD_PIN &&
  !isWeapon(id) &&
  !RODS.some((r) => r.id === id) &&
  !ringById(id) &&
  !bootsById(id);

/** How a gift went down, after the person's name. */
const GIFT_NOTE: Record<Taste, string> = {
  love: "loves it. You are a good deal closer.",
  like: "likes it. You are closer.",
  neutral: "finds it all right. You are a little closer.",
  dislike: "does not like it.",
  hate: "hates it.",
};

/** People out in the village from which it counts as awake. */
const AWAKE = 3;

/**
 * In the early morning, when nobody is out yet: when they will be. Player m4 of note 148 walked the whole village at
 * half past seven and met no one. Undefined once people are about, or when the day has nobody out before noon.
 */
export function quietVillage(
  g: Parameters<typeof villagersOn>[0],
  day: number,
  minutes: number,
): string | undefined {
  const out = (m: number): number =>
    villagersOn(g, "hearthwell", day, m).length;
  if (minutes >= 10 * 60 || out(minutes) >= AWAKE) return undefined;
  for (let m = Math.ceil((minutes + 1) / 30) * 30; m <= 12 * 60; m += 30)
    if (out(m) >= AWAKE)
      return `The village is still at breakfast. Shops open and people come out from about ${clockText(m)}. The village hall is open now.`;
  return undefined;
}

/**
 * What happens when the player uses Action or taps a villager. First meeting is
 * a talk. With an item held and a gift allowed, the item is given; otherwise it
 * is the daily talk (+20 once a day). Returns their line, and
 * apart from it the notes: a new heart, a birthday, a shut shop.
 */
export function meet(
  g: GameState,
  id: string,
  held: string | undefined,
): MeetResult {
  if (childById(g, id))
    return { message: talkToChild(g, id).message, notes: [] };
  const v = villagerById(id);
  if (!v) return { message: "", notes: [] };
  const f: Friendship = g.friendship;
  const day = g.day.clock.day;
  const birthday = isBirthday(id, day);
  const before = f.hearts(id);
  const notesFor = (message: string): string[] => {
    const now = f.hearts(id);
    const shop = shopNote(g, id, day, g.day.clock.minutes);
    return [
      ...(now > before
        ? [
            `You are closer to ${shownName(v)} now: ${now} ${now === 1 ? "heart" : "hearts"}.`,
          ]
        : []),
      ...(birthday && message !== talkMoment(id, "birthday")
        ? [`It is ${shownName(v)}'s birthday today.`]
        : []),
      ...(shop ? [shop] : []),
    ];
  };
  const say = (message: string) => ({ message, notes: notesFor(message) });
  if (!f.met(id)) {
    f.talk(id, day);
    return say(talkMoment(id, "first"));
  }
  // Courting and a spouse's ways are the acting player's own marriage (note 12, note 53).
  const court = courtGift(g, id, held);
  if (court)
    return {
      ...say(court.message),
      ...(court.consumed ? { consumed: held } : {}),
    };
  if (
    held &&
    giftable(held) &&
    f.canGift(id, day) &&
    g.inventory.count(held) > 0
  ) {
    const r = f.gift(id, held, day);
    if (r.ok) {
      g.inventory.remove(held, 1);
      const jealous = jealousyLine(g, id, r.taste);
      const said = say(
        talkMoment(id, r.taste) + (jealous ? ` ${jealous}` : ""),
      );
      // Their thanks alone did not say whether it was a good gift (note 148, player m4).
      // Nor was a sliver of a heart seen to grow (player m8), so it says how far the next one is.
      const next = f.nextHeart(id);
      const far =
        r.taste === "dislike" || r.taste === "hate" || next === undefined
          ? ""
          : ` The next heart is ${next}% full.`;
      const how = GIFT_NOTE[r.taste] + far;
      return {
        ...said,
        notes: [`${shownName(v)} ${how}`, ...said.notes],
        consumed: held,
        taste: r.taste,
      };
    }
  }
  const t = f.talk(id, day);
  // The spouse has a line by heart level, and the first kiss of the day restores energy (note 12).
  if (spouseId(g) === id) {
    const kissed = kiss(g, id) !== undefined;
    return {
      ...say(spouseLine(g, id, day) + (kissed ? ` ${kissLine(id)}` : "")),
      ...(kissed ? { kiss: true } : {}),
    };
  }
  // An offered gift that is not taken says why.
  const block =
    held && giftable(held) && g.inventory.count(held) > 0
      ? f.giftLimit(id, day)
      : undefined;
  const notice = block ? giftNotice(id, block) : undefined;
  const r = say(t.ok ? talkLine(g, id, day) : talkMoment(id, "already"));
  return notice ? { ...r, notes: [notice, ...r.notes] } : r;
}

/** True for a day number that is somebody's birthday (for a morning notice). */
export function birthdaysOn(day: number): string[] {
  const { season, dayOfSeason } = dateOf(day);
  return VILLAGERS.filter(
    (v) => v.birthday.season === season && v.birthday.day === dayOfSeason,
  ).map(shownName);
}
