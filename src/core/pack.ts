/**
 * A small LZ packer for backup records (note 52): a save is repetitive JSON
 * and shrinks to a fraction. Pure and synchronous, so a backup can be made in
 * the same step as the write or delete it protects. A match is MARK, length,
 * distance. Every code stays below the surrogate range.
 */
const MARK = "\u0001";
const BASE = 32;
const MIN = 4;
const MAX_LEN = 50000;
const MAX_DIST = 50000;

export function pack(text: string): string {
  const out: string[] = [];
  const seen = new Map<string, number>();
  let i = 0;
  while (i < text.length) {
    let len = 0;
    let from = -1;
    if (i + MIN <= text.length) {
      const key = text.slice(i, i + MIN);
      const at = seen.get(key);
      seen.set(key, i);
      if (at !== undefined && i - at <= MAX_DIST) {
        from = at;
        len = MIN;
        while (
          len < MAX_LEN &&
          i + len < text.length &&
          text[at + len] === text[i + len]
        )
          len++;
      }
    }
    if (from >= 0) {
      out.push(MARK, code(len), code(i - from));
      // Remember the ground covered, sparsely, so later matches find it.
      for (let j = i + 1; j < i + len && j + MIN <= text.length; j += 2)
        seen.set(text.slice(j, j + MIN), j);
      i += len;
    } else {
      const c = text[i]!;
      // A literal mark is written as a match of length 0.
      out.push(c === MARK ? MARK + code(0) + code(0) : c);
      i++;
    }
  }
  return out.join("");
}

const code = (n: number): string => String.fromCharCode(n + BASE);

/** The text back, or undefined when the packed text is damaged. */
export function unpack(packed: string): string | undefined {
  let out = "";
  for (let i = 0; i < packed.length; i++) {
    if (packed[i] !== MARK) {
      out += packed[i];
      continue;
    }
    const len = packed.charCodeAt(i + 1) - BASE;
    const dist = packed.charCodeAt(i + 2) - BASE;
    i += 2;
    if (!(len >= 0) || !(dist >= 0)) return undefined;
    if (len === 0) {
      out += MARK;
      continue;
    }
    if (dist < 1 || dist > out.length || len > MAX_LEN) return undefined;
    const from = out.length - dist;
    // The source can overlap the text being written.
    const chunk = out.slice(from, from + len);
    out += chunk.length < len ? repeatTo(chunk, len) : chunk;
  }
  return out;
}

const repeatTo = (s: string, len: number): string =>
  s.repeat(Math.ceil(len / s.length)).slice(0, len);
