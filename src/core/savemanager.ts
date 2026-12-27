import { keepBackup, readBackup, withRoom, type BackupKind } from "./backups";
import { dateOf } from "./calendar";
import { farmTypeById } from "./farmtypes";
import { writeRecords, type SlotStores } from "./records";
import { deserialize, type GameState } from "./save";
import type { ImportParse } from "./saveexport";
import {
  deleteSlot,
  isSlot,
  MAX_SAVE_SLOTS,
  resumeKey,
  slotKey,
  slotStores,
  type KeyValue,
} from "./slots";

/**
 * The actions of the Saves screen (note 52). Each touches one slot only, and
 * a delete, replace or restore keeps a backup of what was there first. Pass the
 * plain store, not one already wrapped by `withRoom`: the wrap here protects
 * the backup that guards the write.
 */

export interface SaveCard {
  farmer: string;
  farm: string;
  /** "spring 3, year 1". */
  date: string;
  money: number;
  /** "12h 5m", or undefined for a save from before play time was counted. */
  played?: string;
}

/** Play time in hours and minutes. */
export function playedText(ms: number): string {
  const minutes = Math.floor(ms / 60_000);
  const h = Math.floor(minutes / 60);
  return h > 0 ? `${h}h ${minutes % 60}m` : `${minutes}m`;
}

export function farmTitle(g: GameState): string {
  const name = g.look.farmName.trim();
  return name ? `${name} farm` : `${farmTypeById(g.farmType).name} farm`;
}

export function describeSave(g: GameState): SaveCard {
  const { season, dayOfSeason, year } = dateOf(g.day.clock.day);
  return {
    farmer: g.look.name.trim() || "Farmer",
    farm: farmTitle(g),
    date: `${season} ${dayOfSeason}, year ${year}`,
    money: g.money,
    ...(g.playedMs ? { played: playedText(g.playedMs) } : {}),
  };
}

/** A plain file name: farm, season, day and year. */
export function saveFileName(g: GameState): string {
  const { season, dayOfSeason, year } = dateOf(g.day.clock.day);
  const farm =
    farmTitle(g)
      .toLowerCase()
      .replace(/[^\p{L}\p{N}]+/gu, "-")
      .replace(/^-+|-+$/g, "") || "farm";
  return `elderglen-${farm}-${season}-${dayOfSeason}-year-${year}.json`;
}

/** When the slot's records were last written (wall clock), if they say. */
export function lastSaved(stores: SlotStores): number | undefined {
  const times = [stores.night.read(), stores.resume.read()].map((text) => {
    try {
      const at = (JSON.parse(text ?? "") as { savedAt?: unknown }).savedAt;
      return typeof at === "number" ? at : 0;
    } catch {
      return 0;
    }
  });
  return Math.max(...times) || undefined;
}

/** The slot Continue goes on with: the one played last, or if that is empty the farm saved last. */
export function slotToContinue(
  kv: KeyValue,
  active: number,
  used: readonly number[],
): number | undefined {
  if (used.includes(active)) return active;
  const at = (n: number) => lastSaved(slotStores(kv, n)) ?? 0;
  return [...used].sort((a, b) => at(b) - at(a))[0];
}

export function isEmptySlot(kv: KeyValue, slot: number): boolean {
  return kv.get(slotKey(slot)) === null && kv.get(resumeKey(slot)) === null;
}

/** The first empty slot, or undefined when all are used. */
export function freeSlot(kv: KeyValue): number | undefined {
  for (let n = 1; n <= MAX_SAVE_SLOTS; n++) if (isEmptySlot(kv, n)) return n;
  return undefined;
}

export type ActionResult =
  | { ok: true }
  /** No room for the backup: nothing was changed. `force` goes on without one. */
  | { ok: false; reason: "no-backup" }
  | { ok: false; reason: "failed" };

const FAILED: ActionResult = { ok: false, reason: "failed" };
const NO_BACKUP: ActionResult = { ok: false, reason: "no-backup" };

/** Copy a save into an empty slot. Never writes over anything. */
export function copySlot(kv: KeyValue, from: number, to: number): ActionResult {
  if (!isSlot(from) || !isSlot(to) || !isEmptySlot(kv, to)) return FAILED;
  if (isEmptySlot(kv, from)) return FAILED;
  const room = withRoom(kv);
  const ok = writeRecords(
    slotStores(room, to),
    kv.get(slotKey(from)) ?? undefined,
    kv.get(resumeKey(from)) ?? undefined,
  );
  return ok ? { ok: true } : FAILED;
}

export function removeSave(
  kv: KeyValue,
  slot: number,
  now: number,
  force = false,
): ActionResult {
  if (!isSlot(slot)) return FAILED;
  const kept = keepBackup(kv, slot, "delete", now);
  if (kept.status === "failed" && !force) return NO_BACKUP;
  deleteSlot(kv, slot);
  return { ok: true };
}

/** Back up what the slot holds, then write the new records over it. */
function replace(
  kv: KeyValue,
  slot: number,
  records: { night?: string; resume?: string },
  kind: BackupKind,
  now: number,
  force: boolean,
): ActionResult {
  const kept = keepBackup(kv, slot, kind, now);
  if (kept.status === "failed" && !force) return NO_BACKUP;
  const room = withRoom(kv, kept.status === "kept" ? kept.id : undefined);
  const ok = writeRecords(
    slotStores(room, slot),
    records.night,
    records.resume,
  );
  return ok ? { ok: true } : FAILED;
}

/**
 * Store a checked import. Writing over a used slot needs `replaceUsed`, which
 * the screen sets only after its second step.
 */
export function putImport(
  kv: KeyValue,
  slot: number,
  parsed: Extract<ImportParse, { ok: true }>,
  now: number,
  opts: { replaceUsed?: boolean; force?: boolean } = {},
): ActionResult {
  if (!isSlot(slot) || (!opts.replaceUsed && !isEmptySlot(kv, slot)))
    return FAILED;
  return replace(kv, slot, parsed, "replace", now, opts.force === true);
}

export function restoreBackup(
  kv: KeyValue,
  slot: number,
  id: number,
  now: number,
  force = false,
): ActionResult {
  // Read first: making the present state's backup may rotate the oldest out.
  const records = readBackup(kv, slot, id);
  if (!records) return FAILED;
  const readable = [records.night, records.resume].some(
    (t) => t !== undefined && deserialize(t) !== undefined,
  );
  if (!readable) return FAILED;
  return replace(kv, slot, records, "restore", now, force);
}
