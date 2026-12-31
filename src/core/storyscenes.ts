import { isFairDry } from "./weather";
import arrivalData from "../content/story-scenes/arrival.json";
import endingData from "../content/story-scenes/ending.json";
import guideData from "../content/story-scenes/guides.json";
import hallData from "../content/story-scenes/hall.json";
import { BRIDGE_MAP } from "./bridge";
import { HALL_ROOMS, LAST_ROOM } from "./bundles";
import { giveElfLetter, giveMark, type TrailState } from "./ending";
import { festivalToday } from "./festivals";
import { validateScene, type Cmd, type HeartEvent } from "./heartevents";
import { isFarmMap } from "./farmtypes";
import { dueGuide, finishGuide, GUIDE_FLAGS, type GuidesState } from "./guides";
import type { GameState } from "./save";
import { parseTime } from "./villagers";
import { SUMMIT_SCENE } from "./summit";
import { stageLongTable, SUMMIT_ID } from "./summitscene";
import {
  markHeard,
  pieceById,
  stagePiece,
  type Piece,
  type Room,
} from "./songs";

/**
 * Story scenes (`docs/design/144_ring1_lore.md`, section 6): the heart event
 * engine started by story state in place of friendship. World state, free of
 * Phaser and the DOM. The hall's six room scenes are the first set; a later one
 * (the bridge) adds a data file and a trigger here.
 */
export interface StoryScene {
  id: string;
  /** The hall room whose completion owes the scene; none for the ending's. */
  room?: string;
  /** The map it plays on; its marks and paths are in that map's stage layer. */
  map: string;
  /** The line the replay-free skip and tests can name the scene by. */
  title: string;
  scene: Cmd[];
  /** Signature hats worn from the start, villager id to colour. */
  hats?: Record<string, string>;
}

interface StoryFile {
  lines: Record<string, string>;
  scenes: StoryScene[];
}

const files: StoryFile[] = [
  hallData as unknown as StoryFile,
  endingData as unknown as StoryFile,
  arrivalData as unknown as StoryFile,
  guideData as unknown as StoryFile,
];

export const STORY_LINES: Record<string, string> = Object.assign(
  {},
  ...files.map((f) => f.lines),
);
export const STORY_SCENES: readonly StoryScene[] = files.flatMap(
  (f) => f.scenes,
);

/** The song or tale staged last (`core/songs.ts`): its scene is built where people stand. */
let staged: StoryScene | undefined;

export function stageSong(p: Piece, mapId: string, room: Room): string {
  const { lines, scene } = stagePiece(p, room);
  return stage({ id: p.id, map: mapId, title: p.title, scene }, lines);
}

/** The summit's scene at the hall (note 39). */
export function stageSummit(): string {
  const { lines, hats, scene } = stageLongTable();
  const title = SUMMIT_SCENE.sceneTitle;
  return stage({ id: SUMMIT_ID, map: "hall", title, hats, scene }, lines);
}

function stage(s: StoryScene, lines: Record<string, string>): string {
  Object.assign(STORY_LINES, lines);
  staged = s;
  return s.id;
}

export const storySceneById = (id: string): StoryScene | undefined =>
  STORY_SCENES.find((s) => s.id === id) ??
  (staged?.id === id ? staged : undefined);

const sceneOfRoom = (room: string): StoryScene | undefined =>
  STORY_SCENES.find((s) => s.room === room);

/** A story scene in the shape the runner takes. It gives nothing and is never replayed. */
export const asEvent = (s: StoryScene): HeartEvent => ({
  id: s.id,
  villager: "",
  place: "",
  hearts: 0,
  scene: s.scene,
});

// ---- State -----------------------------------------------------------------

export interface StoryState {
  /** Scene ids seen (saved as `storyScenesPlayed`). */
  played: string[];
  /** Finished hall rooms and the day each was finished, in the order finished. */
  rooms: Record<string, number>;
  /** The day the last story scene played, for the one a day rule. */
  day: number;
  /** The day the Last Seat scene played; the bridge scene waits for a later one. */
  lastSeatDay?: number;
  /** The day of the bridge scene; the visit on the farm waits for the morning after. */
  bridgeDay?: number;
  /** A new farmer's welcome is still to come (note 148): set by the new game screen, gone once played. */
  arrival?: true;
  /** The guides still call on this farm (`core/guides.ts`): set by the new game screen only. */
  guides?: GuidesState;
  /** Aldreth's note trail by player (`core/ending.ts`). */
  trail: Record<string, TrailState>;
}

export const newStory = (): StoryState => ({
  played: [],
  rooms: {},
  day: 0,
  trail: {},
});

export const BRIDGE_SCENE = "bridge-scene";
export const VISIT_SCENE = "stage-3-visit";
/** Cuthbert at the farm on the first morning (note 148). */
export const ARRIVAL_SCENE = "arrival";

/**
 * The ending's scenes: the bridge on the first dry, sunny, ordinary day after the
 * Last Seat's scene, at any hour, on entering the village; then Aldreth on the farm
 * from the next morning.
 */
export function dueEndingScene(
  g: GameState,
  mapId: string,
): StoryScene | undefined {
  const { day } = g.day.clock;
  if (mapId === BRIDGE_MAP) {
    if (!scenePlayed(g, LAST_SEAT_SCENE) || scenePlayed(g, BRIDGE_SCENE))
      return undefined;
    if (day <= (g.story.lastSeatDay ?? 0)) return undefined;
    if (!isFairDry(g.weather) || festivalToday(day)) return undefined;
    return storySceneById(BRIDGE_SCENE);
  }
  if (!isFarmMap(mapId) || !scenePlayed(g, BRIDGE_SCENE)) return undefined;
  if (scenePlayed(g, VISIT_SCENE) || day <= (g.story.bridgeDay ?? 0))
    return undefined;
  return storySceneById(VISIT_SCENE);
}

export const scenePlayed = (g: Pick<GameState, "story">, id: string): boolean =>
  g.story.played.includes(id);

/**
 * Note the day a room was finished; true when one was new. Cheap, and safe to call
 * every frame.
 */
export function noteRooms(g: GameState, day = g.day.clock.day): boolean {
  let news = false;
  for (const room of HALL_ROOMS)
    if (g.story.rooms[room.id] === undefined && g.hall.roomComplete(room.id)) {
      g.story.rooms[room.id] = day;
      news = true;
    }
  return news;
}

/** Count the finished rooms' scenes as seen, but for the ones named. */
export function markFinishedPlayed(g: GameState, but: string[] = []): void {
  for (const room of HALL_ROOMS) {
    const s = sceneOfRoom(room.id);
    if (!s || !g.hall.roomComplete(room.id)) continue;
    if (!but.includes(s.id) && !scenePlayed(g, s.id)) g.story.played.push(s.id);
  }
}

/**
 * A save from before story scenes: the rooms finished then are old news, so their
 * scenes count as seen. The Last Seat is the exception, since the bridge scene it
 * leads to has not been seen: it plays on the next hall visit.
 */
export function seedOldSave(g: GameState): void {
  noteRooms(g, 0);
  const last = sceneOfRoom(LAST_ROOM);
  markFinishedPlayed(g, last ? [last.id] : []);
}

export const HALL_SCENE_FROM = parseTime("9:00");
export const HALL_SCENE_UNTIL = parseTime("20:00");

export const LAST_SEAT_SCENE = "hall-scene-last-seat";
/** The registry key set while this visit to a map has had its story scene. */
export const STORY_VISIT = "story-visit";

/** The other rooms' scenes still to play, in the order their rooms were finished. */
function waiting(g: GameState): { scene: StoryScene; on: number }[] {
  const out: { scene: StoryScene; on: number }[] = [];
  for (const [room, on] of Object.entries(g.story.rooms)) {
    const scene = sceneOfRoom(room);
    if (scene && room !== LAST_ROOM && !scenePlayed(g, scene.id))
      out.push({ scene, on });
  }
  return out;
}

/**
 * The Last Seat's scene, owed once its last good is handed in and every other room's
 * scene has played: it always plays last (note 144).
 */
export function lastSeatDue(g: GameState): StoryScene | undefined {
  const s = sceneOfRoom(LAST_ROOM);
  return s &&
    g.hall.roomComplete(LAST_ROOM) &&
    !scenePlayed(g, s.id) &&
    waiting(g).length === 0
    ? s
    : undefined;
}

/**
 * The scene that starts now for someone on `mapId`. Room scenes play from 9:00 to
 * 20:00 in the order the rooms were finished, on a day after the room's, one a day.
 * Once The Last Seat room is open the days fall away and each visit to the hall plays
 * the next (`visitUsed`: this visit has had one, or has just finished a room). The
 * Last Seat comes after them all, at any hour. A new farmer's welcome goes before all,
 * and the guides' visits (`core/guides.ts`) after all. `near`: the player stands where a
 * scene on this map begins, which only the guides ask.
 */
export function dueStoryScene(
  g: GameState,
  mapId: string,
  visitUsed = false,
  near = true,
): StoryScene | undefined {
  if (g.story.arrival)
    return isFarmMap(mapId) ? storySceneById(ARRIVAL_SCENE) : undefined;
  const story = dueOldStory(g, mapId, visitUsed);
  if (story || visitUsed || !near || storyOwed(g)) return story;
  const { day } = g.day.clock;
  const seen =
    g.story.day === day || g.sceneDay === day || g.heartEvents.lastDay === day;
  const guide = dueGuide(g, mapId, seen);
  return guide ? storySceneById(guide) : undefined;
}

/** A scene of the hall, the bridge or Aldreth's visit could play today or waits for its weather. */
const storyOwed = (g: GameState): boolean =>
  lastSeatDue(g) !== undefined ||
  waiting(g).some((w) => w.on < g.day.clock.day) ||
  (scenePlayed(g, LAST_SEAT_SCENE) && !scenePlayed(g, VISIT_SCENE));

/** The scene the hall, the bridge or Aldreth's visit owes here now. */
function dueOldStory(
  g: GameState,
  mapId: string,
  visitUsed: boolean,
): StoryScene | undefined {
  const ending = dueEndingScene(g, mapId);
  if (ending) return ending;
  const open = g.hall.roomOpen(LAST_ROOM);
  if (open && visitUsed) return undefined;
  const last = lastSeatDue(g);
  if (last) return last.map === mapId ? last : undefined;
  const { day, minutes } = g.day.clock;
  if (!open && g.story.day === day) return undefined;
  if (minutes < HALL_SCENE_FROM || minutes >= HALL_SCENE_UNTIL)
    return undefined;
  const next = waiting(g).find((w) => open || w.on < day)?.scene;
  return next?.map === mapId ? next : undefined;
}

/** The end of a story scene, watched or skipped. Returns words for a gift that had no room in the pack. */
export function finishStory(g: GameState, id: string): string | undefined {
  // A song or tale is only heard: it takes none of the day's one story scene.
  if (pieceById(id)) {
    markHeard(g, id);
    return undefined;
  }
  if (id === SUMMIT_ID) {
    g.sceneDay = g.day.clock.day;
    g.summit.finish();
    return undefined;
  }
  if (scenePlayed(g, id)) return undefined;
  g.story.played.push(id);
  // Each gives what it gives, watched or skipped.
  if (id === BRIDGE_SCENE) {
    g.story.bridgeDay = g.day.clock.day;
    giveElfLetter(g);
  }
  if (id === VISIT_SCENE) giveMark(g);
  // The welcome is not the day's one scene.
  if (id === ARRIVAL_SCENE) {
    delete g.story.arrival;
    return undefined;
  }
  const words = finishGuide(g, id);
  g.story.day = g.day.clock.day;
  if (id === LAST_SEAT_SCENE) g.story.lastSeatDay = g.day.clock.day;
  return words;
}

// ---- The doorstop -----------------------------------------------------------

/** The old wedge of stone beside the hall door, gone once Marl takes it. */
export const DOORSTOP = {
  map: "hall",
  x: 26,
  y: 32,
  name: "Doorstop",
  text: "A wedge of gray stone. It holds the door.",
} as const;

export const doorstopThere = (g: GameState): boolean =>
  !scenePlayed(g, LAST_SEAT_SCENE);

export const doorstopAt = (
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): boolean =>
  mapId === DOORSTOP.map &&
  x === DOORSTOP.x &&
  y === DOORSTOP.y &&
  doorstopThere(g);

// ---- Validator --------------------------------------------------------------

/** Problems in the story data: the scene rules of note 62, and props used before they stand. */
export function validateStory(
  defs: readonly StoryScene[] = STORY_SCENES,
): string[] {
  const out: string[] = [];
  const ids = new Set<string>();
  for (const s of defs) {
    const at = (m: string): void => void out.push(`${s.id}: ${m}`);
    if (ids.has(s.id)) at("duplicate id");
    ids.add(s.id);
    if (s.room && !HALL_ROOMS.some((r) => r.id === s.room))
      at(`unknown room ${s.room}`);
    for (const m of validateScene(s.scene, "", (f) => f in GUIDE_FLAGS, {
      lines: STORY_LINES,
    }))
      at(m);
    // The doorstop stands on the stage from the start.
    const props = new Set(["doorstop"]);
    const check = (c: Cmd): void => {
      if (c.cmd === "together") c.cmds.forEach(check);
      else if (c.cmd === "put") props.add(c.prop);
      else if (
        (c.cmd === "move" ||
          c.cmd === "carry" ||
          c.cmd === "remove" ||
          c.cmd === "anim") &&
        !props.has(c.prop)
      )
        at(`prop "${c.prop}" used before it is put`);
    };
    s.scene.forEach(check);
  }
  return out;
}
