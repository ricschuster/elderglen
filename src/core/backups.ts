import { pack, unpack } from "./pack";
import { MAX_SAVE_SLOTS, resumeKey, slotKey, type KeyValue } from "./slots";

/**
 * Automatic backups of save slots (note 52). Each slot has an index record and
 * one packed data record per backup. They share the browser's storage with the
 * saves, so they are capped and they always give way to a save.
 */

/** Morning backups kept per slot. */
export const KEEP_MORNINGS = 4;
/** Backups made before delete, replace or restore (and by hand) kept per slot. */
export const KEEP_SAFETY = 3;
/** The most packed characters all backups may hold, well inside the browser's 5 million. */
export const BACKUP_BUDGET = 1_500_000;

export type BackupKind =
  "morning" | "delete" | "replace" | "restore" | "manual";

export interface BackupEntry {
  id: number;
  at: number;
  kind: BackupKind;
  /** Total day of the game, 0 when the record could not be read. */
  day: number;
  farm: string;
  money: number;
  /** Packed length. */
  size: number;
}

export interface BackupRecords {
  night?: string;
  resume?: string;
}

export const backupIndexKey = (slot: number): string =>
  `elderglen-backups-slot-${slot}`;
export const backupKey = (slot: number, id: number): string =>
  `elderglen-backup-${slot}-${id}`;

function readIndex(kv: KeyValue, slot: number): BackupEntry[] {
  try {
    const raw: unknown = JSON.parse(kv.get(backupIndexKey(slot)) ?? "[]");
    if (!Array.isArray(raw)) return [];
    return (raw as BackupEntry[]).filter(
      (e) => e && typeof e.id === "number" && typeof e.at === "number",
    );
  } catch {
    return [];
  }
}

function writeIndex(kv: KeyValue, slot: number, list: BackupEntry[]): boolean {
  if (list.length > 0)
    return kv.set(backupIndexKey(slot), JSON.stringify(list));
  kv.remove(backupIndexKey(slot));
  return true;
}

/** A slot's backups, newest first. */
export function listBackups(kv: KeyValue, slot: number): BackupEntry[] {
  return readIndex(kv, slot).sort((a, b) => b.id - a.id);
}

export function removeBackup(kv: KeyValue, slot: number, id: number): void {
  kv.remove(backupKey(slot, id));
  writeIndex(
    kv,
    slot,
    readIndex(kv, slot).filter((e) => e.id !== id),
  );
}

interface Found {
  slot: number;
  entry: BackupEntry;
}

function all(kv: KeyValue): Found[] {
  const out: Found[] = [];
  for (let slot = 1; slot <= MAX_SAVE_SLOTS; slot++)
    for (const entry of readIndex(kv, slot)) out.push({ slot, entry });
  return out;
}

/**
 * Drop the oldest backup, of the kinds allowed, to make room. `keep` is never
 * dropped. False when there is none left to drop.
 */
export function dropOldestBackup(
  kv: KeyValue,
  opts: { keep?: number; morningOnly?: boolean } = {},
): boolean {
  const found = all(kv)
    .filter(
      (f) =>
        f.entry.id !== opts.keep &&
        (!opts.morningOnly || f.entry.kind === "morning"),
    )
    .sort((a, b) => a.entry.at - b.entry.at || a.entry.id - b.entry.id);
  const oldest = found[0];
  if (!oldest) return false;
  removeBackup(kv, oldest.slot, oldest.entry.id);
  return true;
}

/**
 * Storage where a save always wins over a backup: a refused write drops the
 * oldest backup and tries again. `keep` names a backup that must stay (the one
 * protecting the write in progress).
 */
export function withRoom(kv: KeyValue, keep?: number): KeyValue {
  return {
    get: (key) => kv.get(key),
    remove: (key) => kv.remove(key),
    set(key, value) {
      while (!kv.set(key, value))
        if (!dropOldestBackup(kv, keep === undefined ? {} : { keep }))
          return false;
      return true;
    },
  };
}

/** What a record says about itself, for the backup list. Never throws. */
function peek(text: string | undefined): {
  day: number;
  farm: string;
  money: number;
} {
  try {
    const raw = JSON.parse(text ?? "") as {
      day?: unknown;
      money?: unknown;
      farmType?: unknown;
      look?: { farmName?: unknown };
    };
    const name = raw.look?.farmName;
    return {
      day: typeof raw.day === "number" ? raw.day : 0,
      money: typeof raw.money === "number" ? raw.money : 0,
      farm: typeof name === "string" ? name : "",
    };
  } catch {
    return { day: 0, farm: "", money: 0 };
  }
}

export type BackupResult =
  | { status: "kept"; id: number }
  /** The slot holds no records. */
  | { status: "none" }
  /** No room, or the store refused. */
  | { status: "failed" };

/**
 * Copy a slot's records, as stored, into a new backup. A morning backup only
 * ever pushes out older mornings; the others may push out any backup.
 */
export function keepBackup(
  kv: KeyValue,
  slot: number,
  kind: BackupKind,
  now: number,
): BackupResult {
  const night = kv.get(slotKey(slot)) ?? undefined;
  const resume = kv.get(resumeKey(slot)) ?? undefined;
  if (night === undefined && resume === undefined) return { status: "none" };
  const data = pack(
    JSON.stringify({
      ...(night !== undefined ? { night } : {}),
      ...(resume !== undefined ? { resume } : {}),
    } satisfies BackupRecords),
  );
  if (data.length > BACKUP_BUDGET) return { status: "failed" };
  const list = readIndex(kv, slot);
  const id = Math.max(now, ...list.map((e) => e.id + 1));
  const entry: BackupEntry = {
    id,
    at: now,
    kind,
    ...peek(night ?? resume),
    size: data.length,
  };
  const room = { keep: id, morningOnly: kind === "morning" };
  const total = () => all(kv).reduce((n, f) => n + (f.entry.size || 0), 0);
  while (total() + data.length > BACKUP_BUDGET)
    if (!dropOldestBackup(kv, room)) return { status: "failed" };
  while (!kv.set(backupKey(slot, id), data))
    if (!dropOldestBackup(kv, room)) return { status: "failed" };
  while (!writeIndex(kv, slot, [...readIndex(kv, slot), entry]))
    if (!dropOldestBackup(kv, room)) {
      kv.remove(backupKey(slot, id));
      return { status: "failed" };
    }
  trim(kv, slot, entry);
  return { status: "kept", id };
}

/** Keep the newest few of each class. A morning replaces one of the same day and farm. */
function trim(kv: KeyValue, slot: number, added: BackupEntry): void {
  let mornings = 0;
  let safety = 0;
  for (const e of listBackups(kv, slot)) {
    const morning = e.kind === "morning";
    const twin =
      added.kind === "morning" &&
      morning &&
      e.id !== added.id &&
      e.day === added.day &&
      e.farm === added.farm;
    const over =
      !twin && (morning ? ++mornings > KEEP_MORNINGS : ++safety > KEEP_SAFETY);
    if (twin || over) removeBackup(kv, slot, e.id);
  }
}

/** A backup's records, or undefined when it is missing or damaged. */
export function readBackup(
  kv: KeyValue,
  slot: number,
  id: number,
): BackupRecords | undefined {
  const data = kv.get(backupKey(slot, id));
  if (data === null) return undefined;
  const text = unpack(data);
  if (text === undefined) return undefined;
  try {
    const raw = JSON.parse(text) as BackupRecords;
    const night = typeof raw.night === "string" ? raw.night : undefined;
    const resume = typeof raw.resume === "string" ? raw.resume : undefined;
    if (night === undefined && resume === undefined) return undefined;
    return {
      ...(night !== undefined ? { night } : {}),
      ...(resume !== undefined ? { resume } : {}),
    };
  } catch {
    return undefined;
  }
}
