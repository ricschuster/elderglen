import { isFairDry } from "./weather";
import data from "../content/songs.json";
import { dateOf, WEEKDAYS } from "./calendar";
import { eventAtTile } from "./eventrun";
import { festivalToday } from "./festivals";
import { lanternLaunched } from "./lanterns";
import type { Cmd } from "./heartevents";
import type { GameState } from "./save";
import { parseTime } from "./villagers";

/**
 * The songs and fireside tales of ring 1 (note 144 section 4): when each is heard,
 * the scene it is shown as, and what the library shelf keeps of it. A performance
 * is built from where people stand, on tiles named `@x,y`, so no map needs marks.
 * Free of Phaser and the DOM.
 */
export type PieceTrigger =
  | {
      kind: "talk";
      who: string;
      map?: string;
      maps?: string[];
      from?: string;
      until?: string;
      hearts: number;
      /** A piece that must be heard first. */
      after?: string;
      /** The deepest mine floor that must have been reached. */
      floor?: number;
    }
  | {
      kind: "enter";
      map: string;
      from?: string;
      until?: string;
      weekday?: string;
      dry?: boolean;
      festival?: string;
      /** Also played once each year after the player's own lantern launch, at any hour (note 82). */
      launch?: boolean;
      /** Play only within a screen of this tile; the cast gathers round it. */
      near?: [number, number];
    }
  /** Heard by seeing a heart event or a story scene that holds it. */
  | { kind: "seen"; event: string }
  | { kind: "scene"; scene: string };

export interface Piece {
  id: string;
  kind: "song" | "tale";
  title: string;
  by: string;
  trigger: PieceTrigger;
  parts: { who: string; text: string }[];
  /** What the singer says afterwards. */
  after?: { who: string; text: string };
  /** Who stands round for an `enter` piece. */
  cast?: string[];
  /** A verse of a song gathered from several people. */
  verse?: number;
}

export const PIECES = data.pieces as unknown as readonly Piece[];

export const pieceById = (id: string): Piece | undefined =>
  PIECES.find((p) => p.id === id);

export function heard(g: GameState, p: Piece): boolean {
  const t = p.trigger;
  if (t.kind === "seen") return g.heartEvents.seen(t.event);
  if (t.kind === "scene") return g.story.played.includes(t.scene);
  return g.heard?.[g.players.localId]?.includes(p.id) ?? false;
}

/** A heart event, a story scene or a song or tale has been seen today. */
export const sceneSeenToday = (g: GameState): boolean => {
  const { day } = g.day.clock;
  return (
    g.heartEvents.lastDay === day || g.story.day === day || g.sceneDay === day
  );
};

/** Kept with the festivals joined: a festival's piece has been played this year. */
const playedKey = (p: Piece, day: number): string =>
  `${p.id}:${dateOf(day).year}`;

export function markHeard(g: GameState, id: string): void {
  const p = pieceById(id);
  if (!p) return;
  if (p.trigger.kind === "enter" && p.trigger.launch) {
    const key = playedKey(p, g.day.clock.day);
    if (!g.festivalsJoined.includes(key)) g.festivalsJoined.push(key);
  }
  g.sceneDay = g.day.clock.day;
  if (heard(g, p)) return;
  const all = (g.heard ??= {});
  (all[g.players.localId] ??= []).push(id);
}

function inHours(g: GameState, from?: string, until?: string): boolean {
  const now = g.day.clock.minutes;
  if (from && now < parseTime(from)) return false;
  return !until || now <= parseTime(until);
}

/** The piece someone has for the player when talked to on this map now. */
export function talkPiece(
  g: GameState,
  mapId: string,
  who: string,
): Piece | undefined {
  return PIECES.find((p) => {
    const t = p.trigger;
    if (t.kind !== "talk" || t.who !== who || heard(g, p)) return false;
    if (t.map && t.map !== mapId) return false;
    if (t.maps && !t.maps.includes(mapId)) return false;
    if (t.after && !heard(g, pieceById(t.after)!)) return false;
    if (t.floor && g.mines.deepest < t.floor) return false;
    return inHours(g, t.from, t.until) && g.friendship.hearts(who) >= t.hearts;
  });
}

/** How far from `near` a gathering is noticed, in tiles. */
export const NEAR_TILES = 8;

/** The piece owed to the player's own lantern launch: once that evening, heard before or not. */
function launchPiece(g: GameState, mapId: string): Piece | undefined {
  const { day } = g.day.clock;
  if (!lanternLaunched(g)) return undefined;
  return PIECES.find((p) => {
    const t = p.trigger;
    return (
      t.kind === "enter" &&
      t.launch === true &&
      t.map === mapId &&
      festivalToday(day)?.id === t.festival &&
      !g.festivalsJoined.includes(playedKey(p, day))
    );
  });
}

/**
 * The piece that starts by itself where the player now stands. None on a day that
 * has had a scene already, and none while a heart event is due here: the event
 * goes first. A piece held back stays unheard and comes on a later day. The song
 * after a lantern launch belongs to the festival, so an earlier scene does not hold it back.
 */
export function enterPiece(
  g: GameState,
  mapId: string,
  at: { x: number; y: number },
): Piece | undefined {
  const { day, minutes } = g.day.clock;
  const due = { day, weather: g.weather, minute: minutes };
  const launched = launchPiece(g, mapId);
  if (!launched && sceneSeenToday(g)) return undefined;
  if (eventAtTile(g, mapId, at.x, at.y, due)) return undefined;
  if (launched) return launched;
  return PIECES.find((p) => {
    const t = p.trigger;
    if (t.kind !== "enter" || t.map !== mapId || heard(g, p)) return false;
    const weekday = WEEKDAYS[(dateOf(day).dayOfSeason - 1) % WEEKDAYS.length];
    if (t.weekday && weekday !== t.weekday) return false;
    if (t.dry && !isFairDry(g.weather)) return false;
    if (t.festival && festivalToday(day)?.id !== t.festival) return false;
    if (t.near) {
      const d = Math.max(
        Math.abs(at.x - t.near[0]),
        Math.abs(at.y - t.near[1]),
      );
      if (d > NEAR_TILES) return false;
    }
    return inHours(g, t.from, t.until);
  });
}

type Spot = { x: number; y: number };

/** Which way someone looks who is not listening. */
export type Side = "up" | "down" | "left" | "right";

/** Who is where when a piece starts, and which tiles can be stood on. */
export interface Room {
  player: Spot;
  present: readonly ({ id: string; look?: Side } & Spot)[];
  open: (x: number, y: number) => boolean;
}

/** The most bystanders who turn to listen. */
export const LISTENERS = 6;
/** A talk box holds about this many characters. */
export const BOX_CHARS = 200;

/** A tale's paragraph in box-sized runs of whole sentences. */
export function boxes(text: string): string[] {
  if (text.length <= BOX_CHARS) return [text];
  const out: string[] = [];
  for (const s of text.match(/[^.!?]+[.!?]+["']?\s*|[^.!?]+$/g) ?? [text]) {
    const last = out[out.length - 1];
    if (last !== undefined && last.length + s.trimEnd().length <= BOX_CHARS)
      out[out.length - 1] = last + s;
    else out.push(s);
  }
  return out.map((s) => s.trim());
}

/**
 * Open tiles round a spot, nearest first, none of them taken and, where it can be
 * helped, none straight above or below somebody: a person is two tiles tall.
 */
function around(room: Room, c: Spot, taken: Set<string>): Spot | undefined {
  const free = (x: number, y: number, clear: boolean): boolean =>
    !taken.has(`${x},${y}`) &&
    room.open(x, y) &&
    !(clear && (taken.has(`${x},${y - 1}`) || taken.has(`${x},${y + 1}`)));
  for (const clear of [true, false])
    for (let r = 1; r <= 5; r++)
      for (const dy of [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5])
        for (const dx of [-2, 2, -1, 1, -3, 3, 0, -4, 4, -5, 5]) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
          if (free(c.x + dx, c.y + dy, clear))
            return { x: c.x + dx, y: c.y + dy };
        }
  return undefined;
}

/**
 * The performance as scene commands: everyone turns to whoever has the words, who
 * sways on each verse, or moves a hand at each turn of a tale.
 */
export function stagePiece(
  p: Piece,
  room: Room,
): { lines: Record<string, string>; scene: Cmd[] } {
  const taken = new Set([`${room.player.x},${room.player.y}`]);
  const at = new Map<string, Spot>([["player", room.player]]);
  const put = (id: string, s: Spot): void => {
    at.set(id, s);
    taken.add(`${s.x},${s.y}`);
  };
  const needed = [
    ...new Set([...p.parts.map((q) => q.who), ...(p.cast ?? [])]),
  ].filter((id) => id !== "player");
  const near =
    p.trigger.kind === "enter" && p.trigger.near
      ? { x: p.trigger.near[0], y: p.trigger.near[1] }
      : room.player;
  for (const id of needed) {
    const here = room.present.find((v) => v.id === id);
    const s =
      here && !taken.has(`${here.x},${here.y}`)
        ? { x: here.x, y: here.y }
        : around(room, near, taken);
    if (s) put(id, s);
  }
  const lead = p.parts[0]!.who;
  const centre = at.get(lead) ?? room.player;
  const listeners = room.present
    .filter((v) => !at.has(v.id) && !taken.has(`${v.x},${v.y}`))
    .filter((v) => Math.abs(v.x - centre.x) + Math.abs(v.y - centre.y) <= 8)
    .slice(0, LISTENERS);
  for (const v of listeners) put(v.id, { x: v.x, y: v.y });

  // At a festival everyone else stays too, busy as they were, but for whoever stands right
  // before or behind one of the cast and would cover them or be covered.
  const others =
    p.trigger.kind === "enter" && p.trigger.festival
      ? room.present.filter(
          (v) =>
            !at.has(v.id) &&
            [-1, 0, 1].every((dy) => !taken.has(`${v.x},${v.y + dy}`)),
        )
      : [];

  const scene: Cmd[] = [{ cmd: "fade", to: "black" }];
  for (const [who, s] of [
    ...at,
    ...others.map((v): [string, Spot] => [v.id, v]),
  ])
    scene.push({ cmd: "place", who, mark: `@${s.x},${s.y}` });
  for (const v of others)
    scene.push({ cmd: "face", who: v.id, toward: v.look ?? "down" });
  for (const who of at.keys())
    if (who !== lead) scene.push({ cmd: "face", who, toward: lead });
  scene.push(
    { cmd: "face", who: lead, toward: "player" },
    { cmd: "pan", to: lead, ms: 1 },
    { cmd: "fade", to: "clear" },
  );
  const lines: Record<string, string> = {};
  let n = 0;
  const say = (who: string, text: string): void => {
    const id = `${p.id}.${n++}`;
    lines[id] = text.replaceAll("_", "");
    scene.push({ cmd: "say", who, line: id });
  };
  let turn = 0;
  for (const part of p.parts)
    for (const text of p.kind === "tale" ? boxes(part.text) : [part.text]) {
      if (p.kind === "song")
        scene.push(
          { cmd: "lift", who: part.who, by: 3, ms: 220 },
          { cmd: "lift", who: part.who, by: 0, ms: 220 },
        );
      else if (turn % 2 === 1)
        scene.push({ cmd: "pose", who: part.who, pose: "bow" });
      turn++;
      say(part.who, text);
    }
  if (p.after) say(p.after.who, p.after.text);
  scene.push({ cmd: "end" });
  return { lines, scene };
}

/** A row of the shelf: a song or tale heard, a gathered song with its gaps. */
export interface Shelved {
  id: string;
  title: string;
  byline: string;
  text: string;
}

export function shelvedPieces(g: GameState): Shelved[] {
  const out: Shelved[] = [];
  for (const p of PIECES) {
    if (out.some((s) => s.title === p.title)) continue;
    const verses = PIECES.filter((q) => q.title === p.title);
    if (!verses.some((q) => heard(g, q))) continue;
    out.push({
      id: p.id,
      title: p.title,
      byline: verses.length > 1 ? "A song, from those who have a verse" : p.by,
      text: verses
        .map((q) =>
          heard(g, q) ? q.parts.map((x) => x.text).join("\n\n") : ". . .",
        )
        .join("\n\n"),
    });
  }
  return out;
}
