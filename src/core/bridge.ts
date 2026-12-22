import type { GameState } from "./save";

/**
 * The bridge at the east end of Hearthwell (note 144): broken until the Last Seat
 * scene, then mended all but one stone, then whole after the bridge scene. Free of
 * Phaser and the DOM.
 */
export type BridgeState = "broken" | "mended" | "whole";

export const BRIDGE_MAP = "hearthwell";
/** The map condition under which the deck can be walked. */
export const BRIDGE_HOLD = "bridge-whole";

export function bridgeState(g: GameState): BridgeState {
  const seen = g.story.played;
  if (seen.includes("bridge-scene")) return "whole";
  return seen.includes("hall-scene-last-seat") ? "mended" : "broken";
}

/** The far bank is as far as ring 1 goes. */
export const FAR_BANK_LINE =
  "The road runs on into the long grass. You have a letter to carry and nothing packed for it. Another day.";

export const onFarBank = (mapId: string, x: number): boolean =>
  mapId === BRIDGE_MAP && x >= 119;
