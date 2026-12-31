import { audio } from "../audio/engine";
import { roomFoot, roomKindAt, roomPress } from "../core/animal-room";
import { COOP_HEATER } from "../core/items";
import type { Vec } from "../core/movement";
import type { Intent } from "../core/protocol";
import { heldAt } from "../core/toolbar";
import { GuestSession } from "../net/session";
import type { FarmScene } from "./FarmScene";
import { dispatch } from "./guestlive";

/**
 * The things in the coop and the barn, worked where they stand (note 167): the bench, the hopper, the incubator and
 * the heater. The rule is `core/animal-room.ts`; everyone's press goes out as an `animal-room` intent, so all copies
 * of a shared game do it.
 */

/** What is in the farmer's hand, if it is an item. */
const inHand = (farm: FarmScene): string | undefined => {
  const held = heldAt(farm.state, farm.selected);
  return held.kind === "item" ? held.id : undefined;
};

/** True when one of the room's things stands on the tile. */
export const roomThing = (farm: FarmScene, at: Vec): boolean =>
  roomKindAt(farm.state, farm.map, farm.mapId, at.x, at.y) !== undefined;

/** The tile of the thing whose picture is on a tile. */
export const roomThingUnder = (farm: FarmScene, at: Vec): Vec | undefined =>
  roomFoot(farm.state, farm.map, farm.mapId, at.x, at.y);

/** True with a heater in hand on open floor of a coop or barn: it is put down there. */
export const heaterFloor = (farm: FarmScene, at: Vec): boolean =>
  inHand(farm) === COOP_HEATER && pressAt(farm, at)?.kind === "floor";

const pressAt = (farm: FarmScene, at: Vec) =>
  roomPress(farm.state, farm.map, farm.mapId, at.x, at.y, inHand(farm));

/** Press on a tile of the room. False when nothing there takes it. */
export function roomAction(farm: FarmScene, at: Vec): boolean {
  const press = pressAt(farm, at);
  if (!press) return false;
  const done = (why?: string): void => {
    if (!why && press.cue) audio.sfx(press.cue);
    farm.message = why ?? press.line;
    farm.render();
  };
  if (!press.run) {
    done(press.line);
    return true;
  }
  const item = inHand(farm);
  const intent: Intent = {
    kind: "animal-room",
    map: farm.mapId,
    x: at.x,
    y: at.y,
    ...(item === undefined ? {} : { item }),
  };
  if (farm.net instanceof GuestSession) farm.net.ask(intent, done);
  else done(dispatch(farm.state, intent));
  return true;
}
