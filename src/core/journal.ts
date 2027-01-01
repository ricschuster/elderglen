import { CATEGORY_NAMES, categoryOf, type ArtisanCategory } from "./artisan";
import {
  HALL_ROOMS,
  type BundleDef,
  type BundleItem,
  type BundleReward,
} from "./bundles";
import { dateOf } from "./calendar";
import { weddingMark } from "./courtship";
import {
  bundleWord,
  goalById,
  goalCount,
  HALL_SPOT,
  HALL_WAY,
  missingGoods,
  recentGoals,
  type CardPicture,
  type GoalDef,
  type GoalView,
  type MissingGood,
} from "./goals";
import { howFromSlot } from "./goods";
import { deviceWords, type GuideControls } from "./guide";
import { hatById } from "./hats";
import { allItems, itemById } from "./items";
import { keepsakeById } from "./keepsakes";
import { letterOf, type Attachment } from "./mail";
import type { Quality } from "./quality";
import { daysLeft, ready, REQUEST_DAYS, wantText, type Quest } from "./quests";
import type { GameState } from "./save";
import { shownNameOf, VILLAGERS } from "./villagers";
import { VALLEY_AREAS } from "./valleymap";

/**
 * The journal's sections (notes 49, 148 and 167): Goals, Quests, Projects and Mail. Each
 * is a list of cards read from the game state, never changing it: a picture, a title, what it
 * takes, what it pays, the place and a line of words. The scene only draws them.
 */
export const JOURNAL_SECTIONS = [
  { key: "goals", label: "Goals" },
  { key: "quests", label: "Quests" },
  { key: "projects", label: "Projects" },
  { key: "mail", label: "Mail" },
] as const;

export type JournalSection = (typeof JOURNAL_SECTIONS)[number]["key"];

/** What an empty section says. */
export const EMPTY: Record<JournalSection, string> = {
  goals: "Nothing is asked of you. The valley is yours.",
  quests:
    "No open requests. Take one from the request board and it will be listed here.",
  projects: "The hall has no project open yet.",
  mail: "No letters yet.",
};

/** One thing a card asks for, as a slot. */
export interface CardNeed {
  /** The item whose picture stands for it, or "coin" for money. */
  item: string;
  have: number;
  need: number;
  /** What it is and how to get it, for hover and the key cursor. */
  words: string;
  /** Handed in already. */
  given?: true;
  /** The lowest quality that will do, when not any. */
  quality?: Quality;
}

/** One thing a card pays. */
export interface CardReward {
  picture: CardPicture;
  count?: number;
  words: string;
}

export interface JournalCard {
  id: string;
  picture: CardPicture;
  title: string;
  /** One line of words, two at most on the card (`WORDS_FIT`). */
  words: string;
  /** What did not fit, for hover and the key cursor. */
  more?: string;
  needs: CardNeed[];
  rewards: CardReward[];
  /** The place on the valley map, and its words. */
  place?: { area: string; words: string };
  progress?: { have: number; need: number; words: string };
  /** A chance that ends soon. */
  warning?: string;
  /** Days left of a request. */
  days?: { left: number; total: number };
  /** A letter stands by its own state. */
  letter?: { unread: boolean; body: boolean };
  /** Kept on screen by the player. */
  kept?: true;
  done?: true;
  /** What the card's button does. */
  act?: "keep" | "cancel" | "projects";
}

/** Letters that fit on the card's two lines, with some room for how they wrap. */
export const WORDS_FIT = 142;

/** As many whole sentences as fit, and the rest. The first always stands. */
export function fitWords(
  parts: readonly string[],
  limit = WORDS_FIT,
): { words: string; more?: string } {
  const all = parts.flatMap((p) => p.split(/(?<=[.?!])\s+/)).filter(Boolean);
  let n = 1;
  let length = all[0]?.length ?? 0;
  while (n < all.length && length + 1 + all[n]!.length <= limit)
    length += 1 + all[n++]!.length;
  const more = all.slice(n).join(" ");
  return { words: all.slice(0, n).join(" "), ...(more ? { more } : {}) };
}

const placeOf = (
  area: string | undefined,
  spot?: string,
): Pick<JournalCard, "place"> => {
  const at = VALLEY_AREAS.find((a) => a.id === area);
  return at ? { place: { area: at.id, words: spot ?? at.name } } : {};
};

/** The item whose picture stands for a bundle's slot: its own good, or the first one that fills it. */
export function slotItem(slot: BundleItem): string {
  if (itemById(slot.id)) return slot.id;
  const first = slot.anyOf?.[0] ?? slot.id;
  if (itemById(first)) return first;
  return allItems().find((i) => categoryOf(i.id) === first)?.id ?? first;
}

// ---- needs -------------------------------------------------------------------

/** "Copper bar", or "2000g". */
const needName = (id: string, count: number): string =>
  id === "coin"
    ? `${count}g`
    : id.startsWith("tool:")
      ? `The ${id.slice(5)}`
      : (itemById(id)?.name ?? id);

function dataNeeds(g: GameState, d: GoalDef): CardNeed[] {
  return (d.needs ?? []).map(([item, need]) => {
    const have = item === "coin" ? g.money : g.inventory.count(item);
    return {
      item,
      need,
      have: Math.min(have, need),
      words: needName(item, need),
    };
  });
}

/** What to know about a good a bundle still misses, in words. */
function missingWords(g: GameState, m: MissingGood): string {
  const how = howFromSlot(g, m.slot);
  if (m.inPack) return "You carry it.";
  if (m.prospect.state === "growing") return "It is growing.";
  if (m.prospect.state === "work")
    return `First: ${m.prospect.todo.replace(/\.$/, "")}. ${how}`;
  if (m.prospect.state === "wait") {
    const from = dateOf(m.prospect.from!);
    const next =
      from.year > dateOf(g.day.clock.day).year ? " of next year" : "";
    return `Waits for ${from.season}${next}. ${how}`;
  }
  return how;
}

const slotName = (slot: BundleItem): string => {
  const name =
    slot.name ??
    itemById(slot.id)?.name ??
    CATEGORY_NAMES[slot.id as ArtisanCategory] ??
    slot.id;
  return slot.minQuality === "normal"
    ? name
    : `${name} (${slot.minQuality} or better)`;
};

/** A bundle's goods as slots, in the hall's order. */
function bundleNeeds(g: GameState, b: BundleDef): CardNeed[] {
  const missing = new Map(missingGoods(g, b).map((m) => [m.slot.id, m]));
  return b.items.map((slot): CardNeed => {
    const m = missing.get(slot.id);
    const name = slotName(slot);
    return {
      item: slotItem(slot),
      need: slot.count,
      have: m
        ? Math.min(slot.count, g.hall.have(b.id, slot.id) + m.held)
        : slot.count,
      words: m ? `${name}\n${missingWords(g, m)}` : `${name}\nHanded in.`,
      ...(m ? {} : { given: true }),
      ...(slot.minQuality === "normal" ? {} : { quality: slot.minQuality }),
    };
  });
}

function bundleProgress(
  g: GameState,
  b: BundleDef,
): NonNullable<JournalCard["progress"]> {
  const have = g.hall.handedIn(b.id).length;
  return {
    have,
    need: b.required,
    words:
      b.required < b.items.length
        ? `Any ${b.required} of these ${b.items.length} finish it.`
        : "All of these are needed.",
  };
}

// ---- rewards -----------------------------------------------------------------

const things = (n: number, id: string): CardReward => ({
  picture: `item:${id}`,
  ...(n > 1 ? { count: n } : {}),
  words: itemById(id)?.name ?? id,
});

const coins = (n: number): CardReward => ({
  picture: "coin:",
  count: n,
  words: `${n}g`,
});

export function bundleRewards(r: BundleReward): CardReward[] {
  const keepsake = keepsakeById(r.keepsake);
  return [
    ...(r.money ? [coins(r.money)] : []),
    ...(r.item ? [things(r.item.count, r.item.id)] : []),
    ...(r.recipe
      ? [
          {
            ...things(1, r.recipe),
            words: `The ${itemById(r.recipe)?.name ?? r.recipe} recipe`,
          },
        ]
      : []),
    ...(r.hats
      ? [
          {
            picture: `hat:${r.hats.from[0]}` as const,
            count: r.hats.choose,
            words: `${r.hats.choose} hats of your choice from ${r.hats.from.length}`,
          },
        ]
      : []),
    ...(keepsake
      ? [
          {
            picture: `item:${keepsake.id}` as const,
            words: `${keepsake.name}, a keepsake`,
          },
        ]
      : []),
  ];
}

function letterGift(a: Attachment | undefined): CardReward[] {
  if (!a) return [];
  return [
    ...(a.gold ? [coins(a.gold)] : []),
    ...(a.items ?? []).map((i) => things(i.count, i.id)),
    ...(a.furniture ? [things(1, a.furniture)] : []),
    ...(a.recipe
      ? [
          {
            ...things(1, a.recipe),
            words: `The ${itemById(a.recipe)?.name ?? a.recipe} recipe`,
          },
        ]
      : []),
    ...(a.hat
      ? [
          {
            picture: `hat:${a.hat}` as const,
            words: hatById(a.hat)?.name ?? "A hat",
          },
        ]
      : []),
  ];
}

// ---- goals -------------------------------------------------------------------

/** Most hall goals listed as rows; the rest are behind one row that leads to Projects. */
const HALL_ROWS = 8;
/** The id of that row. */
export const MORE_ROW = "more";

/** What the Goals section lists: the open goals, and the hall's most pressing bundles. */
export function goalRows(
  goals: readonly GoalView[],
  pinned?: string,
): GoalView[] {
  let hall = 0;
  return goals.filter(
    (o) => !o.bundle || hall++ < HALL_ROWS || o.id === pinned,
  );
}

function goalCard(g: GameState, o: GoalView): JournalCard {
  const base = {
    id: o.id,
    ...placeOf(o.where, o.spot),
    ...(o.warning ? { warning: o.warning } : {}),
    ...(o.id === g.goals.pinned ? { kept: true as const } : {}),
    act: "keep" as const,
  };
  const b = o.bundle && g.hall.bundles.find((x) => x.id === o.bundle);
  if (b) {
    const missing = bundleNeeds(g, b).filter((n) => !n.given);
    // The one to go after first, whose picture is on the farm's goal line too; what is carried leads.
    const first = b.items.find((i) => i.id === o.item);
    const lead = first && slotItem(first);
    const rank = (n: CardNeed): number =>
      n.have >= n.need ? 0 : n.item === lead ? 1 : 2;
    missing.sort((x, y) => rank(x) - rank(y));
    return {
      ...base,
      title: o.name ?? o.title,
      picture: `item:${lead ?? missing[0]?.item ?? slotItem(b.items[0]!)}`,
      ...fitWords([o.todo ?? o.line, ...o.how]),
      needs: missing,
      rewards: bundleRewards(b.reward),
      progress: bundleProgress(g, b),
    };
  }
  const d = goalById(o.id);
  const count = d && goalCount(g, d);
  return {
    ...base,
    title: o.title,
    picture: d?.picture ?? "mark:visit",
    ...fitWords(o.how),
    needs: d ? dataNeeds(g, d) : [],
    rewards: [],
    ...(count
      ? { progress: { ...count, words: `${count.have} of ${count.need}` } }
      : {}),
  };
}

/** The Goals section: the open goals, a way to the hall's other bundles, and the goals just met. */
export function goalCards(
  g: GameState,
  goals: readonly GoalView[],
  c?: GuideControls,
): JournalCard[] {
  const rows = goalRows(goals, g.goals.pinned);
  const more = goals.length - rows.length;
  return [
    ...rows.map((o) => goalCard(g, o)),
    ...(more > 0
      ? [
          {
            id: MORE_ROW,
            title: `${more} more in the hall`,
            picture: "building:hall" as const,
            words: "The hall's other bundles are under Projects.",
            needs: [],
            rewards: [],
            ...placeOf("hearthwell", HALL_SPOT),
            act: "projects" as const,
          },
        ]
      : []),
    ...recentGoals(g).map((d): JournalCard => ({
      id: d.id,
      title: d.title,
      picture: d.picture,
      ...fitWords(d.how.map((l) => deviceWords(l, c))),
      needs: [],
      rewards: [],
      ...placeOf(d.where),
      done: true,
    })),
  ];
}

// ---- quests ------------------------------------------------------------------

/** Give a request up from the journal. Costs nothing (note 50). True if it was open. */
export function cancelQuest(g: GameState, id: string): boolean {
  return g.quests.cancel(id);
}

function questCard(g: GameState, q: Quest): JournalCard {
  const { item, count } = q.want;
  const isReady = ready(g, q);
  const have = isReady
    ? count
    : q.type === "gathering"
      ? q.progress
      : g.inventory.count(item);
  const board = "the request board in Hearthwell";
  const left = daysLeft(q, g.day.clock.day);
  return {
    id: q.id,
    title: wantText(q),
    picture: `item:${item}`,
    words: isReady
      ? `Ready: go to ${board} for your pay.`
      : q.type === "gathering"
        ? `Only what you gather after you took it counts. Then go to ${board} for your pay.`
        : `Bring them to ${board}.`,
    needs: [
      {
        item,
        have: Math.min(have, count),
        need: count,
        words: itemById(item)?.name ?? item,
      },
    ],
    rewards: [coins(q.reward.gold)],
    progress: {
      have: Math.min(have, count),
      need: count,
      words: q.type === "gathering" ? "Gathered" : "In your pack",
    },
    days: { left, total: Math.max(REQUEST_DAYS, left) },
    ...placeOf("hearthwell"),
    act: "cancel",
  };
}

/** The Quests section: the wedding, if one is near or was, then the requests, newest last. */
export function questCards(g: GameState): JournalCard[] {
  const wedding = weddingMark(g);
  const { spouse, married } = g.marriage;
  const who = spouse ? (shownNameOf(spouse) ?? "your love") : "your love";
  return [
    ...(wedding
      ? [
          {
            id: "wedding",
            title: married ? `Married to ${who}` : `Wedding with ${who}`,
            picture: (spouse ? `face:${spouse}` : "mark:petted") as CardPicture,
            words: wedding,
            needs: [],
            rewards: [],
          },
        ]
      : []),
    ...g.quests.open().map((q) => questCard(g, q)),
  ];
}

// ---- projects ----------------------------------------------------------------

/** A bundle's picture in the hall's list: its prize, or its first good. */
function bundlePicture(b: BundleDef): CardPicture {
  if (b.reward.item) return `item:${b.reward.item.id}`;
  return b.reward.money ? "coin:" : `item:${slotItem(b.items[0]!)}`;
}

/** The village hall: the bundles of each open room, with all their goods. */
export function projectCards(g: GameState): JournalCard[] {
  const { hall } = g;
  return HALL_ROOMS.flatMap((room) => {
    const status = hall.roomStatus(room.id);
    if (status !== "ready" && status !== "done") return [];
    return hall.bundlesIn(room.id).map((b): JournalCard => ({
      id: b.id,
      title: bundleWord(b),
      picture: bundlePicture(b),
      // Which house it is and where: a player looked for it half a morning (note 148, player n14).
      ...fitWords([b.hint, HALL_WAY]),
      needs: bundleNeeds(g, b),
      rewards: bundleRewards(b.reward),
      progress: bundleProgress(g, b),
      ...placeOf("hearthwell", `${room.name}: ${HALL_SPOT}`),
      ...(hall.complete(b.id) ? { done: true } : {}),
    }));
  });
}

// ---- mail --------------------------------------------------------------------

/** Letters received, newest first: the words of the read ones, and what came with them. */
export function mailCards(g: GameState): JournalCard[] {
  return g.mail.kept().map((e) => {
    const l = letterOf(e);
    const { season, dayOfSeason } = dateOf(e.received ?? e.due);
    const unread = e.state === "waiting";
    const from = VILLAGERS.find((v) => v.name === l?.sender);
    const at = `${l?.sender ?? "Somebody"}, ${season} ${dayOfSeason}`;
    return {
      id: e.id,
      title: l?.title ?? e.id,
      picture: from
        ? (`face:${from.id}` as const)
        : unread
          ? "mark:letter"
          : "mark:letter-open",
      words: unread
        ? `From ${at}. It waits in the mailbox by your house.`
        : (l?.body ?? ""),
      needs: [],
      rewards: unread ? [] : letterGift(l?.attachment),
      ...(e.state === "opened"
        ? { warning: "The gift still waits in the mailbox." }
        : {}),
      letter: { unread, body: !unread },
      ...(unread ? placeOf("farm") : { more: `From ${at}` }),
    };
  });
}

/** The card a section opens on: the first one still to do, or of the requests the newest. */
export function firstCard(
  section: JournalSection,
  cards: readonly JournalCard[],
): string | undefined {
  if (section === "quests") return cards.at(-1)?.id;
  return (cards.find((c) => !c.done) ?? cards[0])?.id;
}
