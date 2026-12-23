import talkData from "../content/villager-talk.json";
import { dateOf, type Season } from "./calendar";
import { HEART, isBirthday, type Taste } from "./friendship";
import type { GameState } from "./save";
import { BRIDGE_SCENE, scenePlayed } from "./storyscenes";
import { shownName, villagerById } from "./villagers";
import { isRaining } from "./weather";

/**
 * Everyday talk (note 18, voices in note 145). Every villager has their own lines in
 * `src/content/villager-talk.json`; a field somebody lacks falls back to the shared one. The pick
 * is a pure function of the state, so the host and a guest read the same line. The person you
 * married speaks from `spousevoice.ts` instead.
 */

export interface VillagerTalk {
  /** The introduction: who they are and where they are found. */
  first: string;
  /** Daily lines, open from 0, 4 and 8 hearts. */
  from0: string[];
  from4: string[];
  from8: string[];
  seasons: Record<Season, string>;
  /** Said on a wet day instead of the others. */
  rain: string[];
  /** What a hall room still needs, said only while that room is open and not done. */
  hint: { room?: string; line?: string };
  /** Said while the hall's first restored room is still news. */
  hall: string;
  /** Said once the bridge scene has been seen. */
  bridge: string;
  already: string;
  birthday: string;
  love: string;
  like: string;
  neutral: string;
  dislike: string;
  hate: string;
}

type Shared = VillagerTalk & Record<GiftBlock, string>;
/** Why a gift is not taken now: one a day, two a week. */
export type GiftBlock = "today" | "week";
export type TalkMoment = "first" | "already" | "birthday" | Taste;

const SHARED = talkData.shared as Shared;
const PEOPLE = talkData.people as Record<string, Partial<VillagerTalk>>;

/** The first room is news until this many rooms are done. */
const HALL_NEWS_ROOMS = 3;

/** Everything this person says: their own lines over the shared ones. */
export const talkOf = (id: string): VillagerTalk => ({
  ...SHARED,
  ...PEOPLE[id],
});

const named = (line: string, id: string): string => {
  const v = villagerById(id);
  return line.replaceAll("{name}", v ? shownName(v) : id);
};

/** One line for a moment. */
export const talkMoment = (id: string, moment: TalkMoment): string =>
  named(talkOf(id)[moment], id);

/** The shared notice that no gift is taken now. It is a rule, so it reads the same for everybody. */
export const giftNotice = (id: string, block: GiftBlock): string =>
  named(SHARED[block], id);

const seedOf = (text: string): number =>
  [...text].reduce((n, c) => (n * 31 + c.charCodeAt(0)) % 9973, 7);

/**
 * The line for a day. Every line belongs to the odd or to the even days, so nobody says the same
 * thing two days running, whatever the weather, hearts or season do in between.
 */
export function dailyTalk(
  g: Pick<GameState, "friendship" | "weather" | "hall" | "story">,
  id: string,
  day: number,
): string {
  const t = talkOf(id);
  const hearts = Math.floor(g.friendship.points(id) / HEART);
  const side = (day + seedOf(id)) % 2;
  const half = (lines: readonly string[]) =>
    lines.filter((_, i) => i % 2 === side);
  const single = (key: string, line: string | undefined) =>
    line && seedOf(id + key) % 2 === side ? [line] : [];

  let pool: string[];
  if (isRaining(g.weather)) pool = half(t.rain);
  else {
    const { season } = dateOf(day);
    const tiers =
      hearts >= 8
        ? [t.from4, t.from8]
        : hearts >= 4
          ? [t.from0, t.from4]
          : [t.from0];
    const room = t.hint.room;
    const wanted =
      room !== undefined && g.hall.roomOpen(room) && !g.hall.roomComplete(room);
    const rooms = g.hall.completedRooms.length;
    pool = [
      ...tiers.flatMap(half),
      ...single(season, t.seasons[season]),
      ...single("hint", wanted ? t.hint.line : undefined),
      ...single(
        "hall",
        rooms > 0 && rooms < HALL_NEWS_ROOMS ? t.hall : undefined,
      ),
      ...single("bridge", scenePlayed(g, BRIDGE_SCENE) ? t.bridge : undefined),
    ];
  }
  return named(pool[(Math.floor(day / 2) + seedOf(id)) % pool.length]!, id);
}

/** What somebody says on an ordinary meeting: their birthday first, else the line of the day. */
export const talkLine = (
  g: Pick<GameState, "friendship" | "weather" | "hall" | "story">,
  id: string,
  day: number,
): string =>
  isBirthday(id, day) ? talkMoment(id, "birthday") : dailyTalk(g, id, day);
