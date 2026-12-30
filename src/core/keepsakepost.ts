/**
 * A save that finished a bundle before the keepsakes existed gets its keepsake by letter
 * (note 155). The load calls this once: the save written afterwards says it has been done.
 */
import { KEEPSAKES } from "./keepsakes";
import type { GameState } from "./save";

export function postKeepsakes(g: GameState): void {
  const day = g.day.clock.day;
  for (const k of KEEPSAKES) {
    if (!g.hall.complete(k.bundle)) continue;
    const name = g.hall.bundles.find((b) => b.id === k.bundle)!.name;
    const id = `keepsake-${k.id}`;
    g.mail.queue(id, day, {
      id,
      sender: "The village hall",
      title: k.name,
      body: `You finished the ${name} bundle. There is a keepsake for it now, so here is yours. Thank you again.`,
      trigger: { kind: "event", event: id },
      attachment: { items: [{ id: k.id, count: 1 }] },
    });
  }
  g.mail.deliver(day);
}
