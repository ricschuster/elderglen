/**
 * Messages split by kind (note 146 G7). What stops the player, or is to be read, opens the dialogue
 * box; small news slides in at the bottom left. The kind is given where the message is made.
 */

export type MessageKind = "box" | "news";

/** Refused actions that need explaining, by reason. */
const BOXED_REASONS = /^(needs a better |backpack full$)/;

/** The kind of a message: the one given, else by a refusal's reason, else small news. */
export function messageKind(of: {
  kind?: MessageKind;
  refusal?: string;
}): MessageKind {
  return of.kind ?? (BOXED_REASONS.test(of.refusal ?? "") ? "box" : "news");
}

/**
 * When a box message may open. It waits out a paused farm (a menu, fishing), a map change, a cutscene
 * and a tool swing; during a festival's timed activity it is shown as news instead.
 */
export function boxTiming(at: {
  busy: boolean;
  swinging: boolean;
  activity: boolean;
}): "open" | "wait" | "news" {
  if (at.activity) return "news";
  return at.busy || at.swinging ? "wait" : "open";
}

export interface NewsLine {
  id: number;
  text: string;
  /** The item whose icon the line shows. */
  item?: string;
  /** Set on an item gain: how many so far. */
  count?: number;
  age: number;
}

export const NEWS_MAX = 4;
export const NEWS_MS = 3500;
export const NEWS_FADE_MS = 500;

/** The stacked news lines, oldest first. */
export class NewsLog {
  lines: NewsLine[] = [];
  /** Counts up with every post, so the screen can chime once. */
  posted = 0;
  private next = 1;

  /** A line of news. The same words again refresh their line; words added to the last line replace it. */
  post(text: string, item?: string): void {
    const last = this.lines.at(-1);
    const old =
      this.lines.find((l) => l.count === undefined && l.text === text) ??
      (last && last.count === undefined && text.startsWith(`${last.text} `)
        ? last
        : undefined);
    if (old) this.lines = this.lines.filter((l) => l !== old);
    this.push({ text, item: item ?? old?.item });
  }

  /** Items gained: the same item again raises the count in its line. */
  gain(item: string, name: string, n: number): void {
    const old = this.lines.find(
      (l) => l.count !== undefined && l.item === item,
    );
    if (old) this.lines = this.lines.filter((l) => l !== old);
    const count = (old?.count ?? 0) + n;
    this.push({ text: `+${count} ${name}`, item, count });
  }

  private push(line: Omit<NewsLine, "id" | "age">): void {
    this.posted++;
    this.lines.push({ ...line, id: this.next++, age: 0 });
    this.lines.splice(0, this.lines.length - NEWS_MAX);
  }

  tick(ms: number): void {
    for (const l of this.lines) l.age += ms;
    this.lines = this.lines.filter((l) => l.age < NEWS_MS);
  }
}

export const newsAlpha = (line: NewsLine): number =>
  Math.min(1, (NEWS_MS - line.age) / NEWS_FADE_MS);

/** What has been added between two counts of the pack. */
export function gains(
  before: ReadonlyMap<string, number>,
  after: ReadonlyMap<string, number>,
): [string, number][] {
  return [...after]
    .map(([id, n]): [string, number] => [id, n - (before.get(id) ?? 0)])
    .filter(([, n]) => n > 0);
}
