import hallData from "../content/story-scenes/hall.json";
import { HALL_ROOMS, LAST_ROOM } from "./bundles";
import { validateScene, type Cmd, type HeartEvent } from "./heartevents";
import type { GameState } from "./save";
import { parseTime } from "./villagers";

/**
 * Story scenes (`docs/design/144_ring1_lore.md`, section 6): the heart event
 * engine started by story state in place of friendship. World state, free of
 * Phaser and the DOM. The hall's six room scenes are the first set; a later one
 * (the bridge) adds a data file and a trigger here.
 */
export interface StoryScene {
  id: string;
  /** The hall room whose completion owes the scene. */
  room: string;
  /** The map it plays on; its marks and paths are in that map's stage layer. */
  map: string;
  /** The line the replay-free skip and tests can name the scene by. */
  title: string;
  scene: Cmd[];
}

interface StoryFile {
  lines: Record<string, string>;
  scenes: StoryScene[];
}

const files: StoryFile[] = [hallData as unknown as StoryFile];

export const STORY_LINES: Record<string, string> = Object.assign(
  {},
  ...files.map((f) => f.lines),
);
export const STORY_SCENES: readonly StoryScene[] = files.flatMap(
  (f) => f.scenes,
);

export const storySceneById = (id: string): StoryScene | undefined =>
  STORY_SCENES.find((s) => s.id === id);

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
  /** The day the last room scene played, for the one a day rule. */
  day: number;
}

export const newStory = (): StoryState => ({ played: [], rooms: {}, day: 0 });

export const scenePlayed = (g: GameState, id: string): boolean =>
  g.story.played.includes(id);

/** Note the day a room was finished. Cheap, and safe to call every frame. */
export function noteRooms(g: GameState, day = g.day.clock.day): void {
  for (const room of HALL_ROOMS)
    if (g.story.rooms[room.id] === undefined && g.hall.roomComplete(room.id))
      g.story.rooms[room.id] = day;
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

/** The Last Seat's scene, owed from the moment its last good is handed in. */
export function lastSeatDue(g: GameState): StoryScene | undefined {
  const s = sceneOfRoom(LAST_ROOM);
  return s && g.hall.roomComplete(LAST_ROOM) && !scenePlayed(g, s.id)
    ? s
    : undefined;
}

/**
 * The scene that starts now for someone on `mapId`: the Last Seat at once, else
 * on a day after the room's, from 9:00 to 20:00, one a day, in the order the
 * rooms were finished.
 */
export function dueStoryScene(
  g: GameState,
  mapId: string,
): StoryScene | undefined {
  const last = lastSeatDue(g);
  if (last) return last.map === mapId ? last : undefined;
  const { day, minutes } = g.day.clock;
  if (g.story.day === day) return undefined;
  if (minutes < HALL_SCENE_FROM || minutes >= HALL_SCENE_UNTIL)
    return undefined;
  for (const [room, on] of Object.entries(g.story.rooms)) {
    const s = sceneOfRoom(room);
    if (s && on < day && !scenePlayed(g, s.id))
      return s.map === mapId ? s : undefined;
  }
  return undefined;
}

/** The end of a story scene, watched or skipped. */
export function finishStory(g: GameState, id: string): void {
  if (!scenePlayed(g, id)) g.story.played.push(id);
  g.story.day = g.day.clock.day;
}

// ---- The doorstop -----------------------------------------------------------

/** The old wedge of stone beside the hall door, gone once Marl takes it. */
export const DOORSTOP = {
  map: "hall",
  x: 26,
  y: 32,
  name: "Doorstop",
  text: "A wedge of grey stone. It holds the door.",
} as const;

export const doorstopThere = (g: GameState): boolean =>
  !scenePlayed(g, "hall-scene-last-seat");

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
    if (!HALL_ROOMS.some((r) => r.id === s.room)) at(`unknown room ${s.room}`);
    for (const m of validateScene(s.scene, "", () => false, {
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
