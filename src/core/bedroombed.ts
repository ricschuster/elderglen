// The bed the first house upgrade brings (note 134, "The upgrade's bed"): a real bed piece stands in the new
// bedroom, where the map used to draw one. Given once per home; after that it is the player's to move or take
// up. Free of Phaser and the DOM.
import { maps } from "../content/maps";
import { peopleOf } from "./look";
import {
  canStand,
  footprintTiles,
  furnitureById,
  startPiece,
  styleOfPeople,
} from "./furniture";
import { bedsIn, homeData, homeHoldsOf, homeMapId } from "./homes";
import { HOUSE_MAP, houseVisibleTier } from "./house";
import { LOCAL_PLAYER, type PlayerId } from "./players";
import type { GameState } from "./save";
import { hasFlag, setFlag } from "./worldflags";

/** The anchor of the upgrade's bed, its head against the bedroom's back wall. */
export const BEDROOM_BED_TILE = { x: 46, y: 28 } as const;

/** The bedroom's floor at tier 1 (tiles, inclusive): where the bed goes when its own spot is taken. */
export const BEDROOM_FLOOR = { x0: 44, y0: 28, x1: 51, y1: 36 } as const;

/** The flag that a home has had its bedroom bed. */
export const bedroomBedFlag = (owner: PlayerId): string =>
  `bedroom-bed-${owner}`;

const inBedroom = (t: { x: number; y: number }) =>
  t.x >= BEDROOM_FLOOR.x0 &&
  t.x <= BEDROOM_FLOOR.x1 &&
  t.y >= BEDROOM_FLOOR.y0 &&
  t.y <= BEDROOM_FLOOR.y1;

/** The free anchor in the bedroom nearest the bed's own spot, or undefined when nothing fits. */
function bedSpot(
  g: GameState,
  mapId: string,
  id: string,
): { x: number; y: number } | undefined {
  const d = homeData(g, mapId)!;
  const holds = new Set(homeHoldsOf(g, mapId, false));
  const map = maps.getWith(HOUSE_MAP, holds, houseVisibleTier(d.tier));
  const def = furnitureById(id);
  const spots: { x: number; y: number }[] = [];
  for (let y = BEDROOM_FLOOR.y0; y <= BEDROOM_FLOOR.y1; y++)
    for (let x = BEDROOM_FLOOR.x0; x <= BEDROOM_FLOOR.x1; x++)
      spots.push({ x, y });
  const far = (s: { x: number; y: number }) =>
    (s.x - BEDROOM_BED_TILE.x) ** 2 + (s.y - BEDROOM_BED_TILE.y) ** 2;
  return spots
    .sort((a, b) => far(a) - far(b))
    .find(
      (s) =>
        footprintTiles(s.x, s.y, def, 0).every(
          (t) => inBedroom(t) && !g.chests.get(mapId, t.x, t.y),
        ) && canStand(g, map, mapId, s.x, s.y, id),
    );
}

/**
 * Give every home at tier 1 or above its bedroom bed, once: the farmhouse and each cabin. A home whose bedroom
 * already holds a bed keeps what it has. With no room for it, the bed goes to the owner as an item. Nothing of
 * the player's is moved or removed. Safe to call at any time.
 */
export function giveBedroomBeds(g: GameState): void {
  const owners = [
    LOCAL_PLAYER,
    ...(g.cabins?.cabins ?? []).flatMap((c) => c.ownerKey ?? []),
  ];
  for (const owner of owners) {
    const mapId = homeMapId(owner);
    const d = homeData(g, mapId);
    const flag = bedroomBedFlag(owner);
    if (!d || houseVisibleTier(d.tier) < 1 || hasFlag(g, flag)) continue;
    setFlag(g, flag);
    if (bedsIn(g, mapId).some((b) => b.tiles.some(inBedroom))) continue;
    // A guest's body is not kept on the player, so their cabin takes the host's people's style.
    const id = startPiece(styleOfPeople(peopleOf(g.look.body)), "bed");
    if (!id) continue;
    const spot = bedSpot(g, mapId, id);
    if (spot) g.furniture.add(mapId, spot.x, spot.y, id, 0);
    else if (owner !== LOCAL_PLAYER || !g.inventory.add(id))
      g.furniture.stash.push(id);
  }
}
