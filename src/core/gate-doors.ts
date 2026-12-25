import data from "../content/gate-doors.json";
import { parseGate } from "./gates";

/**
 * The drawn door of a gated room (note 146 G6): which picture it is, where it stands and whether
 * it is open. The door never decides who may pass, `gates.ts` does. Pure: no Phaser, no DOM.
 */

export interface GateDoorLook {
  look: string;
  swing?: "west" | "east";
}

/** A door's gate rectangle, in tiles. */
export interface DoorRect {
  x: number;
  y: number;
  w: number;
  h: number;
}

/** Somebody near a door: their feet in map pixels, and the tile they are about to step on. */
export interface DoorPasser {
  x: number;
  y: number;
  ahead?: { x: number; y: number } | undefined;
}

const looks = data as unknown as Record<string, Record<string, GateDoorLook>>;

/** The last frame of the swing: 0 is shut, this is open. */
export const DOOR_OPEN_FRAME = 2;
/** How far past the doorway, in pixels, a body still holds the door open. */
export const DOOR_HOLD = 10;

/** The door drawn for a gate rule on this map, if any. */
export function gateDoorLook(
  mapId: string,
  rule: string,
): GateDoorLook | undefined {
  const slug = parseGate(rule)?.slug;
  return slug === undefined ? undefined : looks[mapId]?.[slug];
}

/** True when this body opens the door (it is about to step through) or, once open, holds it. */
export function doorHeld(
  r: DoorRect,
  p: DoorPasser,
  open: boolean,
  ts = 16,
): boolean {
  const a = p.ahead;
  if (a && a.x >= r.x && a.x < r.x + r.w && a.y >= r.y && a.y < r.y + r.h)
    return true;
  // Feet stand on a tile's lower edge, so the edge itself counts as inside.
  const pad = open ? DOOR_HOLD : 0;
  return (
    p.x > r.x * ts - pad &&
    p.x < (r.x + r.w) * ts + pad &&
    p.y > r.y * ts - pad &&
    p.y <= (r.y + r.h) * ts + pad
  );
}

/** Where a door's picture goes (its top left, in map pixels) and the foot line it sorts by. */
export function doorPlace(
  look: string,
  r: DoorRect,
  frame: number,
  ts = 16,
): { x: number; y: number; sortY: number } {
  const x = r.x * ts;
  const foot = (r.y + r.h) * ts;
  // Over the ladder's hole, on the wall behind everybody.
  if (look === "hatch") return { x: x + 5, y: foot - 50, sortY: r.y * ts - 32 };
  if (look.startsWith("front")) return { x, y: foot - 48, sortY: foot };
  // The leaf turns on the north jamb: folded back it stands behind whoever walks through.
  const sortY = frame === 0 ? foot : r.y * ts + (frame === 1 ? 8 : 2);
  return { x: x - 8, y: foot - 80, sortY };
}
