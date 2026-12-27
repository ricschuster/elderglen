import { describe, expect, it } from "vitest";
import {
  BACKUP_BUDGET,
  KEEP_MORNINGS,
  KEEP_SAFETY,
  keepBackup,
  listBackups,
  readBackup,
  withRoom,
} from "../src/core/backups";
import { pack, unpack } from "../src/core/pack";
import { deserialize, newGame, serialize } from "../src/core/save";
import {
  copySlot,
  describeSave,
  freeSlot,
  lastSaved,
  putImport,
  removeSave,
  restoreBackup,
  saveFileName,
  slotToContinue,
} from "../src/core/savemanager";
import { exportSlot, parseImport } from "../src/core/saveexport";
import {
  resumeKey,
  slotKey,
  slotStores,
  type KeyValue,
} from "../src/core/slots";

/** Storage with a size limit, counted as the browser does (keys and values). */
function memory(limit = Infinity) {
  const data = new Map<string, string>();
  const size = () =>
    [...data].reduce((n, [k, v]) => n + k.length + v.length, 0);
  const kv: KeyValue & { data: Map<string, string>; limit: number } = {
    data,
    limit,
    get: (k) => data.get(k) ?? null,
    set(k, v) {
      const old = data.get(k);
      const next =
        size() +
        v.length +
        k.length -
        (old === undefined ? 0 : old.length + k.length);
      if (next > this.limit) return false;
      data.set(k, v);
      return true;
    },
    remove: (k) => void data.delete(k),
  };
  return kv;
}

function record(day: number, farmName = "Oak", kind = "night" as const) {
  const g = newGame();
  g.look = { ...g.look, farmName };
  g.day.clock.day = day;
  return serialize(g, { kind });
}

const parsed = (day: number, farmName: string) => {
  const kv = memory();
  kv.set(slotKey(1), record(day, farmName));
  const file = exportSlot(slotStores(kv, 1), 1);
  if (!file.ok) throw new Error(file.message);
  const p = parseImport(file.text);
  if (!p.ok) throw new Error(p.message);
  return p;
};

describe("pack", () => {
  it("round trips a save and shrinks it", () => {
    const text = record(3);
    const small = pack(text);
    expect(unpack(small)).toBe(text);
    expect(small.length).toBeLessThan(text.length / 2);
  });
  it("round trips odd text", () => {
    for (const t of [
      "",
      "a",
      "aaaaaaaaaaaa",
      "\u0001x\u0001\u0001",
      "é😀é😀é😀",
    ])
      expect(unpack(pack(t))).toBe(t);
  });
  it("refuses damaged text", () => {
    expect(unpack("\u0001zz")).toBeUndefined();
    expect(unpack("ab\u0001")).toBeUndefined();
  });
});

describe("backups", () => {
  it("keeps the last few mornings and safety copies, one per day", () => {
    const kv = memory();
    for (let day = 1; day <= KEEP_MORNINGS + 3; day++) {
      kv.set(slotKey(1), record(day));
      keepBackup(kv, 1, "morning", day);
    }
    keepBackup(kv, 1, "morning", 100);
    for (let i = 0; i < KEEP_SAFETY + 2; i++)
      keepBackup(kv, 1, "manual", 200 + i);
    const list = listBackups(kv, 1);
    const mornings = list.filter((e) => e.kind === "morning");
    expect(mornings.map((e) => e.day)).toEqual([7, 6, 5, 4]);
    expect(list.length - mornings.length).toBe(KEEP_SAFETY);
    expect(readBackup(kv, 1, mornings[0]!.id)?.night).toBe(
      record(7).replace(
        /"savedAt":\d+/,
        kv.get(slotKey(1))!.match(/"savedAt":\d+/)![0],
      ),
    );
  });
  it("a save wins over backups when storage is full", () => {
    const kv = memory();
    kv.set(slotKey(1), record(1));
    keepBackup(kv, 1, "delete", 1);
    kv.limit = [...kv.data].reduce((n, [k, v]) => n + k.length + v.length, 0);
    expect(withRoom(kv).set("x", "1234567890")).toBe(true);
    expect(listBackups(kv, 1)).toEqual([]);
    expect(kv.get(slotKey(1))).not.toBeNull();
  });
  it("a morning never pushes out a safety copy, and a failure says so", () => {
    const kv = memory();
    kv.set(slotKey(1), record(1));
    keepBackup(kv, 1, "delete", 1);
    kv.limit = [...kv.data].reduce((n, [k, v]) => n + k.length + v.length, 0);
    expect(keepBackup(kv, 1, "morning", 2).status).toBe("failed");
    expect(listBackups(kv, 1)).toHaveLength(1);
  });
  it("stays inside its budget", () => {
    const kv = memory();
    for (let slot = 1; slot <= 20; slot++) {
      kv.set(
        slotKey(slot),
        JSON.stringify({ day: 1, x: noise(120_000, slot) }),
      );
      keepBackup(kv, slot, "morning", slot);
    }
    let total = 0;
    for (const [k, v] of kv.data)
      if (k.startsWith("elderglen-backup-")) total += v.length;
    expect(total).toBeLessThanOrEqual(BACKUP_BUDGET);
    expect(listBackups(kv, 20)).toHaveLength(1);
  });
});

/** Text the packer cannot shrink much. */
function noise(n: number, seed: number) {
  let s = seed;
  let out = "";
  for (let i = 0; i < n; i++) {
    s = (s * 48271) % 2147483647;
    out += String.fromCharCode(65 + (s % 58));
  }
  return out.replace(/\\/g, "a");
}

describe("save manager", () => {
  const three = () => {
    const kv = memory();
    kv.set(slotKey(1), record(1, "One"));
    kv.set(slotKey(2), record(2, "Two"));
    kv.set(resumeKey(2), record(2, "Two"));
    return kv;
  };
  const others = (kv: ReturnType<typeof memory>, slot: number) =>
    [...kv.data].filter(
      ([k]) =>
        k.includes("-slot-") &&
        !k.endsWith(`-slot-${slot}`) &&
        !k.includes("backups"),
    );

  it("names the file and reads when it was saved", () => {
    const g = newGame();
    g.look = { ...g.look, farmName: "Green Oak!" };
    g.day.clock.day = 30;
    expect(saveFileName(g)).toBe(
      "elderglen-green-oak-farm-summer-2-year-1.json",
    );
    expect(lastSaved(slotStores(three(), 1))).toBeGreaterThan(0);
  });
  it("copies only into an empty slot", () => {
    const kv = three();
    const before = others(kv, 3);
    expect(freeSlot(kv)).toBe(3);
    expect(copySlot(kv, 2, 1).ok).toBe(false);
    expect(copySlot(kv, 2, 3).ok).toBe(true);
    expect(kv.get(resumeKey(3))).toBe(kv.get(resumeKey(2)));
    expect(others(kv, 3)).toEqual(before);
  });
  it("deletes with a backup that restores", () => {
    const kv = three();
    const night = kv.get(slotKey(2));
    const resume = kv.get(resumeKey(2));
    expect(removeSave(kv, 2, 10).ok).toBe(true);
    expect(kv.get(slotKey(2))).toBeNull();
    const [b] = listBackups(kv, 2);
    expect(b?.kind).toBe("delete");
    expect(restoreBackup(kv, 2, b!.id, 11).ok).toBe(true);
    expect(kv.get(slotKey(2))).toBe(night);
    expect(kv.get(resumeKey(2))).toBe(resume);
    expect(kv.get(slotKey(1))).not.toBeNull();
  });
  it("does not delete without a backup unless told to", () => {
    const kv = three();
    kv.limit = [...kv.data].reduce((n, [k, v]) => n + k.length + v.length, 0);
    expect(removeSave(kv, 2, 1)).toEqual({ ok: false, reason: "no-backup" });
    expect(kv.get(slotKey(2))).not.toBeNull();
    expect(removeSave(kv, 2, 1, true).ok).toBe(true);
  });
  it("replaces only when told, keeping the old save as a backup", () => {
    const kv = three();
    const night = kv.get(slotKey(2))!;
    expect(putImport(kv, 2, parsed(9, "New"), 5).ok).toBe(false);
    expect(kv.get(slotKey(2))).toBe(night);
    expect(
      putImport(kv, 2, parsed(9, "New"), 5, { replaceUsed: true }).ok,
    ).toBe(true);
    expect(kv.get(resumeKey(2))).toBeNull();
    expect(readBackup(kv, 2, listBackups(kv, 2)[0]!.id)?.night).toBe(night);
  });
  it("a failed write leaves the old save whole", () => {
    const kv = three();
    const before = [kv.get(slotKey(2)), kv.get(resumeKey(2))];
    const set = kv.set.bind(kv);
    kv.set = (k, v) =>
      k === slotKey(2) && v.includes("Huge") ? false : set(k, v);
    expect(
      putImport(kv, 2, parsed(9, "Huge"), 5, { replaceUsed: true }),
    ).toEqual({ ok: false, reason: "failed" });
    expect([kv.get(slotKey(2)), kv.get(resumeKey(2))]).toEqual(before);
  });
  it("backs up and restores broken data as it is, but will not restore rubbish", () => {
    const kv = memory();
    kv.set(slotKey(1), "not json");
    removeSave(kv, 1, 1);
    const [b] = listBackups(kv, 1);
    expect(readBackup(kv, 1, b!.id)?.night).toBe("not json");
    expect(restoreBackup(kv, 1, b!.id, 2).ok).toBe(false);
    kv.set("elderglen-backup-1-1", "\u0001zz");
    expect(readBackup(kv, 1, b!.id)).toBeUndefined();
    kv.set("elderglen-backups-slot-1", "{oops");
    expect(listBackups(kv, 1)).toEqual([]);
  });
});

describe("time played", () => {
  it("is kept in the save in whole seconds and shown on the card", () => {
    const g = newGame();
    expect(describeSave(g).played).toBeUndefined();
    g.playedMs = 3_900_500;
    const back = deserialize(serialize(g))!;
    expect(back.playedMs).toBe(3_900_000);
    expect(describeSave(back).played).toBe("1h 5m");
  });

  it("is absent in an older save, which still loads", () => {
    const raw = JSON.parse(serialize(newGame())) as Record<string, unknown>;
    expect("playedSeconds" in raw).toBe(false);
    expect(deserialize(JSON.stringify(raw))!.playedMs).toBeUndefined();
  });
});

describe("Continue", () => {
  it("goes on with the slot played last, else the farm saved last", () => {
    const kv = memory();
    kv.set(slotKey(1), JSON.stringify({ savedAt: 100 }));
    kv.set(slotKey(4), JSON.stringify({ savedAt: 200 }));
    kv.set(resumeKey(6), JSON.stringify({ savedAt: 300 }));
    expect(slotToContinue(kv, 4, [1, 4, 6])).toBe(4);
    expect(slotToContinue(kv, 2, [1, 4, 6])).toBe(6);
    expect(slotToContinue(kv, 2, [])).toBeUndefined();
  });
});
