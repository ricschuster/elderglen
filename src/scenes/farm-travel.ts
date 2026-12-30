// The travel charms and the Homeward pin in the farm scene (note 156). The rules are in `core/travel.ts`.
import { audio } from "../audio/engine";
import { horseName } from "../core/horse";
import { LOCAL_PLAYER } from "../core/players";
import {
  NOT_AT_FESTIVAL,
  planTrip,
  useTravel,
  type Trip,
} from "../core/travel";
import { GuestSession } from "../net/session";
import { inHeldPlace } from "./farm-festival";
import type { FarmScene } from "./FarmScene";

/** Use the travel item `item`: go there, or say why not and keep it. */
export function travelBy(farm: FarmScene, item: string): void {
  if (farm.leaving || farm.marching || farm.lying || farm.petScene) return;
  if (farm.state.animals.mounted)
    return refuse(farm, `Get off ${horseName(farm.state)} first.`);
  if (farm.hunt || farm.ice || inHeldPlace(farm))
    return refuse(farm, NOT_AT_FESTIVAL);
  const from = farm.hereTile();
  const net = farm.net;
  if (net instanceof GuestSession) {
    // The host takes the charm from the guest's pack; the guest moves their own screen.
    const plan = planTrip(farm.state, item, from, net.localId);
    if ("problem" in plan) return refuse(farm, plan.problem);
    return net.ask({ kind: "travel-use", item, ...from }, (why) => {
      if (why) refuse(farm, why);
      else if (farm.mapId === from.map) go(farm, plan.trip);
    });
  }
  const who = net?.localId ?? LOCAL_PLAYER;
  const plan = useTravel(farm.state, item, from, who);
  if ("problem" in plan) return refuse(farm, plan.problem);
  go(farm, plan.trip);
}

function refuse(farm: FarmScene, why: string): void {
  farm.message = why;
  farm.render();
}

function go(farm: FarmScene, trip: Trip): void {
  farm.sitting = undefined;
  audio.sfx("door.open");
  farm.travel(trip.map, trip.entry, trip.at, true);
}

/** Move the farmer to the nearest open tile when the one they arrived on is taken. */
export function standClear(farm: FarmScene): void {
  const here = farm.hereTile();
  for (let r = 0; r <= 6; r++)
    for (let dy = -r; dy <= r; dy++)
      for (let dx = -r; dx <= r; dx++) {
        const x = here.x + dx;
        const y = here.y + dy;
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
        if (farm.tileBlocked(x, y) || farm.map.exitAt(x, y)) continue;
        if (r > 0) farm.placeAt(x, y);
        return;
      }
}
