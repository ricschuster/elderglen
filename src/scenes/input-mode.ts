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

function set(next: "keys" | "pointer"): void {
  if (last === next) return;
  last = next;
  for (const fn of [...listeners]) fn();
}

if (typeof window !== "undefined") {
  let at = "";
  window.addEventListener("keydown", () => set("keys"), true);
  window.addEventListener("pointerdown", () => set("pointer"), true);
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
