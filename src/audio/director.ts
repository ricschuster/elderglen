/**
 * The audio director: one timer that reads which scenes are running and what the farm scene reports,
 * and keeps the music, the ambient layers and the menu open and close sounds right. This is why most
 * scenes need no audio code (note 107). The choices themselves are pure rules in `src/core/audio.ts`.
 */
import type Phaser from "phaser";
import {
  chooseAmbient,
  chooseMusic,
  festivalForAudio,
  pulseCues,
  type AudioInfo,
  type WorldPulse,
} from "../core/audio";
import { dateOf } from "../core/calendar";
import type { Weather } from "../core/weather";
import { audio } from "./engine";

/** What the farm scene tells the director about the world, read each tick. */
export interface FarmProbe {
  day: number;
  minutes: number;
  weather: Weather;
  mapId: string;
  floor?: number;
  /** Items lying on the ground here, and machines with a finished batch. */
  ground?: number;
  machinesDone?: number;
}

let probe: (() => FarmProbe) | undefined;

/** The farm scene calls this on create and clears it on shutdown. */
export function setFarmProbe(p: (() => FarmProbe) | undefined): void {
  probe = p;
}

/** Scenes whose arrival or departure is not a "menu" and so makes no open or close sound. */
const QUIET_SCENES = new Set([
  "farm",
  "title",
  "slots",
  "options",
  "lobby",
  "creator",
  "intro",
  "name",
  "heart-event",
  "wedding",
  "fishing",
  "end",
  "report",
  "bed",
  "shipping",
  "debug",
  // The lantern box opens with its own lever (`lantern.lever`), not the menu sound.
  "lantern-box",
  "cart-box",
]);

/** Scenes that may show while no farm exists (the title flow). */
const TITLE_FLOW = new Set([
  "title",
  "slots",
  "saves",
  "options",
  "lobby",
  "creator",
  "intro",
  "name",
]);

/** Scenes whose music overrides the farm's even while the farm is alive. */
const STORY_SCENES = new Set([
  "heart-event",
  "wedding",
  "fishing",
  "end",
  "lantern-box",
  "cart-box",
]);

/** Work out the audio situation from the running scene keys and the farm probe. Pure given its inputs. */
export function situation(
  active: string[],
  farmAlive: boolean,
  read: FarmProbe | undefined,
): AudioInfo | undefined {
  let scene = active.find((k) => STORY_SCENES.has(k));
  if (!scene && !farmAlive) scene = active.find((k) => TITLE_FLOW.has(k));
  if (!scene && farmAlive) scene = "farm";
  if (!scene) return undefined;
  const w = read;
  if (!w)
    return {
      scene,
      season: "spring",
      minutes: 12 * 60,
      weather: "sunny",
      mapId: "farm",
    };
  return {
    scene,
    season: dateOf(w.day).season,
    minutes: w.minutes,
    weather: w.weather,
    mapId: w.mapId,
    floor: w.floor,
    festival: festivalForAudio(w.day, w.mapId, w.minutes),
  };
}

let prevOverlays = new Set<string>();
/** When the line was last in the water. Each cast is a round of its own, and the tune runs on between two (note 168). */
let lastFished = -Infinity;
const FISHING_TUNE_MS = 12000;
let prevPulse: WorldPulse | undefined;

function tick(game: Phaser.Game): void {
  const manager = game.scene;
  const active = manager.getScenes(true).map((s) => s.scene.key);
  // A game box keeps its tune while a menu over it has it paused.
  for (const box of ["lantern-box", "cart-box"])
    if (manager.isPaused(box)) active.push(box);
  const farm = manager.getScene("farm");
  const now = performance.now();
  if (active.includes("fishing")) lastFished = now;
  else if (now - lastFished < FISHING_TUNE_MS && active.join() === "farm")
    active.push("fishing");
  const farmAlive =
    !!farm &&
    (manager.isActive("farm") ||
      manager.isPaused("farm") ||
      manager.isSleeping("farm"));
  let read: FarmProbe | undefined;
  try {
    read = farmAlive ? probe?.() : undefined;
  } catch {
    read = undefined;
  }
  const info = situation(active, farmAlive, read);
  if (info) {
    const id = chooseMusic(info);
    audio.setMusic(id, id === "bundle" || info.scene !== "farm");
    audio.setAmbient(chooseAmbient(info));
  }
  const pulse: WorldPulse | undefined = read && {
    day: read.day,
    mapId: read.mapId,
    minutes: read.minutes,
    ground: read.ground ?? 0,
    machinesDone: read.machinesDone ?? 0,
  };
  // Only while the farm is in front: a chime behind a menu would be heard without its cause.
  if (pulse && active.includes("farm"))
    for (const id of pulseCues(prevPulse, pulse)) audio.sfx(id);
  prevPulse = pulse;
  const overlays = new Set(active.filter((k) => !QUIET_SCENES.has(k)));
  for (const k of overlays) if (!prevOverlays.has(k)) audio.sfx("ui.open");
  for (const k of prevOverlays) if (!overlays.has(k)) audio.sfx("ui.close");
  prevOverlays = overlays;
}

/**
 * Start the director for a game. Returns a function that stops it. It runs on the game's own frames: the browser holds
 * timers back behind slow drawing, and then a menu opened and closed without its sounds (note 148).
 */
export function startDirector(game: Phaser.Game, everyMs = 250): () => void {
  let last = -Infinity;
  const step = (): void => {
    const now = performance.now();
    if (now - last < everyMs) return;
    last = now;
    try {
      tick(game);
    } catch (e) {
      audio.errors.push(`director: ${String(e)}`);
    }
  };
  game.events.on("poststep", step);
  return () => void game.events.off("poststep", step);
}
