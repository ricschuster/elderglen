// The guest's copy of the farm follows the host (note 53, issue 976). Rule: no prediction. A guest
// sends an intent and waits for the host's `applied`, which goes to everyone, the sender included,
// so every intent (own or another player's) is applied exactly once. A `rejected` changes nothing
// locally (the scene shows the reason). Pure: no Phaser, no DOM.
import type { CreatureRow, ServerMsg } from "../core/protocol";
import { applyMarriageIntent } from "../core/marriageintents";
import { applyFarmIntent, MAPPED_KINDS } from "../core/roomintents";
import { applyWorldFx } from "../core/worldfx";
import { applyScreenIntent } from "../core/screenintents";
import type { GameState } from "../core/save";
import {
  loadCreature,
  type Creature,
  type CreatureState,
} from "../core/creatures";
import { syncPlayer } from "../core/players";
import { floorOf, groundOfMap, viewOf } from "../core/roommaps";

/** A map's ground, and a mine floor's rocks and ladder, as the host sent them (note 109). */
function applyMapState(
  g: GameState,
  m: Extract<ServerMsg, { t: "mapstate" }>,
): boolean {
  const v = viewOf(g, m.map);
  if (!v) return false;
  const ground = groundOfMap(g, v.id);
  if (!ground) return false;
  ground.load(m.ground);
  if (v.kind === "mine" && m.floor) {
    const f = floorOf(g, v.floor!);
    f.rocks.load(m.floor.rocks);
    f.ladder = m.floor.ladder ? { ...m.floor.ladder } : undefined;
  }
  return true;
}

/** Every state a row may name; a new `CreatureState` does not compile until it is listed. */
const CREATURE_STATES: Record<CreatureState, true> = {
  wander: true,
  chase: true,
  windup: true,
  dash: true,
  recover: true,
  stagger: true,
};

/** A row as a creature. State and face come off the network: a missing or unknown one keeps the default. */
function creatureOfRow(r: CreatureRow): Creature | undefined {
  const c = loadCreature(r);
  if (!c) return undefined;
  if (r.state && Object.hasOwn(CREATURE_STATES, r.state)) c.state = r.state;
  if (Number.isFinite(r.face)) c.face = r.face!;
  return c;
}

/** The creatures of a floor or map as the host stepped them (note 109 rule 7). */
function applyCreatures(
  g: GameState,
  m: Extract<ServerMsg, { t: "creatures" }>,
): boolean {
  const v = viewOf(g, m.map);
  if (!v) return false;
  const rows = m.rows.flatMap((r) => creatureOfRow(r) ?? []);
  if (v.kind === "mine") floorOf(g, v.floor!).creatures = rows;
  else {
    const w = g.areas[v.id];
    if (!w) return false;
    w.creatures = rows;
    w.creaturesDay = g.day.clock.day;
  }
  return true;
}

/**
 * Apply one server message to the guest's farm copy. True when the farm changed.
 * Intents that roll dice (tools, seeds, machines, forage, ponds) are not run here: the host sends what they
 * changed (`worldfx`, `player`, `mapstate`). The rest (buying, selling, beds, screens) are run again as the
 * host ran them; the sender's own record is overwritten by the host's `player` afterwards.
 */
export function applyServerMsg(
  g: GameState,
  m: ServerMsg,
  random: () => number = Math.random,
): boolean {
  if (m.t === "mapstate") return applyMapState(g, m);
  if (m.t === "creatures") return applyCreatures(g, m);
  if (m.t === "worldfx") return applyWorldFx(g, m.map, m.fx);
  if (m.t === "player") return syncPlayer(g.players, m.rec);
  if (m.t !== "applied") return false;
  if (!g.players.has(m.by)) return false;
  // The tools, seeds and machines roll on the host: the result came in a `worldfx` and a `player` before this.
  if (MAPPED_KINDS.has(m.intent.kind)) return false;
  const mr = applyMarriageIntent(g, m.by, m.intent);
  if (mr !== null) return mr === undefined;
  const sr = applyScreenIntent(g, m.by, m.intent);
  if (sr !== null) return sr === undefined;
  const r = applyFarmIntent(g, m.by, m.intent, random);
  return r === undefined;
}
