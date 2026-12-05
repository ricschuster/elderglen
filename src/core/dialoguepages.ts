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
