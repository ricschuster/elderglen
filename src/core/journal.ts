import { CATEGORY_NAMES, type ArtisanCategory } from "./artisan";
import { rewardText, HALL_ROOMS } from "./bundles";
import {
  HALL_SPOT,
  HALL_WAY,
  missingGoods,
  recentGoals,
  type GoalView,
} from "./goals";
import { whereFromSlot } from "./goods";
import { dateOf } from "./calendar";
import { weddingMark } from "./courtship";
import { itemById } from "./items";
import { letterOf } from "./mail";
import { daysLeft, ready, wantText } from "./quests";
import { VALLEY_AREAS } from "./valleymap";
import type { GameState } from "./save";

/**
 * The journal's sections (notes 49 and 148): Goals, Quests, Projects and Mail. Plain
 * lines of text read from the game state, never changing it, so the scene only
 * draws them and tests can check them.
 */
export const JOURNAL_SECTIONS = [
  { key: "goals", label: "Goals" },
  { key: "quests", label: "Quests" },
  { key: "projects", label: "Projects" },
  { key: "mail", label: "Mail" },
] as const;

export type JournalSection = (typeof JOURNAL_SECTIONS)[number]["key"];

/** One open request: its title and the detail lines shown when expanded. */
export interface QuestEntry {
  id: string;
  title: string;
  details: string[];
}

/** The open requests as entries: title, then progress, pay and time left. */
export function questEntries(g: GameState): QuestEntry[] {
  const day = g.day.clock.day;
  return g.quests.open().map((q) => {
    const left = daysLeft(q, day);
    const progress =
      q.type === "gathering"
        ? `${Math.min(q.progress, q.want.count)} of ${q.want.count} gathered`
        : ready(g, q)
          ? "You have it in the pack"
          : "Not enough in the pack yet";
    return {
      id: q.id,
      title: wantText(q),
      details: [
        `${progress}.`,
        `Pays ${q.reward.gold}g. ${left} ${left === 1 ? "day" : "days"} left.`,
      ],
    };
  });
}

/** Which entries start open: only the one just added (the newest). */
export function defaultExpanded(entries: QuestEntry[]): Set<string> {
  const last = entries[entries.length - 1];
  return new Set(last ? [last.id] : []);
}

/** Flip one entry open or shut. Returns a new set. */
export function toggleExpanded(open: Set<string>, id: string): Set<string> {
  const next = new Set(open);
  if (!next.delete(id)) next.add(id);
  return next;
}

/** A journal line, with its row id when it is a title that opens and shuts (tap target). */
export interface JournalLine {
  text: string;
  row?: string;
  /** The goal id when this line is a Show on screen button (tap target). */
  pin?: string;
  /** The quest id when this line is a Cancel button (tap target). */
  cancel?: string;
  /** Confirm-step buttons: the quest id they answer for. */
  yes?: string;
  no?: string;
}

/** Give a request up from the journal. Costs nothing (note 50). True if it was open. */
export function cancelQuest(g: GameState, id: string): boolean {
  return g.quests.cancel(id);
}

const title = (text: string, id: string, open: boolean, selected?: string) => ({
  text: `${id === selected ? ">" : " "} ${open ? "[-]" : "[+]"} ${text}`,
  row: id,
});

/** Quest entries as lines: a marker and title, then details if expanded. */
export function questView(
  entries: QuestEntry[],
  open: Set<string>,
  selected?: string,
): JournalLine[] {
  const out: JournalLine[] = [];
  for (const e of entries) {
    const isOpen = open.has(e.id);
    out.push(title(e.title, e.id, isOpen, selected));
    if (isOpen) {
      for (const d of e.details) out.push({ text: `       ${d}` });
      out.push({ text: "       [ Cancel request ]", cancel: e.id });
    }
  }
  return out;
}

/** The Quests section: the wedding, if one is near or was, then the requests. One waiting on its Cancel asks yes or no. */
export function questLines(
  g: GameState,
  open: Set<string> = new Set(),
  selected?: string,
  confirming?: string,
): JournalLine[] {
  const entries = questEntries(g);
  const wedding = weddingMark(g);
  const head: JournalLine[] = wedding ? [{ text: wedding }] : [];
  if (entries.length === 0)
    return [
      ...head,
      { text: "No open requests." },
      { text: "Take one from the request board and it will be listed here." },
    ];
  return [
    ...head,
    ...questView(entries, open, selected).flatMap((l): JournalLine[] =>
      l.cancel && l.cancel === confirming
        ? [
            { text: "       Cancel this request?" },
            { text: "       [ Yes, cancel it ]", yes: l.cancel },
            { text: "       [ No, keep it ]", no: l.cancel },
          ]
        : [l],
    ),
  ];
}

const goodName = (id: string): string =>
  itemById(id)?.name ?? CATEGORY_NAMES[id as ArtisanCategory] ?? id;

/** Most hall goals listed as rows; the rest are named in one line. */
const HALL_ROWS = 8;

/** What the Goals section lists as rows: the open goals, and the hall's most pressing bundles. */
export function goalRows(
  goals: readonly GoalView[],
  pinned?: string,
): GoalView[] {
  let hall = 0;
  return goals.filter(
    (o) => !o.bundle || hall++ < HALL_ROWS || o.id === pinned,
  );
}

/**
 * The Goals section: each open goal, the one on screen marked, with where and how under
 * it when open, then the goals met these last days.
 */
export function goalView(
  g: GameState,
  goals: readonly GoalView[],
  open: Set<string>,
  shown?: string,
  selected?: string,
): JournalLine[] {
  const out: JournalLine[] = [];
  const rows = goalRows(goals, g.goals.pinned);
  for (const o of rows) {
    const isOpen = open.has(o.id);
    const mark = o.id === shown ? "   (on screen)" : "";
    out.push(title(`${o.title}${mark}`, o.id, isOpen, selected));
    if (!isOpen) continue;
    const area = o.spot ?? VALLEY_AREAS.find((a) => a.id === o.where)?.name;
    if (o.warning) out.push({ text: `       ${o.warning}` });
    if (area) out.push({ text: `       Where: ${area}` });
    for (const h of o.how) out.push({ text: `       ${h}` });
    out.push({
      text:
        o.id === g.goals.pinned
          ? "       [ Stop keeping on screen ]"
          : "       [ Keep on screen ]",
      pin: o.id,
    });
  }
  const more = goals.length - rows.length;
  if (more > 0)
    out.push({
      text: `    And ${more} more ${more === 1 ? "bundle" : "bundles"} in the hall: see Projects.`,
    });
  if (out.length === 0)
    out.push({ text: "Nothing is asked of you. The valley is yours." });
  const met = recentGoals(g);
  if (met.length)
    out.push(
      { text: "Done these last days:" },
      ...met.map((t) => ({ text: `    [x] ${t}` })),
    );
  return out;
}

/** The hall bundles that start open in Projects: the first one still missing something. */
export function defaultProjects(g: GameState): Set<string> {
  const first = g.hall.openBundles.find((b) => !g.hall.complete(b.id));
  return new Set(first ? [first.id] : []);
}

/**
 * The village hall: each open room's bundles. An open bundle lists the goods it still
 * needs, and an open good says where it comes from (`goods.ts`).
 */
export function projectView(
  g: GameState,
  open: Set<string>,
  selected?: string,
): JournalLine[] {
  const { hall } = g;
  // Which house it is and where: a player looked for it half a morning (note 148, player n14).
  const out: JournalLine[] = [
    { text: `${HALL_SPOT}.` },
    { text: `    ${HALL_WAY}` },
  ];
  for (const room of HALL_ROOMS) {
    const status = hall.roomStatus(room.id);
    if (status !== "ready" && status !== "done") continue;
    out.push({ text: `${room.name}${status === "done" ? " (done)" : ""}` });
    for (const b of hall.bundlesIn(room.id)) {
      if (hall.complete(b.id)) {
        out.push({ text: `      ${b.name}: done` });
        continue;
      }
      const given = hall.handedIn(b.id);
      const isOpen = open.has(b.id);
      out.push(
        title(
          `${b.name}: ${given.length} of ${b.required}${isOpen && b.items.length > b.required ? `, any ${b.required} of these ${b.items.length}` : ""}`,
          b.id,
          isOpen,
          selected,
        ),
      );
      if (!isOpen) continue;
      out.push({ text: `       Reward: ${rewardText(b)}` });
      if (given.length)
        out.push({
          text: `       Handed in: ${given.map(goodName).join(", ")}`,
        });
      out.push({ text: "       Still needs:" });
      for (const m of missingGoods(g, b)) {
        const id = `${b.id}/${m.slot.id}`;
        const count =
          m.slot.count > 1
            ? ` ${hall.have(b.id, m.slot.id)}/${m.slot.count}`
            : "";
        const line = title(
          `${m.name}${count}${m.inPack ? "   (you carry it)" : ""}`,
          id,
          open.has(id),
          selected,
        );
        out.push({ ...line, text: `     ${line.text}` });
        if (open.has(id))
          out.push({ text: `            ${whereFromSlot(m.slot)}` });
      }
    }
  }
  return out.length ? out : [{ text: "The hall has no project open yet." }];
}

/** Letters received, newest first, with whether a gift waits. */
export function mailLines(g: GameState): string[] {
  const kept = g.mail.kept();
  if (kept.length === 0) return ["No letters yet."];
  return kept.map((e) => {
    const l = letterOf(e);
    const { season, dayOfSeason } = dateOf(e.received ?? e.due);
    const mark =
      e.state === "waiting"
        ? "unread"
        : e.state === "opened"
          ? "gift waiting"
          : "read";
    return `${l?.title ?? e.id}   ${l?.sender ?? ""}   ${season} ${dayOfSeason}   (${mark})`;
  });
}
