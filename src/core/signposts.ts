/** What a signpost says when it is read (note 148): where the ways lead from here. */
import { exitLabel } from "./labels";
import type { FarmMap } from "./map";
import { isEdgeExit } from "./nametags";
import { sceneryFoot } from "./scenerymark";

const SIDES = ["North", "East", "South", "West"] as const;
type Side = (typeof SIDES)[number];

const isSignpost = (map: FarmMap, x: number, y: number): boolean =>
  map.scenery.some((m) => {
    if (m.art !== "signpost") return false;
    const f = sceneryFoot(m, "signpost")!;
    return x >= f.x && x < f.x + f.w && y >= f.y && y < f.y + f.h;
  });

/** The map edge an exit's area lies on. */
function edgeSide(
  map: FarmMap,
  e: { x: number; y: number; w: number; h: number },
): Side {
  if (e.y <= 0) return "North";
  if (e.y + e.h >= map.height) return "South";
  return e.x <= 0 ? "West" : "East";
}

/** The words of the signpost on this tile, a line for each way; undefined where none stands. */
export function signpostText(
  map: FarmMap,
  x: number,
  y: number,
): string | undefined {
  if (!isSignpost(map, x, y)) return undefined;
  const ways = new Map<Side, string[]>();
  const add = (side: Side, name: string): void => {
    const list = ways.get(side) ?? [];
    if (!list.includes(name)) ways.set(side, [...list, name]);
  };
  for (const e of map.exits) {
    // A second road to a place (to_mountain_hall) is not a second place.
    const name = exitLabel(e.id.replace(/_hall$/, ""));
    if (name && isEdgeExit(e, map.width, map.height))
      add(edgeSide(map, e), name);
  }
  const lines = SIDES.flatMap((side) => {
    const names = ways.get(side);
    return names ? [`${side}: ${names.join(", ")}.`] : [];
  });
  // The hall is out of sight of both posts, over another bridge (note 148).
  if (map.exits.some((e) => e.id === "hall"))
    lines.push(
      "Village hall: over the stone bridge by the smithy, then north.",
    );
  return lines.length > 0 ? lines.join("\n") : "The paint has worn away.";
}
