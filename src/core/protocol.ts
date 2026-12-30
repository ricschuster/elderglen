// Message shapes between a guest and the host Room (note 53, step 2). Plain JSON, no socket,
// no Phaser, no DOM. src/net/protocol.ts re-exports these for the socket code.
import type { CreatureSave, CreatureState } from "./creatures";
import type { WorldFx } from "./worldfx";
import type { Pile } from "./ground";
import type { Rock } from "./rocks";
import type { PlayerId, PlayerSave } from "./players";
import type { Treasure } from "./tackle";
import type { Spot } from "./forage";
import type { GateView } from "./festivalgate";
import {
  clampAsk,
  validAsk,
  validRows,
  type HerdAsk,
  type HerdRow,
} from "./herd-sync";

/**
 * A creature row of the `creatures` message: the saved fields plus what it is doing and where it faces
 * (radians), so a guest sees the wind up, the hit flash and the fade (note 141 C5b). Sent only, never saved.
 */
export type CreatureRow = CreatureSave & {
  state?: CreatureState;
  face?: number;
};

/** A change to the shared world, as the guest asks for it. The world adapter gives `kind` meaning. */
export interface Intent {
  kind: string;
  [key: string]: unknown;
}

/** Where a player stands: sent every tick, the only per-tick traffic. */
interface PosMsg {
  t: "pos";
  x: number;
  y: number;
  map: string;
  /** Facing, 0 to 3, optional. */
  dir?: number;
  /** Ids of players this client is passing through (the jam rule, JamTracker.isPassing). */
  pass?: PlayerId[];
  /** The guest's own clock in ms, echoed back for latency checks. */
  ts: number;
}

/**
 * A guest's own combat settings, from their device (note 109 "As built", settings). The host keeps them per guest and
 * applies them to that guest only.
 */
export interface GuestSettings {
  /** Combat Assist: half damage, wider telegraphs, nothing lost on defeat (note 22). */
  assist: boolean;
  /** "No creatures": the guest is not chased or hurt and sees none. */
  noCreatures: boolean;
}

export type ClientMsg =
  | {
      t: "join";
      name: string;
      /** The id given on a first join; sent again to rejoin as the same player. */
      id?: PlayerId;
      /** The guest's combat settings, sent on every join and rejoin. */
      settings?: GuestSettings;
    }
  | { t: "settings"; settings: GuestSettings }
  | PosMsg
  | { t: "intent"; seq: number; intent: Intent }
  | { t: "away"; away: boolean }
  /**
   * The herd of a map as its runner has it (note 140 A4e): not an intent, never touches the world. `hand` marks the
   * last rows of a runner who has just been replaced, so the new one starts from them.
   */
  | { t: "herd"; map: string; rows: HerdRow[]; hand?: boolean }
  /** A follower asks the runner of a map to move an animal aside or hold it still (note 140 A4e). */
  | { t: "herdask"; map: string; ask: HerdAsk }
  | { t: "leave" };

/** One player in a snapshot tick: x, y, ts, map, dir, pass. */
export type PosRow = [number, number, number, string, number, PlayerId[]];

/** Protocol version shown in the game list; bump when the messages change shape. 2: herd rows and asks (note 140 A4e). */
export const PROTOCOL_VERSION = 2;

export type ServerMsg =
  | {
      t: "hello";
      id: PlayerId;
      day: number;
      players: PlayerInfo[];
      /** Top-left tile of this player's cabin, when the world has one (they spawn beside it). */
      home?: { x: number; y: number };
      /** The tile to start on: the guest's own home, by their bed (note 110). A rejoin starts there too. */
      start?: { map: string; x: number; y: number };
    }
  /** The whole farm. Sent on join and on a day change to a guest who was away, never per tick. */
  | { t: "farm"; day: number; farm: string }
  /** Every tick: positions only. */
  | { t: "snap"; n: number; p: Record<PlayerId, PosRow>; min?: number }
  /** A world change the host applied. Sent to everyone, so all copies stay equal. */
  | { t: "applied"; seq: number; by: PlayerId; intent: Intent }
  | { t: "rejected"; seq: number; reason: string }
  /** The day rolled over for a guest who is present and not stale (the farm itself is re-sent each night). */
  | { t: "day"; day: number }
  /** The night's report for this guest alone: report lines (marriage news included) and gold lost. */
  | { t: "night"; day: number; lines: string[]; lost: number }
  /** Who is in bed and who is still up, by name, when that changes (the "who is left" notice). */
  | { t: "beds"; asleep: string[]; waiting: string[] }
  | { t: "joined"; player: PlayerInfo }
  | { t: "left"; id: PlayerId }
  /**
   * The ground piles of a map, and for a mine floor its rocks and ladder, sent when they change and when a
   * guest arrives on the map (note 109 rules 2 and 5). The guest's copy takes them as they are.
   */
  | {
      t: "mapstate";
      map: string;
      ground: Pile[];
      floor?: { rocks: Rock[]; ladder?: Spot };
    }
  /**
   * What changed in the world of a map (trees, rocks, soil and crops, machines, pots) as the host has it now,
   * sent to every guest before the `applied` of the intent that caused it and every few ticks for the host's
   * own changes. The guest copy takes the entries instead of rolling the rules itself (note 53).
   */
  | { t: "worldfx"; map: string; fx: WorldFx }
  /** The creatures of a mine floor or map, every tick, to the players on it (note 109 rule 7). */
  | { t: "creatures"; map: string; rows: CreatureRow[] }
  /** A bomb a guest lit, to the players on its map: it blinks for its fuse (note 109). */
  | { t: "bomb"; map: string; x: number; y: number; id: string; fuse: number }
  /** A bomb went off: the blast circle, and what it hurt is in the other messages (note 109). */
  | { t: "blast"; map: string; x: number; y: number; id: string }
  /** One player's own record after the host changed it (a hit, a kill, a catch, a faint): sent to that player. */
  | { t: "player"; id: PlayerId; rec: PlayerSave }
  /** What bit on a cast: the guest's catch screen runs it (note 109, "Fishing"). */
  | {
      t: "bite";
      kind: "none" | "fish" | "lobster" | "trash" | "find";
      /** The fish or item id. */
      item?: string;
      /** A treasure chest shows in the bar, and this is what it holds (note 155). */
      chest?: Treasure;
    }
  /** The player fainted in a fight: they wake at home, and this is what it cost (note 109 rule 6). */
  | {
      t: "faint";
      gold: number;
      lost: { id: string; count: number }[];
      /** The tile they wake on, in their own home (note 110 rule 1). */
      at?: { map: string; x: number; y: number };
    }
  /** The new morning: the tile the player wakes on, in the home they slept in or their own after a pass-out (note 110). */
  | { t: "wake"; map: string; x: number; y: number }
  /** Today's festival: the gate and the running event or display (note 111). To every player. */
  | { t: "festival"; view: FestivalView }
  /** A line the host has for one player about a festival result (a prize, a winner). */
  | { t: "fline"; text: string }
  /** The herd of a map from its runner, to the other players on the map (note 140 A4e). */
  | { t: "herd"; map: string; rows: HerdRow[] }
  /** A follower's ask for an animal, to the runner of the map (note 140 A4e). */
  | { t: "herdask"; map: string; from: PlayerId; ask: HerdAsk }
  /** The join was turned down; the host then closes the socket. */
  | { t: "refused"; reason: "full" | "in-use" | "no-free-cabin" };

/**
 * What every player is told about today's festival (note 111): the gate, and the main event or display that is
 * running. Sent to everyone whenever it changes; a guest keeps the latest.
 */
export interface FestivalView extends GateView {
  /** The Seedswap hunt in progress or done: packets still lying, counts by player, the target and seconds left. */
  hunt?: {
    packets: [number, number][];
    counts: Record<PlayerId, number>;
    target: number;
    left: number;
    done: boolean;
  };
  /** The ice contest: each entrant's count and result. */
  ice?: {
    win: number;
    entries: Record<PlayerId, { caught: number; status: string }>;
  };
  /** The Cake Day table: who has put a dish on, and the tasted quality. */
  cake?: { given: PlayerId[]; tasted?: string };
  /** The shared Harvest Showing display: the goods on it, who holds it, and the placing once judged. */
  showing?: {
    table: string[];
    holder?: PlayerId;
    result?: { place: number; points: number };
  };
}

export interface PlayerInfo {
  id: PlayerId;
  name: string;
}

export function encode(msg: ClientMsg | ServerMsg): string {
  return JSON.stringify(msg);
}

function validSettings(v: unknown): v is GuestSettings {
  if (typeof v !== "object" || v === null) return false;
  const s = v as Record<string, unknown>;
  return typeof s.assist === "boolean" && typeof s.noCreatures === "boolean";
}

/** Parse a client message. Returns undefined for anything malformed. */
export function decodeClient(text: string): ClientMsg | undefined {
  let m: unknown;
  try {
    m = JSON.parse(text);
  } catch {
    return undefined;
  }
  if (typeof m !== "object" || m === null) return undefined;
  const o = m as Record<string, unknown>;
  switch (o.t) {
    case "join":
      return typeof o.name === "string" &&
        (o.id === undefined || typeof o.id === "string") &&
        (o.settings === undefined || validSettings(o.settings))
        ? (m as ClientMsg)
        : undefined;
    case "settings":
      return validSettings(o.settings) ? (m as ClientMsg) : undefined;
    case "pos":
      return Number.isFinite(o.x) &&
        Number.isFinite(o.y) &&
        typeof o.map === "string" &&
        Number.isFinite(o.ts)
        ? (m as ClientMsg)
        : undefined;
    case "intent":
      return Number.isInteger(o.seq) &&
        typeof o.intent === "object" &&
        o.intent !== null &&
        typeof (o.intent as Intent).kind === "string"
        ? (m as ClientMsg)
        : undefined;
    case "herd":
      return typeof o.map === "string" &&
        validRows(o.rows) &&
        (o.hand === undefined || typeof o.hand === "boolean")
        ? (m as ClientMsg)
        : undefined;
    case "herdask":
      return typeof o.map === "string" && validAsk(o.ask)
        ? ({ ...o, ask: clampAsk(o.ask) } as ClientMsg)
        : undefined;
    case "away":
      return typeof o.away === "boolean" ? (m as ClientMsg) : undefined;
    case "leave":
      return m as ClientMsg;
    default:
      return undefined;
  }
}
