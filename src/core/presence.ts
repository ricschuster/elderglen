/**
 * Whether a place with nothing drawn on it has anything there now (note 148). Its name tag and
 * the prompt show only then; Action still says why not.
 */
import { sellerProblem } from "./courtship";
import { CART_KIND } from "./map";
import { minesOpen } from "./mines";
import { cartsRunning, stopOfService } from "./roomrewards";
import type { GameState } from "./save";
import { traderProblem } from "./trader";

export function serviceThere(g: GameState, kind: string, id: string): boolean {
  const { day, minutes } = g.day.clock;
  if (kind === CART_KIND) {
    const stop = stopOfService(id);
    return (
      !!stop &&
      cartsRunning(g) &&
      (stop.requires !== "mines-open" || minesOpen(day))
    );
  }
  if (kind === "trader") return traderProblem(day, minutes) === "";
  if (kind === "rain-seller") return sellerProblem(g) === "";
  return true;
}
