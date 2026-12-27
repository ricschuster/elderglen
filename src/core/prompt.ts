import type { Parts } from "./controlschemes";

/** The action prompt's words and timing (note 148, "Reading the world"). */

/** How the player presses Action: a key, the Action button, a long touch or a tap on the thing. */
export type PromptMode = "key" | "button" | "hold" | "tap";

/** How a touch player presses Action with these scheme parts. */
export function touchMode(
  parts: Pick<Parts, "actionButton" | "tapDuration">,
): PromptMode {
  if (parts.actionButton) return "button";
  return parts.tapDuration ? "hold" : "tap";
}

/** "X  Talk to Hattie", or the same in touch words. */
export function promptLine(
  words: string,
  mode: PromptMode,
  key: string,
): string {
  if (mode === "key") return `${key}  ${words}`;
  const how = { button: "Action", hold: "Hold", tap: "Tap" }[mode];
  return `${how}: ${words}`;
}

/** What is waiting to be shown, and since when. */
export interface Settling {
  key: string;
  since: number;
}

/**
 * True once `key` has stayed the same for `delay` ms. Walking past things keeps
 * changing the key, so nothing flickers up. An empty key never shows.
 */
export function settled(
  state: Settling,
  key: string,
  now: number,
  delay: number,
): boolean {
  if (state.key !== key) {
    state.key = key;
    state.since = now;
  }
  return key !== "" && now - state.since >= delay;
}
