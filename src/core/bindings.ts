/**
 * Desktop key bindings and the settings record (note 45). Free of Phaser and
 * the DOM. Keys are stored as `KeyboardEvent.code` values (`KeyW`, not `w`), so
 * they hold across keyboard layouts.
 */

import {
  clampPercent,
  DEFAULT_PERCENT,
  UI_MAX,
  UI_MIN,
  ZOOM_MAX,
  ZOOM_MIN,
} from "./view";
import { DEFAULT_SCHEME, migrateScheme, type SchemeId } from "./controlschemes";
import { clampVolume, DEFAULT_AUDIO, type AudioSettings } from "./audio";
import { isObject } from "./guards";

export type Profile = "desktop" | "touch";
export type TouchScheme = SchemeId;

export const PROFILES: readonly Profile[] = ["desktop", "touch"];

export interface ActionInfo {
  id: string;
  label: string;
  /** The Stardew default, or ours where Stardew has no key. */
  key: string;
}

const SLOT_CODES = [
  "Digit1",
  "Digit2",
  "Digit3",
  "Digit4",
  "Digit5",
  "Digit6",
  "Digit7",
  "Digit8",
  "Digit9",
  "Digit0",
  "Minus",
  "Equal",
];

/** Every rebindable action, in the order the options screen lists them. */
export const ACTIONS: readonly ActionInfo[] = [
  { id: "moveUp", label: "Move up", key: "KeyW" },
  { id: "moveLeft", label: "Move left", key: "KeyA" },
  { id: "moveDown", label: "Move down", key: "KeyS" },
  { id: "moveRight", label: "Move right", key: "KeyD" },
  { id: "use", label: "Use the held tool", key: "KeyC" },
  { id: "action", label: "Action", key: "KeyX" },
  { id: "menu", label: "Open the menu", key: "KeyE" },
  { id: "nextRow", label: "Next pack row (Shift: back)", key: "Tab" },
  ...SLOT_CODES.map((key, i) => ({
    id: `slot${i + 1}`,
    label: `Toolbar slot ${i + 1}`,
    key,
  })),
  { id: "rotate", label: "Turn the held furniture", key: "KeyQ" },
  { id: "eat", label: "Eat the held food", key: "KeyF" },
  { id: "skills", label: "Skills", key: "KeyK" },
  { id: "craft", label: "Crafting", key: "KeyR" },
  // The id stays "hats" so a saved binding still works; it opens the Pack, where clothes are worn (note 169).
  { id: "hats", label: "Clothes (the Pack)", key: "KeyH" },
  { id: "journal", label: "Journal", key: "KeyJ" },
  { id: "map", label: "Map", key: "KeyM" },
  { id: "endDay", label: "End the day", key: "KeyZ" },
  { id: "hints", label: "The card of controls", key: "KeyG" },
];

export type ActionId = string;
/** Action id to key code. */
export type Bindings = Record<ActionId, string>;

/**
 * Keys that cannot be bound: menu navigation, the arrow keys (a fixed extra way
 * to move) and the browser's own function keys.
 */
export function isReserved(code: string): boolean {
  return (
    code === "Escape" ||
    code === "Enter" ||
    code === "NumpadEnter" ||
    code.startsWith("Arrow") ||
    /^F\d{1,2}$/.test(code)
  );
}

/** A short name for a key code, for hints and the options screen. */
export function keyLabel(code: string): string {
  if (/^Key[A-Z]$/.test(code)) return code.slice(3);
  if (/^Digit\d$/.test(code)) return code.slice(5);
  const names: Record<string, string> = {
    Minus: "-",
    Equal: "=",
    ShiftLeft: "Left Shift",
    ShiftRight: "Right Shift",
    ControlLeft: "Left Ctrl",
    ControlRight: "Right Ctrl",
    AltLeft: "Left Alt",
    AltRight: "Right Alt",
    Backquote: "`",
    Backspace: "Backspace",
    Space: "Space",
  };
  return names[code] ?? code;
}

export function defaultBindings(): Bindings {
  return Object.fromEntries(ACTIONS.map((a) => [a.id, a.key]));
}

export type RebindResult =
  | { kind: "ok"; bindings: Bindings }
  | { kind: "reserved" }
  | { kind: "unknown" }
  /** The key is bound to another action. Call `swapBinding` to take it. */
  | { kind: "conflict"; with: ActionId };

/** Bind `code` to `action`. A key already in use is reported, not taken. */
export function rebind(
  bindings: Bindings,
  action: ActionId,
  code: string,
): RebindResult {
  if (!(action in bindings)) return { kind: "unknown" };
  if (isReserved(code)) return { kind: "reserved" };
  const owner = Object.keys(bindings).find(
    (id) => id !== action && bindings[id] === code,
  );
  if (owner !== undefined) return { kind: "conflict", with: owner };
  return { kind: "ok", bindings: { ...bindings, [action]: code } };
}

/** Give `action` the key of `other`, and `other` the key `action` had. */
export function swapBinding(
  bindings: Bindings,
  action: ActionId,
  other: ActionId,
): Bindings {
  return {
    ...bindings,
    [action]: bindings[other]!,
    [other]: bindings[action]!,
  };
}

/** Back to the default key for one action. A clash swaps, so keys stay unique. */
export function resetAction(bindings: Bindings, action: ActionId): Bindings {
  const key = ACTIONS.find((a) => a.id === action)?.key;
  if (key === undefined) return bindings;
  const owner = Object.keys(bindings).find(
    (id) => id !== action && bindings[id] === key,
  );
  return owner === undefined
    ? { ...bindings, [action]: key }
    : swapBinding(bindings, action, owner);
}

export function resetAll(): Bindings {
  return defaultBindings();
}

/** The action a key code triggers, if any. */
export function actionFor(
  bindings: Bindings,
  code: string,
): ActionId | undefined {
  return Object.keys(bindings).find((id) => bindings[id] === code);
}

/**
 * The key codes that turn a dialogue page (note 124 call 10): Enter and Space always, plus the
 * player's own Use and Action keys, so a rebound key still works.
 */
export function dialogueKeys(bindings: Bindings): ReadonlySet<string> {
  const codes = new Set(["Enter", "NumpadEnter", "Space"]);
  for (const id of ["use", "action"]) {
    const code = bindings[id];
    if (code !== undefined) codes.add(code);
  }
  return codes;
}

export interface Settings {
  profile: Profile;
  touchScheme: TouchScheme;
  bindings: Bindings;
  /** World zoom in percent, 75 to 200 (note 64). */
  worldZoom: number;
  /** UI size in percent, 75 to 150 (note 64). */
  uiSize: number;
  /**
   * Whether the next goal shows under the clock and lights lead the way to it (note 148). Off until asked for
   * (note 150); the older `goalLine` of a saved record is not read, as nobody chose it.
   */
  hints: boolean;
  /** Whether the line naming what Action does shows by the thing (note 148). */
  prompts: boolean;
  /** Fishing assist: 0 off, 1 bigger bar and calmer fish, 2 skip the fight (note 21). */
  fishingAssist: 0 | 1 | 2;
  /** Combat assist: half damage, wider telegraphs, no items lost on defeat (note 22). */
  combatAssist: boolean;
  /** Mine floors with no creatures at all, for a player who only wants to dig (note 22). */
  noCreatures: boolean;
  /** Music, effects and ambient volumes 0 to 100, and mute (note 107). */
  audio: AudioSettings;
}

export const SETTINGS_VERSION = 1;

/** First run: a coarse primary pointer is a finger, anything else is a mouse. */
export function chooseProfile(coarsePointer: boolean): Profile {
  return coarsePointer ? "touch" : "desktop";
}

export function defaultSettings(coarsePointer = false): Settings {
  return {
    profile: chooseProfile(coarsePointer),
    touchScheme: DEFAULT_SCHEME,
    bindings: defaultBindings(),
    worldZoom: DEFAULT_PERCENT,
    uiSize: DEFAULT_PERCENT,
    hints: false,
    prompts: true,
    fishingAssist: 0,
    combatAssist: false,
    noCreatures: false,
    audio: { ...DEFAULT_AUDIO },
  };
}

export function serializeSettings(s: Settings): string {
  return JSON.stringify({ version: SETTINGS_VERSION, ...s });
}

/**
 * Keep valid entries. A saved record that uses a key twice, or a reserved key, sends all keys to default. An
 * action the record does not know yet (added in a later version) never costs the player a key: if its default is
 * taken, it gets the key that was freed.
 */
function cleanBindings(raw: unknown): Bindings {
  const out = defaultBindings();
  if (!isObject(raw)) return out;
  const saved = Object.keys(out).flatMap((id): [string, string][] => {
    const v = raw[id];
    // Left Shift was the old default for the row, saved in every record: it is not a choice
    // of the player's, so it gives way to Tab (note 146 G21).
    if (id === "nextRow" && v === "ShiftLeft") return [];
    return typeof v === "string" && v !== "" ? [[id, v]] : [];
  });
  const codes = saved.map(([, code]) => code);
  if (codes.some((k) => isReserved(k)) || new Set(codes).size < codes.length)
    return out;
  for (const [id, code] of saved) {
    const owner = Object.keys(out).find((o) => o !== id && out[o] === code);
    if (owner !== undefined) out[owner] = out[id]!;
    out[id] = code;
  }
  return out;
}

/** Saved volumes and mute, field by field, falling back to the defaults. */
function cleanAudio(raw: unknown): AudioSettings {
  const base = DEFAULT_AUDIO;
  if (!isObject(raw)) return { ...base };
  return {
    muted: typeof raw.muted === "boolean" ? raw.muted : base.muted,
    musicVolume: clampVolume(raw.musicVolume, base.musicVolume),
    sfxVolume: clampVolume(raw.sfxVolume, base.sfxVolume),
    ambientVolume: clampVolume(raw.ambientVolume, base.ambientVolume),
  };
}

/**
 * Parse a saved record. Anything missing or unreadable falls back to the
 * defaults, field by field, so a bad record never crashes the game.
 */
export function deserializeSettings(
  text: string | null,
  coarsePointer = false,
): Settings {
  const base = defaultSettings(coarsePointer);
  if (text === null) return base;
  let raw: unknown;
  try {
    raw = JSON.parse(text);
  } catch {
    return base;
  }
  if (!isObject(raw) || raw.version !== SETTINGS_VERSION) return base;
  return {
    profile: PROFILES.find((p) => p === raw.profile) ?? base.profile,
    touchScheme: migrateScheme(raw.touchScheme),
    bindings: cleanBindings(raw.bindings),
    worldZoom: clampPercent(
      raw.worldZoom ?? base.worldZoom,
      ZOOM_MIN,
      ZOOM_MAX,
    ),
    uiSize: clampPercent(raw.uiSize ?? base.uiSize, UI_MIN, UI_MAX),
    hints: typeof raw.hints === "boolean" ? raw.hints : base.hints,
    prompts: typeof raw.prompts === "boolean" ? raw.prompts : base.prompts,
    fishingAssist:
      raw.fishingAssist === 1 || raw.fishingAssist === 2
        ? raw.fishingAssist
        : base.fishingAssist,
    combatAssist:
      typeof raw.combatAssist === "boolean"
        ? raw.combatAssist
        : base.combatAssist,
    noCreatures:
      typeof raw.noCreatures === "boolean" ? raw.noCreatures : base.noCreatures,
    audio: cleanAudio(raw.audio),
  };
}

export interface SettingsStore {
  read(): string | null;
  write(text: string): void;
}

export function loadSettings(
  store: SettingsStore,
  coarsePointer = false,
): Settings {
  return deserializeSettings(store.read(), coarsePointer);
}

export function saveSettings(store: SettingsStore, s: Settings): void {
  store.write(serializeSettings(s));
}
