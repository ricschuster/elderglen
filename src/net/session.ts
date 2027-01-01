// The multiplayer session the farm reads (note 53, step 8). Phaser-free: the scene asks it
// where the other players are, tells it where this player is, and lets it drive the guest's
// clock. A host runs the Room over the same GameState it plays; a guest holds a GuestClient
// and a copy of the farm. One session at a time, kept at module level so it survives the
// scene restarts a map change makes.
import { DAY_START } from "../core/clock";
import { cabinSpawnTile } from "../core/cabins";
import { farmMapOf } from "../core/farmtypes";
import { isHouseMap } from "../core/house";
import { LOCAL_PLAYER, localView, type PlayerId } from "../core/players";
import type {
  FestivalView,
  Intent,
  PlayerInfo,
  PosRow,
  ServerMsg,
} from "../core/protocol";
import type { BedStatus } from "../core/room";
import { GameRoomWorld } from "../core/roomworld";
import { deserialize, type GameState } from "../core/save";
import type { GuestClient } from "./client";
import { HerdLink } from "./herdlink";
import { applyServerMsg } from "./guestapply";
import type { SocketPipe } from "./pipe";
import { RoomHost } from "./roomhost";

/** How often a guest reports its position, in ms (about 10 Hz). */
export const POS_INTERVAL_MS = 100;

/** Another player, as the farm draws them. x and y are pixels, as the scene keeps them. */
export interface RemotePlayer {
  id: PlayerId;
  name: string;
  x: number;
  y: number;
  map: string;
  dir: number;
}

/** Where this player stands, in the scene's pixels. */
export interface LocalPos {
  x: number;
  y: number;
  map: string;
  dir: number;
  /** Ids of players being walked through (the jam rule); sent with the position. */
  pass?: PlayerId[];
}

export interface NetSession {
  readonly role: "host" | "guest";
  readonly localId: PlayerId;
  /** False for a guest until intents exist: they can only walk and look. */
  readonly canAct: boolean;
  /** The latest word on today's festival (the gate, the running event), or undefined (note 111). */
  readonly festival: FestivalView | undefined;
  /** Festival lines the host has sent this player since the last call (prizes, winners). */
  takeFestivalLines(): string[];
  /** Everyone but this player. */
  remotes(): RemotePlayer[];
  /** The herd sync: who runs a map's animals, their rows and asks (note 140 A4e). Idle with one player. */
  readonly herd: HerdLink;
  /** Call every frame with `performance.now()`; the guest sends at most every POS_INTERVAL_MS. */
  reportPosition(p: LocalPos, nowMs: number): void;
  close(): void;
}

/** Turn position rows and the player list into other players, skipping `localId`. Pure. */
export function remotesFrom(
  rows: Record<PlayerId, PosRow>,
  infos: Iterable<PlayerInfo>,
  localId: PlayerId,
): RemotePlayer[] {
  const names = new Map<PlayerId, string>();
  for (const i of infos) names.set(i.id, i.name);
  const out: RemotePlayer[] = [];
  for (const [id, r] of Object.entries(rows)) {
    if (id === localId) continue;
    out.push({
      id,
      name: names.get(id) ?? id,
      x: r[0],
      y: r[1],
      map: r[3],
      dir: r[4],
    });
  }
  return out.sort((a, b) => a.id.localeCompare(b.id));
}

export class HostSession implements NetSession {
  readonly role = "host";
  readonly localId = LOCAL_PLAYER;
  readonly canAct = true;

  /** The festival view and lines the Room queued for the host's own player (see `startHostSession`). */
  festival: FestivalView | undefined;
  private lines: string[] = [];

  readonly herd: HerdLink;

  constructor(
    readonly host: RoomHost,
    readonly world: GameRoomWorld,
  ) {
    this.herd = new HerdLink({
      localId: () => LOCAL_PLAYER,
      others: () => this.remotes().map((r) => ({ id: r.id, map: r.map })),
      sendRows: (map, rows, hand) =>
        host.room.receive(LOCAL_PLAYER, { t: "herd", map, rows, hand }),
      sendAsk: (map, ask) =>
        host.room.receive(LOCAL_PLAYER, { t: "herdask", map, ask }),
    });
  }

  /** The host's own messages from the Room, each tick. */
  takeMessages(msgs: ServerMsg[]): void {
    for (const m of msgs) {
      if (this.herd.receive(m, performance.now())) continue;
      if (m.t === "festival") this.festival = m.view;
      else if (m.t === "fline") this.lines.push(m.text);
    }
  }

  takeFestivalLines(): string[] {
    return this.lines.splice(0);
  }

  remotes(): RemotePlayer[] {
    const room = this.host.room;
    return remotesFrom(room.positions(), room.info(), LOCAL_PLAYER);
  }

  reportPosition(p: LocalPos, nowMs: number): void {
    this.host.room.receive(LOCAL_PLAYER, {
      t: "pos",
      x: p.x,
      y: p.y,
      map: p.map,
      dir: p.dir,
      pass: p.pass,
      ts: nowMs,
    });
  }

  close(): void {
    void this.host.close();
  }
}

export class GuestSession implements NetSession {
  readonly role = "guest";
  readonly canAct = false;
  private lastSent = -Infinity;
  private farm: GameState | undefined;
  /** Called after a host `applied` changed the guest's farm copy (the scene redraws). */
  onChange?: () => void;
  /** Called with the reason when the host refuses an intent of this guest. */
  onRejected?: (reason: string) => void;
  /** Called with the night's report lines when the host ends the day (note 53, shared day end). */
  onNight?: (n: { day: number; lines: string[]; lost: number }) => void;
  /** Called with what bit after this guest's cast (the catch screen runs it, note 109). */
  onBite?: (b: Extract<ServerMsg, { t: "bite" }>) => void;
  /** Called when a bomb is lit or goes off on the map this guest stands on (note 109). */
  onBomb?: (m: Extract<ServerMsg, { t: "bomb" | "blast" }>) => void;
  /** Called when this guest fainted in a fight: they wake at home, this is the cost (note 109 rule 6). */
  onFaint?: (f: Extract<ServerMsg, { t: "faint" }>) => void;
  /** Called at the new morning with the tile this guest wakes on (note 110 rule 1). */
  onWake?: (w: Extract<ServerMsg, { t: "wake" }>) => void;
  /** The latest festival view from the host (note 111), and the lines waiting to be shown. */
  festival: FestivalView | undefined;
  private lines: string[] = [];
  /** Called when the festival view or a festival line arrives. */
  onFestival?: () => void;
  takeFestivalLines(): string[] {
    return this.lines.splice(0);
  }
  /** The latest bed state from the host, and a callback when it changes. */
  beds: BedStatus = { asleep: [], waiting: [] };
  onBeds?: () => void;

  readonly herd: HerdLink;

  constructor(readonly client: GuestClient) {
    client.onMessage = (m) => this.follow(m);
    this.herd = new HerdLink({
      localId: () => this.client.id,
      others: () => this.remotes().map((r) => ({ id: r.id, map: r.map })),
      sendRows: (map, rows, hand) => this.client.sendHerd(map, rows, hand),
      sendAsk: (map, ask) => this.client.sendHerdAsk(map, ask),
    });
  }

  /** Callbacks waiting for the host's answer to an intent, by seq (see `ask`). */
  private readonly answers = new Map<number, (reason?: string) => void>();

  private follow(m: ServerMsg): void {
    if (this.herd.receive(m, performance.now())) return;
    if (m.t === "applied" && m.by === this.client.id) {
      const cb = this.answers.get(m.seq);
      this.answers.delete(m.seq);
      cb?.();
    }
    if (m.t === "rejected" && this.answers.has(m.seq)) {
      const cb = this.answers.get(m.seq);
      this.answers.delete(m.seq);
      cb?.(m.reason);
    } else if (m.t === "rejected") this.onRejected?.(m.reason);
    else if (m.t === "night") this.onNight?.(m);
    else if (m.t === "bite") this.onBite?.(m);
    else if (m.t === "bomb" || m.t === "blast") this.onBomb?.(m);
    else if (m.t === "faint") this.onFaint?.(m);
    else if (m.t === "wake") this.onWake?.(m);
    else if (m.t === "festival") {
      this.festival = m.view;
      this.onFestival?.();
    } else if (m.t === "fline") {
      this.lines.push(m.text);
      this.onFestival?.();
    } else if (m.t === "beds") {
      this.beds = { asleep: m.asleep, waiting: m.waiting };
      this.onBeds?.();
    } else if (m.t === "farm" && this.farm) this.refreshFarm(m.farm);
    else if (this.farm && applyServerMsg(this.farm, m)) this.onChange?.();
  }

  /** Ask the host for a world change; the farm copy changes when its `applied` comes back. */
  sendIntent(intent: Intent): number {
    return this.client.sendIntent(intent);
  }

  /**
   * Send an intent and run `answer` with the host's verdict: undefined when it was applied, the
   * reason when it was refused. The refusal goes to `answer` and not to `onRejected`. Used to
   * open a screen: it shows only once the host has taken the lock (note 108).
   */
  ask(intent: Intent, answer: (reason?: string) => void): void {
    this.answers.set(this.client.sendIntent(intent), answer);
  }

  get localId(): PlayerId {
    return this.client.id;
  }

  /** True once the host is gone. */
  get closed(): boolean {
    return this.client.closed;
  }

  remotes(): RemotePlayer[] {
    return remotesFrom(
      this.client.positions,
      this.client.players.values(),
      this.client.id,
    );
  }

  reportPosition(p: LocalPos, nowMs: number): void {
    if (nowMs - this.lastSent < POS_INTERVAL_MS) return;
    this.lastSent = nowMs;
    this.client.sendPos(p.x, p.y, p.map, p.dir, p.pass);
  }

  /** The guest's copy of the farm from the host's `farm` message, or undefined if unreadable. */
  loadFarm(): GameState | undefined {
    const g = deserialize(this.client.farm);
    if (g && g.players.has(this.client.id)) g.players.localId = this.client.id;
    this.farm = g;
    return g;
  }

  /** A night passed: replace the farm copy in place (the scene keeps its reference). */
  private refreshFarm(text: string): void {
    const g = deserialize(text);
    const cur = this.farm;
    if (!g || !cur) return;
    g.players.localId = this.client.id;
    // The flat fields (money, pack, wardrobe) are accessors over the old player list: point them at the new one,
    // or the records the host sends from here on would not show in them.
    Object.defineProperties(
      cur,
      Object.getOwnPropertyDescriptors(localView(g.players)),
    );
    Object.assign(cur, g);
    this.onChange?.();
  }

  /**
   * Where to start: in the guest's own home by their bed (note 110), else beside their cabin on the farm,
   * else the map's entry (undefined).
   */
  spawnTile(): { map?: string; x: number; y: number } | undefined {
    const at = this.client.start;
    if (at) return { ...at };
    return this.client.home ? cabinSpawnTile(this.client.home) : undefined;
  }

  /**
   * Make the guest's clock follow the host's `day` message. Returns true if the day moved. The
   * guest does not run its own clock: the minutes wait at the morning until the host sends them.
   */
  followDay(clock: { day: number; minutes: number }): boolean {
    const min = this.client.minutes;
    if (this.client.day !== clock.day) {
      clock.day = this.client.day;
      clock.minutes = min ?? DAY_START;
      return true;
    }
    if (min !== undefined && min !== clock.minutes) {
      clock.minutes = min;
      return true;
    }
    return false;
  }

  /** Run `fn` once when the host is gone; at once if it already is. */
  onHostLost(fn: () => void): void {
    let done = false;
    const once = () => {
      if (done) return;
      done = true;
      fn();
    };
    this.client.onClose = once;
    if (this.client.closed) once();
  }

  close(): void {
    this.client.leave();
  }
}

export interface HostSessionDeps {
  /** A fresh pipe for this hosting session. */
  makePipe: () => SocketPipe;
  /** The name shown in the game list. */
  announceName: string;
  hostName?: string;
  port?: number;
  tickHz?: number;
}

/**
 * Host the farm being played: the Room judges the same `GameState` the host walks around in.
 * Cabins are free for now (a multiplayer start): there is no screen to buy one yet.
 */
export async function startHostSession(
  state: GameState,
  deps: HostSessionDeps,
): Promise<HostSession> {
  const map = farmMapOf(state);
  const hosted: { host?: RoomHost; session?: HostSession } = {};
  const world = new GameRoomWorld(state, {
    inside: (id) => isHouseMap(hosted.host?.room.position(id)?.map ?? ""),
    where: (id) => hosted.host?.room.position(id),
    origin: "multiplayer-start",
    cabinArea: { x: 0, y: 0, w: map.width, h: map.height },
    blocked: (x, y) => map.isBlocked(x, y),
    herdAt: (m, id) => {
      const r = hosted.host?.room.herdRow(m, id);
      return r && { x: r[1], y: r[2] };
    },
  });
  const host = await RoomHost.start({
    world,
    onHostMessages: (msgs) => hosted.session?.takeMessages(msgs),
    pipe: deps.makePipe(),
    port: deps.port,
    tickHz: deps.tickHz,
    hostName: deps.hostName,
    announceName: deps.announceName,
  });
  hosted.host = host;
  hosted.session = new HostSession(host, world);
  return hosted.session;
}

export const HOST_LOST_NOTICE = "The host left, so the game ended.";

let lostNotice: string | undefined;

/** Leave a short note for the Title: read once by `takeLostNotice`. */
export function noteHostLost(): void {
  lostNotice = HOST_LOST_NOTICE;
}

/** The note left by `noteHostLost`, once; undefined if none. */
export function takeLostNotice(): string | undefined {
  const n = lostNotice;
  lostNotice = undefined;
  return n;
}

let current: NetSession | undefined;

export function currentSession(): NetSession | undefined {
  return current;
}

/** Make `s` the session, closing any earlier one. */
export function setSession(s: NetSession | undefined): void {
  if (current && current !== s) current.close();
  current = s;
}

/** True when this player is a guest and must not change the world (no intents yet). */
export function isGuest(): boolean {
  return current !== undefined && !current.canAct;
}

/** A player's name for the screens, from whichever side of the session this is. */
export function playerNameOf(
  net: NetSession | undefined,
  id: PlayerId,
): string {
  if (net instanceof HostSession) return net.world.names.get(id) ?? id;
  if (net instanceof GuestSession)
    return net.client.players.get(id)?.name ?? id;
  return id;
}

/**
 * Send a world intent from this player. The host applies it at once and gets the refusal back;
 * a guest gets undefined and the answer arrives later as `applied` or `rejected`.
 */
export function sendWorldIntent(
  net: NetSession,
  intent: Intent,
): string | undefined {
  if (net instanceof HostSession) return net.host.room.hostIntent(intent);
  if (net instanceof GuestSession) net.sendIntent(intent);
  return undefined;
}
