// One session's share of the herd sync (note 140 A4e), the same for a host and a guest: who runs the herd
// of a map, sending its rows (about every 200 ms), the latest rows from the runner, and asks for animals.
// Phaser-free. Never saved, never part of the world: the Room only relays it.
import {
  HerdBuffer,
  pickRunner,
  type HerdAsk,
  type HerdRow,
} from "../core/herd-sync";
import type { PlayerId } from "../core/players";
import type { ServerMsg } from "../core/protocol";

/** How often the runner sends its rows, in ms (about 5 Hz). */
export const HERD_INTERVAL_MS = 200;

/** What a session gives its link: who is here, and how to send. */
export interface HerdTransport {
  localId(): PlayerId;
  /** The other connected players and the map each stands on. */
  others(): { id: PlayerId; map: string }[];
  sendRows(map: string, rows: HerdRow[], hand: boolean): void;
  sendAsk(map: string, ask: HerdAsk): void;
}

export class HerdLink {
  private readonly buffers = new Map<string, HerdBuffer>();
  private asks: { map: string; from: PlayerId; ask: HerdAsk }[] = [];
  private lastSent = -Infinity;

  constructor(private readonly t: HerdTransport) {}

  /** The player who runs the herd of `map`, this player standing on it. */
  runner(map: string): PlayerId {
    const me = this.t.localId();
    return pickRunner(map, [{ id: me, map }, ...this.t.others()]) ?? me;
  }

  /** True when this player runs the herd of `map` (they stand on it). Drops rows of other maps and of an empty one. */
  isRunner(map: string): boolean {
    const mine = this.runner(map) === this.t.localId();
    if (!this.t.others().some((o) => o.map === map)) this.buffers.delete(map);
    for (const m of [...this.buffers.keys()])
      if (m !== map) this.buffers.delete(m);
    return mine;
  }

  /** Forget the rows of `map`: the runner has no use for another's (it starts from its own actors). */
  drop(map: string): void {
    this.buffers.delete(map);
  }

  /** How many other players stand on `map`. */
  othersOn(map: string): number {
    return this.t.others().filter((o) => o.map === map).length;
  }

  /** Send the rows (throttled to one set per interval unless `hand`: the last rows of a replaced runner). */
  send(map: string, rows: HerdRow[], nowMs: number, hand = false): void {
    if (!hand && nowMs - this.lastSent < HERD_INTERVAL_MS) return;
    this.lastSent = nowMs;
    this.t.sendRows(map, rows, hand);
  }

  /** A server message that is the herd's: true when it was taken. */
  receive(m: ServerMsg, nowMs: number): boolean {
    if (m.t === "herd") {
      let b = this.buffers.get(m.map);
      if (!b) this.buffers.set(m.map, (b = new HerdBuffer()));
      b.observe(m.rows, nowMs);
      return true;
    }
    if (m.t === "herdask") {
      this.asks.push({ map: m.map, from: m.from, ask: m.ask });
      if (this.asks.length > 64) this.asks.shift();
      return true;
    }
    return false;
  }

  /** True once rows for `map` have come from its runner. */
  hasRows(map: string): boolean {
    return !!this.buffers.get(map) && !this.buffers.get(map)!.empty;
  }

  /** The rows to draw now, blended a little in the past; undefined when none have come. */
  sample(map: string, nowMs: number): HerdRow[] | undefined {
    const b = this.buffers.get(map);
    return b && !b.empty ? b.sample(nowMs) : undefined;
  }

  /** The newest rows as they came (where each animal is heading); empty when none have come. */
  latest(map: string): HerdRow[] {
    return this.buffers.get(map)?.latest() ?? [];
  }

  /** Ask the runner of `map` about an animal. */
  ask(map: string, ask: HerdAsk): void {
    this.t.sendAsk(map, ask);
  }

  /** The asks that came for the herd of `map`, once. */
  takeAsks(map: string): HerdAsk[] {
    const mine = this.asks.filter((a) => a.map === map).map((a) => a.ask);
    this.asks = this.asks.filter((a) => a.map !== map);
    return mine;
  }
}
