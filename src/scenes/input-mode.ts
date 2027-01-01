import { loadDeviceSettings } from "./storage";

/**
 * Which was used last, the keyboard or a pointer (note 167). Key help shows only for the keyboard.
 * Before any input the device profile decides. Listens from the first import on.
 */
let last: "keys" | "pointer" | undefined;
const listeners = new Set<() => void>();

export function keyboardLast(): boolean {
  return last ? last === "keys" : loadDeviceSettings().profile !== "touch";
}

/** Calls `fn` when the answer of `keyboardLast` may have changed; returns the undo. */
export function onInputMode(fn: () => void): () => void {
  listeners.add(fn);
  return () => listeners.delete(fn);
}

/** What is held down now and the last press of all, also those a paused scene never sees (note 168). */
const down = new Set<string>();
let lastCode: string | undefined;

/** True while this key is held, whatever scene took the press. */
export function keyIsDown(code: string): boolean {
  return down.has(code);
}

/** The key of the last press, or undefined when that was a pointer. */
export function lastKey(): string | undefined {
  return lastCode;
}

function set(next: "keys" | "pointer"): void {
  if (last === next) return;
  last = next;
  for (const fn of [...listeners]) fn();
}

if (typeof window !== "undefined") {
  let at = "";
  window.addEventListener(
    "keydown",
    (e) => {
      down.add(e.code);
      if (!e.repeat) lastCode = e.code;
      set("keys");
    },
    true,
  );
  window.addEventListener("keyup", (e) => void down.delete(e.code), true);
  window.addEventListener("blur", () => down.clear());
  window.addEventListener(
    "pointerdown",
    () => {
      lastCode = undefined;
      set("pointer");
    },
    true,
  );
  window.addEventListener(
    "pointermove",
    (e) => {
      // A move event with the pointer in the same place is not the mouse moving.
      const next = `${e.clientX},${e.clientY}`;
      if (at && at !== next) set("pointer");
      at = next;
    },
    true,
  );
}
