import { animalsIn } from "../core/animals";
import { caskDone } from "../core/cask";
import { caveDehydratorDone } from "../core/cave";
import { barsReady } from "../core/furnace";
import type { GameState } from "../core/save";
import { jobDone } from "../core/machines";

/**
 * Everything the clock alone can change in the pictures of a map (note 150), as one text. A
 * plain ten minutes that leaves it the same needs no redraw. Lamps, lights and shop doors are
 * watched each frame and ask for their own redraw; what a player does redraws at once.
 */
export function tickKey(g: GameState, map: string, lamps: boolean): string {
  const bits: unknown[] = [map, g.day.clock.day, g.weather, lamps];
  for (const m of [...g.machines.each(), ...g.indoorMachines.each()])
    bits.push(m.id, m.x, m.y, m.job?.output, jobDone(g, m));
  for (const c of g.casks.each(map)) bits.push(c.x, c.y, caskDone(g, c));
  for (const b of ["coop", "barn"] as const)
    for (const a of animalsIn(g, b)) bits.push(a.id, a.outside);
  bits.push(caveDehydratorDone(g), barsReady(g));
  return bits.join(" ");
}
