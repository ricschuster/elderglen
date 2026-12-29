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
  body: string;
  /** System lines under the spoken words, and the line of the box they start on. */
  note: string;
  noteAt: number;
}

/** Lines a page holds, unless the box says otherwise. */
const PAGE_LINES = 4;

const count = (s: string): number => (s ? s.split("\n").length : 0);

/**
 * Lay a spoken line out in pages. Notes (a new heart, a shut shop) are not spoken: each starts its own line under
 * the words, all on the last page if they fit there, else on pages of their own. The first letter used to stand in a
 * gilded square of its own, and players read "hey took to you" (note 148).
 */
export function layout(
  text: string,
  width: number,
  notes: readonly string[] = [],
  perPage = PAGE_LINES,
): Page[] {
  const list: Page[] = pages(text, width, perPage).map((body) => ({
    body,
    note: "",
    noteAt: 0,
  }));
  if (notes.length > 0) {
    const all = pages(notes.join("\n"), width, perPage);
    const last = list.at(-1)!;
    const used = count(last.body);
    if (all.length === 1 && used + count(all[0]!) <= perPage) {
      last.note = all[0]!;
      last.noteAt = used;
    } else for (const p of all) list.push({ body: "", note: p, noteAt: 0 });
  }
  return list;
}
