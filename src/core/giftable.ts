import { isToolId } from "./toolitems";
import { isKeepsake } from "./keepsakes";
import { HOMEWARD_PIN } from "./items";
import { LANTERN_BOX } from "./lanternbox";
import { MIRROR } from "./mirror";
import { isWeapon } from "./combat";
import { RODS } from "./fishing";
import { ringById } from "./equipment";
import { bootsById } from "./equipment";

/**
 * Whether a thing in hand is handed over as a gift. What the farmer works, fights or dresses with never is: a tap on
 * the shopkeeper with the rod in hand gave the rod away for good (note 148, player 30).
 */
export const giftable = (id: string): boolean =>
  !isToolId(id) &&
  !isKeepsake(id) &&
  id !== HOMEWARD_PIN &&
  id !== LANTERN_BOX &&
  id !== MIRROR &&
  !isWeapon(id) &&
  !RODS.some((r) => r.id === id) &&
  !ringById(id) &&
  !bootsById(id);
