import type { Facing } from "../core/animal-wander";
import type { HerdAsk, HerdRow } from "../core/herd-sync";
import type { AnimalActor, AnimalHerd } from "./farm-animals";
import {
  FADE_MS,
  key,
  moveAnimalAside,
  pxOf,
  settleAnimal,
  tileAt,
} from "./farm-animals";
import type { FarmScene } from "./FarmScene";

// Two players, one herd (note 140 A4e). In a session one player per map runs the herd (the host if there,
// else the lowest numbered guest); the others draw the rows the runner sends. This file holds what
// `farm-animals.ts` needs for that: the role, placing a follower's actors, the handover, and the asks.

export type HerdRole = "solo" | "runner" | "follower";

const FACES: Facing[] = ["down", "right", "up", "left"];
const MODES = ["rest", "walk", "sleep"] as const;
/** How long a herd waits for the runner's rows before it spreads its own (ms of the herd clock). */
export const WAIT_FOR_ROWS_MS = 2000;
/** The least time between two asks for one animal (ms, real time). */
const ASK_EVERY_MS = 500;

/** Who wanders this herd now, and where the other players on the map stand. Single player: "solo", nothing else. */
export function herdRole(farm: FarmScene, h: AnimalHerd): HerdRole {
  const net = farm.net;
  if (!net) {
    h.others = [];
    h.otherTiles = new Set();
    return "solo";
  }
  const ts = farm.map.tileSize;
  h.others = net
    .remotes()
    .filter((r) => r.map === farm.mapId)
    .map((r) => ({ x: r.x, y: r.y }));
  h.otherTiles = new Set(
    h.others.map((p) => {
      const t = tileAt(ts, p.x, p.y);
      return key(t.x, t.y);
    }),
  );
  return net.herd.isRunner(farm.mapId) ? "runner" : "follower";
}

/** True while a player who came to a map others stand on waits for the rows (2 s at most), instead of spreading its own herd. */
export function waitingForRows(farm: FarmScene, h: AnimalHerd): boolean {
  const net = farm.net;
  return (
    !!net &&
    !h.spawned &&
    h.t < WAIT_FOR_ROWS_MS &&
    net.herd.othersOn(farm.mapId) > 0 &&
    !net.herd.hasRows(farm.mapId)
  );
}

function applyRow(a: AnimalActor, r: HerdRow): void {
  a.x = r[1];
  a.y = r[2];
  a.face = FACES[r[3]] ?? "down";
  a.mode = MODES[r[4]] ?? "rest";
  a.graze = r[5] === 1;
}

/** Put the actors where the latest rows say, at once (a herd made after the rows came). True when any row matched. */
export function placeFromRows(farm: FarmScene, h: AnimalHerd): boolean {
  const rows = farm.net?.herd.sample(h.map, performance.now());
  if (!rows || h.role === "solo") return false;
  let any = false;
  for (const r of rows) {
    const a = h.actors.get(r[0]);
    if (!a) continue;
    applyRow(a, r);
    a.fade = 0;
    a.alpha = 1;
    any = true;
  }
  return any;
}

/**
 * A follower's frame for one actor: it does not plan or wander, it stands where the blended rows put it. It fades
 * in and out as the runner's does: an animal the rules no longer show and the rows no longer name fades out.
 */
export function updateFollower(
  farm: FarmScene,
  h: AnimalHerd,
  a: AnimalActor,
  wanted: boolean,
  dt: number,
  rows: HerdRow[] | undefined,
): boolean {
  const row = rows?.find((r) => r[0] === a.id);
  if (!wanted && !row && a.fade >= 0) a.fade = -1;
  else if (wanted && a.fade < 0) a.fade = 1;
  if (a.fade !== 0) {
    a.alpha = Math.max(
      0,
      Math.min(1, a.alpha + (a.fade * dt * 1000) / FADE_MS),
    );
    if (a.fade > 0 && a.alpha >= 1) a.fade = 0;
    if (a.fade < 0 && a.alpha <= 0) return false;
  }
  a.hold = 0;
  a.aside = false;
  if (!row) {
    a.route = [];
    a.committed = false;
    return true;
  }
  applyRow(a, row);
  // While it walks, the tile it heads for is the newest row's: the push rule treats it as held too.
  const to =
    row[4] === 1
      ? farm.net?.herd.latest(h.map).find((r) => r[0] === a.id)
      : undefined;
  a.route = to ? [{ x: to[1], y: to[2] }] : [];
  a.committed = !!to;
  return true;
}

/** This player now runs the herd: every animal goes on from where it is drawn, walking to the middle of its tile (no jump). */
export function becomeRunner(farm: FarmScene, h: AnimalHerd): void {
  const ts = farm.map.tileSize;
  for (const a of h.actors.values()) {
    a.purpose = "wander";
    a.hold = 0;
    a.aside = false;
    a.leaving = false;
    a.stuck = undefined;
    a.until = h.t + h.random() * 1500;
    a.route = [];
    a.committed = false;
    const c = pxOf(ts, tileAt(ts, a.x, a.y));
    if (Math.hypot(c.x - a.x, c.y - a.y) > 0.5) {
      a.route = [c];
      a.mode = "walk";
      a.committed = true;
    } else if (a.mode === "walk") a.mode = "rest";
  }
}

/** This player no longer runs the herd: its actors stop where they are and wait for the new runner's rows. */
export function becomeFollower(h: AnimalHerd): void {
  for (const a of h.actors.values()) {
    a.route = [];
    a.committed = false;
    a.hold = 0;
    a.aside = false;
    if (a.mode === "walk") a.mode = "rest";
  }
}

/** The runner's rows: send them (about 5 times a second) when anyone else is on the map; `hand` is the last set. */
export function sendHerd(farm: FarmScene, h: AnimalHerd, hand: boolean): void {
  const net = farm.net;
  if (!net || net.herd.othersOn(farm.mapId) === 0) return;
  const rows: HerdRow[] = [];
  for (const a of h.actors.values())
    rows.push([
      a.id,
      Math.round(a.x * 10) / 10,
      Math.round(a.y * 10) / 10,
      Math.max(0, FACES.indexOf(a.face)),
      Math.max(0, MODES.indexOf(a.mode)),
      a.graze ? 1 : 0,
    ]);
  net.herd.send(farm.mapId, rows, performance.now(), hand);
}

/** The runner does what followers asked since the last frame. */
export function runAsks(farm: FarmScene): void {
  const net = farm.net;
  if (!net) return;
  for (const ask of net.herd.takeAsks(farm.mapId)) {
    if (ask.kind === "aside")
      moveAnimalAside(farm, ask.id, { x: ask.x, y: ask.y });
    else settleAnimal(farm, ask.id, ask.ms);
  }
}

/** A follower asks the runner about an animal, at most twice a second for each kind. */
export function askRunner(
  farm: FarmScene,
  h: AnimalHerd,
  id: number,
  ask: HerdAsk,
): void {
  const net = farm.net;
  if (!net) return;
  const now = performance.now();
  const k = id * 2 + (ask.kind === "wait" ? 1 : 0);
  if (now - (h.askAt.get(k) ?? -Infinity) < ASK_EVERY_MS) return;
  h.askAt.set(k, now);
  net.herd.ask(farm.mapId, ask);
}
