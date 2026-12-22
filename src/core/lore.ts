import pageData from "../content/lore-pages.json";
import carveData from "../content/inscriptions.json";
import { LOCAL_PLAYER } from "./playerid";
import type { PlayerId } from "./players";
import { seeded } from "./rng";
import type { GameState } from "./save";

/**
 * The found library pages and the carved inscriptions of ring 1
 * (`docs/design/144_ring1_lore.md`, sections 3, 5 and 8). Pages come in a fixed
 * order whatever the source, one a day at most. The count found belongs to the
 * world; which are read belongs to a player. Free of Phaser and the DOM.
 */
export interface LorePage {
  id: string;
  title: string;
  byline: string;
  /** Paragraphs split by a blank line; `_text_` is italic. */
  text: string;
}

export interface Inscription {
  id: string;
  map: string;
  x: number;
  y: number;
  holder: string;
  words: string;
  /** A line about a chalk candle below the words. */
  candle?: string;
  /** No picture of the holder exists yet: a rock is drawn (art pass). */
  standin?: boolean;
  /** The tile is open in the map file and is made solid on load. */
  block?: boolean;
}

export const LORE_PAGES: readonly LorePage[] = pageData.pages;
export const PAGE_TOTAL = LORE_PAGES.length;
export const LAST_PAGE_LINE = pageData.lastLine;
export const PAGE_SHELF = pageData.shelf;
export const INSCRIPTIONS = carveData.inscriptions as readonly Inscription[];

export type PageSource = "dig" | "rock" | "chest";

/** Chance per roll (placeholders, note 07). */
export const PAGE_CHANCE: Record<PageSource, number> = {
  dig: 0.12,
  rock: 0.005,
  chest: 0.1,
};
/** After this many days without a page the next digging spot is certain. */
export const PITY_DAYS = 7;

/** World state: how many pages are found, and the day of the last one. */
export interface LoreFound {
  found: number;
  day: number;
}

export const pagesFound = (g: GameState): number => g.lore?.found ?? 0;

export const pageById = (id: string): LorePage | undefined =>
  LORE_PAGES.find((p) => p.id === id);

/**
 * A stream of its own, so a page roll never moves the draws of `g.rng` that
 * tools, tests and sims already depend on.
 */
export function pageRandom(
  g: GameState,
  source: PageSource,
  x: number,
  y: number,
): () => number {
  const salt = { dig: 1, rock: 2, chest: 3 }[source];
  return seeded(
    g.day.clock.day * 7727 +
      g.day.clock.minutes * 131 +
      x * 911 +
      y * 53 +
      salt,
  );
}

/**
 * Roll for the next page. Returns its id when one is found. Only the host's own
 * finds count for now: a guest's swing rolls nothing (M4).
 */
export function findPage(
  g: GameState,
  source: PageSource,
  random: () => number,
): string | undefined {
  if (g.players.localId !== LOCAL_PLAYER) return undefined;
  const found = pagesFound(g);
  if (found >= PAGE_TOTAL) return undefined;
  const today = g.day.clock.day;
  if (g.lore?.day === today) return undefined;
  const pity = source === "dig" && today - (g.lore?.day ?? 1) >= PITY_DAYS;
  if (!pity && random() >= PAGE_CHANCE[source]) return undefined;
  g.lore = { found: found + 1, day: today };
  return LORE_PAGES[found]!.id;
}

export const hasRead = (
  g: GameState,
  id: string,
  by: PlayerId = g.players.localId,
): boolean => g.loreReadBy?.[by]?.includes(id) ?? false;

/** Mark a found page read for a player. A page not yet found is ignored. */
export function markRead(
  g: GameState,
  id: string,
  by: PlayerId = g.players.localId,
): void {
  const at = LORE_PAGES.findIndex((p) => p.id === id);
  if (at < 0 || at >= pagesFound(g) || hasRead(g, id, by)) return;
  const all = (g.loreReadBy ??= {});
  (all[by] ??= []).push(id);
}

/** A row of the library shelf: a found page to read again, or a blank. */
export interface ShelfRow {
  id: string;
  title: string | undefined;
  unread: boolean;
}

export function shelfRows(g: GameState): ShelfRow[] {
  const found = pagesFound(g);
  return LORE_PAGES.map((p, i) => ({
    id: p.id,
    title: i < found ? p.title : undefined,
    unread: i < found && !hasRead(g, p.id),
  }));
}

export const inscriptionAt = (
  mapId: string,
  x: number,
  y: number,
): Inscription | undefined =>
  INSCRIPTIONS.find((c) => c.map === mapId && c.x === x && c.y === y);

export const isPageShelf = (mapId: string, x: number, y: number): boolean =>
  mapId === PAGE_SHELF.map && x === PAGE_SHELF.x && y === PAGE_SHELF.y;

/** True when Action reads something on this tile, so a tap on it walks there and acts. */
export const loreAt = (mapId: string, x: number, y: number): boolean =>
  isPageShelf(mapId, x, y) || !!inscriptionAt(mapId, x, y);

/** The words of an inscription as the sign box shows them. */
export const inscriptionLine = (c: Inscription): string =>
  c.candle ? `${c.words}\n${c.candle}` : c.words;

export interface Span {
  text: string;
  italic: boolean;
  /** The scraped away gap. */
  gap: boolean;
}

/** One line of page text in runs: `_italic_` and the [scraped away] gap (bold marks dropped). */
export function spans(line: string): Span[] {
  const out: Span[] = [];
  let italic = false;
  for (const part of line.replace(/\*\*/g, "").split(/(_|\[scraped away\])/)) {
    if (part === "_") italic = !italic;
    else if (part)
      out.push({ text: part, italic, gap: part === "[scraped away]" });
  }
  return out;
}
