/**
 * The first lessons (note 148, "Reading the world"): one short line at a time, in the words of
 * the player's own device and keys, gone for good once the player has done the thing. Also the
 * full list of controls for the card (G, and Options). Free of Phaser and the DOM.
 */
import { keyLabel, type Bindings } from "./bindings";
import type { Parts } from "./controlschemes";
import { touchMode } from "./prompt";

export const LESSONS = [
  "walk",
  "choose",
  "use",
  "act",
  "row",
  "journal",
  "menu",
] as const;
export type LessonId = (typeof LESSONS)[number];

/** The quiet time before the first lesson, and after one is learned. */
export const LESSON_GAP_MS = 3000;
/** How far the farmer has to walk, in world pixels, to know how. */
export const WALKED_PX = 40;

export const isLesson = (id: unknown): id is LessonId =>
  LESSONS.includes(id as LessonId);

/**
 * The save keeps what has been learned. Only a new farm has the list: a save without it is from
 * a player who already plays, and sees no lessons. Learning is counted whether or not the lesson
 * was on screen. True when this was news.
 */
export function learn(g: { lessons?: LessonId[] }, id: LessonId): boolean {
  if (!g.lessons || g.lessons.includes(id)) return false;
  g.lessons.push(id);
  return true;
}

/** What makes a lesson worth showing now. The others always are. */
export interface Useful {
  /** A tool is in the hand. */
  tool: boolean;
  /** Something here has an Action. */
  thing: boolean;
  /** A finger could water a row: tapping, can in hand, a few dry plants. */
  row?: boolean;
}

/** The lesson to show: the first one not learned that is useful now. */
export function nextLesson(
  learned: readonly LessonId[] | undefined,
  useful: Useful,
): LessonId | undefined {
  if (!learned) return undefined;
  return LESSONS.find(
    (id) =>
      !learned.includes(id) &&
      (id !== "use" || useful.tool) &&
      (id !== "act" || useful.thing) &&
      (id !== "row" || !!useful.row),
  );
}

/** How this device is played: the keyboard and mouse, or a touch scheme's parts. */
export type HelpDevice =
  { touch: false; bindings: Bindings } | { touch: true; parts: Parts };

const keys = (b: Bindings, ...ids: string[]): string[] =>
  ids.map((id) => keyLabel(b[id] ?? id));

const MOVE = ["moveUp", "moveLeft", "moveDown", "moveRight"];

/** The lesson's one line. `tool` is the held tool's name, for the line about using it. */
export function lessonLine(id: LessonId, d: HelpDevice, tool = "tool"): string {
  if (!d.touch) {
    const k = (a: string) => keys(d.bindings, a)[0]!;
    return {
      walk: `Walk with ${keys(d.bindings, ...MOVE).join(" ")} or the arrows.`,
      choose: `Pick a tool: ${k("slot1")} to ${k("slot9")}, or click it.`,
      use: `Press ${k("use")} or click to use the ${tool}.`,
      act: `Press ${k("action")} or right click to act.`,
      row: `Hold ${k("use")} or the button and move along a row.`,
      journal: `Press ${k("journal")} to open the journal.`,
      menu: `Press ${k("menu")} for the menu, ${k("map")} for the map.`,
    }[id];
  }
  const p = d.parts;
  const stick = p.stick !== "none";
  return {
    walk:
      p.tap && stick
        ? "Tap the ground, or drag, to walk."
        : p.tap
          ? "Tap the ground to walk."
          : "Drag on the left to walk.",
    choose: "Tap a tool on the left to hold it.",
    use: p.useButton
      ? `Tap Use to use the ${tool}.`
      : p.tapDuration
        ? `Tap the right side to use the ${tool}.`
        : `Tap a spot to use the ${tool} there.`,
    act: {
      button: "Tap Action to act on things.",
      hold: "Hold on the right side to act.",
      tap: "Tap a thing to act on it.",
      key: "",
    }[touchMode(p)],
    row: "Draw a finger along a row to water it.",
    journal: "Tap Journal to see what to do.",
    menu: "Tap Menu for your pack and map.",
  }[id];
}

/** Every control, for the card over the screen. */
export function controlLines(d: HelpDevice): string[] {
  if (d.touch)
    return [
      ...LESSONS.filter((id) => id !== "row" || d.parts.tap).map((id) =>
        lessonLine(id, d),
      ),
      "Hold a finger on a crop, chest or machine to read about it.",
      "To craft: the hammer in the Menu. To wear a hat: the Pack there.",
      "Sleep in your bed to end the day.",
    ];
  const k = (a: string) => keys(d.bindings, a)[0]!;
  return [
    `Move: ${keys(d.bindings, ...MOVE).join(" ")} or the arrows`,
    `Use the held tool: ${k("use")}, Space or left click`,
    `Action: ${k("action")} or right click`,
    `Eat: ${k("eat")}    Turn furniture: ${k("rotate")}`,
    `Tools: ${k("slot1")} to ${k("slot9")}    Next row: ${k("nextRow")} (Shift: back)`,
    `Menu: ${k("menu")} or Esc    Map: ${k("map")}`,
    `Journal: ${k("journal")}    Skills: ${k("skills")}`,
    `Crafting: ${k("craft")}    Clothes: ${k("hats")}`,
    `Sleep: your bed, or ${k("endDay")}`,
    `This card: ${k("hints")}`,
  ];
}
