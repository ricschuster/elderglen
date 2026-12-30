/**
 * The hall keepsakes (note 155): one small piece for each of eleven bundles, given with the
 * machine reward. One of each, never bought, sold, given away or thrown away, looks only.
 * The outdoor ones are farm decorations, the wall ones furniture, and two are both (they have
 * a row in each table). Pure rules; the data is `src/content/keepsakes.json`.
 */
import keepsakeData from "../content/keepsakes.json";
import type { Season } from "./calendar";
import type { MachineLoop } from "./machineloop";
import type { Weather } from "./weather";

export interface KeepsakeDef {
  id: string;
  /** The picture's name: its sheet keys are `keepsake-<art>-<frame>`. */
  art: string;
  name: string;
  /** The bundle that gives it. */
  bundle: string;
  description: string;
  /** Ground shadows as [x of the middle from the picture's left edge, width], in pixels. */
  shadow: number[][];
  /** The picture follows the season instead of the clock. */
  seasonal?: boolean;
  loopWhen?: "always" | "day" | "night";
  loop?: { order: number[]; durs: number[] };
  /** Played in place of `loop` on a stormy day. */
  stormLoop?: { order: number[]; durs: number[] };
}

export const KEEPSAKES = keepsakeData as readonly KeepsakeDef[];

export const keepsakeById = (id: string | undefined): KeepsakeDef | undefined =>
  KEEPSAKES.find((k) => k.id === id);

export const isKeepsake = (id: string): boolean => !!keepsakeById(id);

/** The key of one drawn frame: a frame number, or a season for the seasonal pieces. */
export const keepsakeFrameKey = (
  def: KeepsakeDef,
  frame: number | Season,
): string => `keepsake-${def.art}-${frame}`;

/** The picture a piece shows when nothing moves. */
export const keepsakeStillKey = (def: KeepsakeDef, season: Season): string =>
  keepsakeFrameKey(def, def.seasonal ? season : 0);

/** The loop a standing piece plays now, or undefined while it holds still. */
export function keepsakeLoop(
  def: KeepsakeDef,
  now: { night: boolean; weather: Weather },
): MachineLoop | undefined {
  const loop =
    now.weather === "stormy" && def.stormLoop ? def.stormLoop : def.loop;
  if (!loop) return undefined;
  if (def.loopWhen === "night" && !now.night) return undefined;
  if (def.loopWhen === "day" && now.night) return undefined;
  return {
    ...loop,
    frames: Math.max(...loop.order) + 1,
    cellWidth: 16,
    particles: null,
  };
}
