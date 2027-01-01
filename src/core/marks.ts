/**
 * The kit's small pictures and the pure sums behind them (note 167): the names on the marks sheet
 * (`art/ui/marks.json`), the key help line read into key caps, and a bar's fill.
 */

/** Every picture on the marks sheet; each is also its texture key. */
export const MARKS = [
  "clock",
  "day-full",
  "day-empty",
  "fed",
  "hungry",
  "petted",
  "unpetted",
  "mood-good",
  "mood-fine",
  "mood-low",
  "shield",
  "damage",
  "tick",
  "pin",
  "fish",
  "mine",
  "visit",
  "skill-farming",
  "skill-foraging",
  "skill-mining",
  "skill-fishing",
  "skill-combat",
  "withered",
  "sound",
  "screen",
  "controls",
  "game",
  "players",
  "key",
  "key-wide",
  "key-arrows",
  "key-enter",
  "key-esc",
  "key-space",
  "key-updown",
  "key-leftright",
  "letter",
  "letter-open",
  "resist",
  "move",
  "take-down",
] as const;
export type MarkName = (typeof MARKS)[number];

/** A drawn key: its picture, and the letters written on a blank cap. */
export interface KeyCap {
  mark: MarkName;
  label?: string;
}

/** One part of a help line. With no keys it is plain words, shown whatever the input. */
export interface HintPart {
  keys: KeyCap[];
  words: string;
}

const POINTER =
  /^(?:tap|click|hover|drag|hold|right-click|press|swipe|(?:the )?wheel)$/i;
const POINTER_WORDS = /\b(?:tap|click|drag|wheel|swipe|hover)\b/i;

/** Both arrows of one axis, written as a pair, are one cap that shows just that axis. */
const PAIRS: [RegExp, MarkName][] = [
  [/^(?:up,down|down,up)$/i, "key-updown"],
  [/^(?:left,right|right,left)$/i, "key-leftright"],
];

function capFor(token: string): KeyCap | undefined {
  if (/^(?:arrows|up|down|left|right)$/i.test(token))
    return { mark: "key-arrows" };
  if (/^enter$/i.test(token)) return { mark: "key-enter" };
  if (/^esc$/i.test(token)) return { mark: "key-esc" };
  if (/^space$/i.test(token)) return { mark: "key-space" };
  if (/^[A-Z0-9]$/.test(token)) return { mark: "key", label: token };
  if (/^(?:tab|backspace|type|\d-\d)$/i.test(token))
    return { mark: "key-wide", label: token };
  return undefined;
}

/**
 * Reads a help line written as words ("Arrows: move   Esc: close", parts two spaces or more apart)
 * into key caps. Parts, and alternatives, about tapping, clicking, dragging or the wheel are dropped.
 */
export function parseHint(text: string): HintPart[] {
  const out: HintPart[] = [];
  for (const part of text.split(/ {2,}/)) {
    if (!part.trim()) continue;
    const colon = part.indexOf(":");
    const tokens =
      colon < 0
        ? []
        : part
            .slice(0, colon)
            .split(/\s*(?:,|\/|\bor\b|\band\b)\s*/i)
            .filter(Boolean);
    const arrows = tokens.filter((t) => !POINTER.test(t)).join();
    const pair = PAIRS.find(([test]) => test.test(arrows))?.[1];
    const caps = tokens.map((t): KeyCap | undefined =>
      pair && !POINTER.test(t) ? { mark: pair } : capFor(t),
    );
    const isKeys =
      tokens.length > 0 &&
      tokens.every((t, i) => caps[i] !== undefined || POINTER.test(t));
    if (!isKeys) {
      if (!POINTER_WORDS.test(part)) out.push({ keys: [], words: part.trim() });
      continue;
    }
    const keys: KeyCap[] = [];
    for (const c of caps)
      if (c && !keys.some((k) => k.mark === c.mark && k.label === c.label))
        keys.push(c);
    if (keys.length > 0)
      out.push({ keys, words: part.slice(colon + 1).trim() });
  }
  return out;
}

/**
 * How much of a bar `inner` units long is filled, in whole steps of `step`. Anything above nothing
 * shows one step, and only a reached `max` fills it. A `max` of 0 or less is an empty bar.
 */
export function barFill(
  value: number,
  max: number,
  inner: number,
  step = 4,
): number {
  if (max <= 0 || value <= 0) return 0;
  if (value >= max) return inner;
  const whole = Math.floor((inner * value) / max / step) * step;
  return Math.max(step, Math.min(whole, inner - step));
}
