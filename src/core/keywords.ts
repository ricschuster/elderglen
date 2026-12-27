/**
 * The foot line of a screen in the words of the player's device (note 148, row 8). The lines are written for keys, in
 * parts split by two spaces or more ("Arrows: move   Esc: close"). By touch the buttons say it all, so a part that
 * names only keys is dropped, and a part with a touch way keeps that way ("Tap or Enter: open" is "Tap: open").
 */
const KEY =
  "(?:Arrows|Enter|Space|Esc|Tab|Backspace|Up|Down|Left|Right|1-4|[A-Z]|[0-9]|the wheel|Wheel)";
const ONLY_KEYS = new RegExp(
  `^${KEY}(?:(?:,? (?:and|or) |, |/)${KEY})*(?: \\([^)]*\\))?:`,
  "i",
);

export function deviceWords(text: string, touch: boolean): string {
  // With a mouse a tap is a click.
  if (!touch)
    return text.replace(/\bTap\b/g, "Click").replace(/\btap\b/g, "click");
  return text
    .split(/ {2,}/)
    .map((part) =>
      part
        .replace(/^(Tap or Enter|Enter or tap)/, "Tap")
        .replace(/^Drag, Up and Down, or the wheel/, "Drag")
        .replace(/^Space or press and hold/, "Press and hold")
        .replace(/^Wheel or swipe/, "Swipe")
        .replace(/^Hold or right-click: ([^(]*) \(.*\)/, "Hold: $1")
        .replace(/ \((?:Esc|Enter)\)$/, "")
        .replace(/^Hover a piece/, "Hold a piece"),
    )
    .filter((part) => part && !ONLY_KEYS.test(part))
    .join("   ");
}
