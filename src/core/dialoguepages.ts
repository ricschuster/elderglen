/**
 * Dialogue paging and typing (note 124 call 10). Pure: the scene measures how many
 * characters fit a line and passes that in.
 */

/** Wrap text into lines of at most `width` characters; `\n` always breaks, overlong words are cut. */
function wrap(text: string, width: number): string[] {
  const out: string[] = [];
  for (const para of text.split("\n")) {
    let line = "";
    for (const word of para.split(/ +/).filter((w) => w.length > 0)) {
      let rest = word;
      while (rest.length > width) {
        if (line) {
          out.push(line);
          line = "";
        }
        out.push(rest.slice(0, width));
        rest = rest.slice(width);
      }
      if (!line) line = rest;
      else if (line.length + 1 + rest.length <= width) line += ` ${rest}`;
      else {
        out.push(line);
        line = rest;
      }
    }
    out.push(line);
  }
  return out;
}

/**
 * Split text into pages of at most `linesPerPage` lines of at most `charsPerLine`
 * characters. Each page is its lines joined by `\n`. Empty text gives one empty page.
 */
export function pages(
  text: string,
  charsPerLine: number,
  linesPerPage: number,
): string[] {
  const width = Math.max(1, Math.floor(charsPerLine));
  const per = Math.max(1, Math.floor(linesPerPage));
  const lines = wrap(text, width);
  const out: string[] = [];
  for (let i = 0; i < lines.length; i += per)
    out.push(lines.slice(i, i + per).join("\n"));
  return out.length > 0 ? out : [""];
}

/** The visible prefix of a page after `elapsedMs` at `cps` characters a second. */
export function typed(page: string, elapsedMs: number, cps: number): string {
  const n = Math.floor((Math.max(0, elapsedMs) * cps) / 1000);
  return page.slice(0, n);
}

export interface Page {
  /** The indented lines beside the initial (first page only). */
  head: string;
  body: string;
  /** System lines under the spoken words, and the line of the box they start on. */
  note: string;
  noteAt: number;
}

/** Lines a page holds, and how many of them stand beside the initial on the first page. */
const PAGE_LINES = 4;
const HEAD_LINES = 2;

/** Skip `n` non-space characters of `s`, then any spaces and newlines. */
function after(s: string, n: number): string {
  let i = 0;
  for (let seen = 0; i < s.length && seen < n; i++)
    if (!/\s/.test(s[i]!)) seen++;
  return s.slice(i).replace(/^\s+/, "");
}
const solid = (s: string): number => s.replace(/\s/g, "").length;
const count = (s: string): number => (s ? s.split("\n").length : 0);

/**
 * Lay a spoken line out in pages: the first has an initial with two indented lines beside it.
 * Notes (a new heart, a shut shop) are not spoken: each starts its own line under the words,
 * all on the last page if they fit there, else on pages of their own.
 */
export function layout(
  text: string,
  narrow: number,
  wide: number,
  notes: readonly string[] = [],
): { initial: string; list: Page[] } {
  const page = (head: string, body: string): Page => ({
    head,
    body,
    note: "",
    noteAt: 0,
  });
  const rest = text.slice(1);
  const head = pages(rest, narrow, HEAD_LINES)[0]!;
  const tail = after(rest, solid(head));
  const first = tail ? pages(tail, wide, PAGE_LINES - HEAD_LINES)[0]! : "";
  const list = [page(head, first)];
  const more = first ? after(tail, solid(first)) : "";
  if (more)
    for (const p of pages(more, wide, PAGE_LINES)) list.push(page("", p));
  if (notes.length > 0) {
    const all = pages(notes.join("\n"), wide, PAGE_LINES);
    const last = list.at(-1)!;
    const used = (last.head ? HEAD_LINES : 0) + count(last.body);
    if (all.length === 1 && used + count(all[0]!) <= PAGE_LINES) {
      last.note = all[0]!;
      last.noteAt = used;
    } else for (const p of all) list.push({ ...page("", ""), note: p });
  }
  return { initial: text.slice(0, 1), list };
}

/**
 * A system message or notice that fits one line, with no speaker: one page of plain text and no
 * initial (note 148). Undefined for anything spoken or longer.
 */
export function plainLine(
  name: string,
  portrait: string | undefined,
  text: string,
  width: number,
  notes: readonly string[] = [],
): { initial: string; list: Page[] } | undefined {
  if (name || portrait || notes.length > 0) return undefined;
  if (pages(text, width, 2).join("").includes("\n") || text.length > width)
    return undefined;
  return { initial: "", list: [{ head: "", body: text, note: "", noteAt: 0 }] };
}
