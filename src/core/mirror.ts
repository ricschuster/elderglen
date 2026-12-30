/**
 * The home mirror (note 158): a wall piece every home has, and the hair and eyes it changes.
 * Each player has their own look: the host's is the farm's `look`, a guest's sits on their
 * record. Pure rules, free of Phaser and the DOM.
 */
import { canStand } from "./furniture";
import { homeMapOf } from "./homeplace";
import { homeData, homeMapId } from "./homes";
import { houseTile5 } from "./house";
import { lightAt } from "./lights";
import { faceOf, parseFace, type PlayerLook } from "./look";
import type { FarmMap } from "./map";
import { LOCAL_PLAYER, type PlayerId, type Players } from "./players";
import type { GameState } from "./save";
import { hasFlag, setFlag } from "./worldflags";

/** The furniture id of the mirror. */
export const MIRROR = "home-mirror";

/** The start room's back wall clear of the trunk, the glass, the hearth and the wall's posts. */
export const MIRROR_SPOT = { x: 39, y: houseTile5(39, 23).y };

/** A player's look as they are drawn: the farm's, with their own hair and eyes. */
export function playerLook(
  g: { look: PlayerLook; players: Players },
  id: PlayerId,
): PlayerLook {
  const face = g.players.has(id) ? g.players.get(id).face : undefined;
  return face ? { ...g.look, ...face } : g.look;
}

/** Change one player's own hair and eyes. Returns why not, for data that is not a face. */
export function setFace(
  g: GameState,
  by: PlayerId,
  raw: unknown,
): string | undefined {
  const face = parseFace(raw);
  if (!face) return "bad mirror-face";
  if (!g.players.has(by)) return "no such player";
  if (by !== LOCAL_PLAYER) {
    g.players.get(by).face = face;
    return undefined;
  }
  // A guest who never chose has been showing the host's face: they keep it.
  for (const p of g.players.each())
    if (p.id !== LOCAL_PLAYER) p.face ??= faceOf(g.look);
  g.look = { ...g.look, ...face };
  return undefined;
}

/** The free back wall tile, with clear floor below, nearest the mirror's own spot. */
function freeSpot(
  g: GameState,
  map: FarmMap,
  mapId: string,
): { x: number; y: number } | undefined {
  const clear = (x: number, y: number) =>
    !map.isBlocked(x, y) &&
    !map.serviceAt(x, y) &&
    !map.exitAt(x, y) &&
    !g.furniture.pieceAt(mapId, x, y) &&
    !g.chests.at(mapId, x, y) &&
    !lightAt(g, mapId, x, y) &&
    !g.indoorMachines.get(x, y, mapId) &&
    !g.casks.at(x, y, mapId);
  let best: { x: number; y: number; far: number } | undefined;
  for (let y = 0; y < map.height; y++)
    for (let x = 0; x < map.width; x++) {
      const far = (x - MIRROR_SPOT.x) ** 2 + (y - MIRROR_SPOT.y) ** 2;
      if (
        (!best || far < best.far) &&
        map.isBackWall(x, y) &&
        canStand(g, map, mapId, x, y, MIRROR) &&
        clear(x, y + 1)
      )
        best = { x, y, far };
    }
  return best;
}

/** With no free wall the mirror comes by letter, which keeps it until the pack has room. */
function postMirror(g: GameState, owner: PlayerId): void {
  const mail = g.players.get(owner).mail;
  const day = g.day.clock.day;
  mail.queue(MIRROR, day, {
    id: MIRROR,
    sender: "The carpenter",
    title: "A mirror",
    body: "Every house should have a mirror, so here is yours. I could not find a clear bit of wall, so hang it where you like.",
    trigger: { kind: "event", event: MIRROR },
    attachment: { items: [{ id: MIRROR, count: 1 }] },
  });
  mail.deliver(day);
}

/**
 * Give every home its mirror, once: the farmhouse and each cabin with an owner. Nothing of the
 * player's is moved. Safe to call at any time.
 */
export function giveMirrors(g: GameState): void {
  const owners = [
    LOCAL_PLAYER,
    ...(g.cabins?.cabins ?? []).flatMap((c) => c.ownerKey ?? []),
  ];
  for (const owner of owners) {
    const mapId = homeMapId(owner);
    const flag = `mirror-${owner}`;
    if (hasFlag(g, flag) || !homeData(g, mapId) || !g.players.has(owner))
      continue;
    setFlag(g, flag);
    const spot = freeSpot(g, homeMapOf(g, mapId)!, mapId);
    if (spot) g.furniture.add(mapId, spot.x, spot.y, MIRROR);
    else postMirror(g, owner);
  }
}
