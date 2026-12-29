import Phaser from "phaser";
import {
  keepBackup,
  listBackups,
  readBackup,
  type BackupEntry,
} from "../core/backups";
import { dateOf } from "../core/calendar";
import { clockText } from "../core/clock";
import { dressedLook, wornColour } from "../core/look";
import { hatById } from "../core/hats";
import { deserialize, type GameState } from "../core/save";
import {
  copySlot,
  describeSave,
  farmTitle,
  freeSlot,
  lastSaved,
  putImport,
  removeSave,
  restoreBackup,
  type ActionResult,
} from "../core/savemanager";
import {
  exportSlot,
  MAX_IMPORT_BYTES,
  parseImport,
  type ImportParse,
} from "../core/saveexport";
import { saveOut } from "../core/savefile";
import {
  activeSlot,
  allSlots,
  slotInfo,
  slotStores,
  type SlotInfo,
} from "../core/slots";
import { isGuest } from "../net/session";
import { paintPlayer, personLookOf } from "./art";
import { hatCell, paintBody, PLAYER_ORIGIN_Y } from "./art-body";
import { isGiftRibbon, ribbonHatKey } from "./art-ribbons";
import { takeEsc } from "./escape";
import { fullPanel } from "./panel";
import { playSlot } from "./title-flow";
import { STATE_KEY } from "./state";
import { appSave, inApp } from "./savefile-app";
import { browserKv, rawKv, tabGuard } from "./storage";
import { button, COLOR, INK, inset, TEXT, type UiButton } from "./ui-kit";

type Parsed = Extract<ImportParse, { ok: true }>;

type View =
  | { name: "list" }
  | { name: "backups"; slot: number }
  | { name: "file"; parsed: Parsed; file: string }
  | { name: "pick"; parsed: Parsed; file: string; page: number }
  | {
      name: "confirm";
      title: string;
      lines: string[];
      yes: string;
      run: () => void;
      back: View;
    };

interface Press {
  x: number;
  y: number;
  w: number;
  h: number;
  run: () => void;
}

/** Save cards on one page of the list. */
const PER_PAGE = 3;
/** Replace choices on one page. */
const PICKS = 6;

/** "today 14:05" or "12 Dec 14:05": the wall clock of a save or backup. */
function when(at: number | undefined): string {
  if (!at) return "an unknown time";
  const d = new Date(at);
  const time = d.toLocaleTimeString("en-GB", {
    hour: "2-digit",
    minute: "2-digit",
  });
  if (d.toDateString() === new Date().toDateString()) return `today ${time}`;
  const day = d.toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
  return `${day} ${time}`;
}

function gameDate(day: number): string {
  if (day < 1) return "unreadable";
  const { season, dayOfSeason, year } = dateOf(day);
  return `${season} ${dayOfSeason}, year ${year}`;
}

const gold = (n: number): string => `${n.toLocaleString("en-US")}g`;

const BACKUP_NAMES: Record<BackupEntry["kind"], string> = {
  morning: "Morning",
  delete: "Before delete",
  replace: "Before replace",
  restore: "Before restore",
  manual: "Kept by you",
};

/** The browser's way to keep a file: a click on a link to it. */
function download(filename: string, text: string): void {
  const url = URL.createObjectURL(
    new Blob([text], { type: "application/json" }),
  );
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

/**
 * The Saves screen (note 52): a card per save, with copy, file, backups and
 * delete, and loading from a file. Opened from the title, or from Options over
 * a running farm, where the save being played can only be copied, saved to a
 * file or backed up. The rules are in `core/savemanager.ts`.
 */
export class SavesScene extends Phaser.Scene {
  private inGame = false;
  private back = "title";
  private view: View = { name: "list" };
  private page = 0;
  private message = "";
  private presses: Press[] = [];
  private focus = -1;
  private ring!: Phaser.GameObjects.Graphics;
  private escape: () => void = () => undefined;
  private picker: HTMLInputElement | undefined;

  constructor() {
    super("saves");
  }

  init(data?: { from?: "title" | "slots" | "options" }): void {
    this.back = data?.from === "slots" ? "slots" : "title";
    this.inGame = data?.from === "options";
    this.view = { name: "list" };
    this.page = 0;
    this.message = "";
  }

  create(): void {
    // A guest's farm belongs to the host: nothing here is theirs to change.
    if (isGuest()) return this.leave();
    // The menu raises its open tab, so this screen has to raise itself over both.
    this.scene.bringToTop();
    const kb = this.input.keyboard;
    for (const [key, dx, dy] of [
      ["LEFT", -1, 0],
      ["RIGHT", 1, 0],
      ["UP", 0, -1],
      ["DOWN", 0, 1],
    ] as const)
      kb?.on(`keydown-${key}`, () => this.move(dx, dy));
    kb?.on("keydown-ENTER", () => this.presses[this.focus]?.run());
    kb?.on("keydown-ESC", () => this.escape());
    this.events.once("shutdown", () => this.picker?.remove());
    this.draw();
  }

  /** The slot the farm behind this screen is playing. */
  private get playing(): number | undefined {
    return this.inGame ? activeSlot(browserKv) : undefined;
  }

  private show(view: View, message = ""): void {
    this.view = view;
    this.message = message;
    // The button that asked is destroyed by the redraw, so it waits a frame.
    this.time.delayedCall(0, () => this.draw());
  }

  private draw(): void {
    this.children.removeAll(true);
    this.presses = [];
    this.focus = -1;
    fullPanel(this);
    this.ring = this.add.graphics().setDepth(5);
    const v = this.view;
    if (v.name === "list") this.drawList();
    else if (v.name === "backups") this.drawBackups(v.slot);
    else if (v.name === "file") this.drawFile(v.parsed, v.file);
    else if (v.name === "pick") this.drawPick(v);
    else this.drawConfirm(v);
    this.text(480, 462, this.message, INK.ink).setOrigin(0.5);
  }

  private text(
    x: number,
    y: number,
    words: string,
    color: string = INK.ink,
  ): Phaser.GameObjects.Text {
    return this.add.text(x, y, words, { ...TEXT.body, color });
  }

  private title(words: string): void {
    this.add.text(48, 40, words, TEXT.title);
  }

  private press(
    x: number,
    y: number,
    w: number,
    label: string,
    run: () => void,
    opts: { danger?: boolean; disabled?: boolean } = {},
  ): UiButton {
    const b = button(this, x, y, w, 40, label, run, opts);
    if (!opts.disabled) this.presses.push({ x, y, w, h: 40, run });
    return b;
  }

  /** Arrow keys walk to the nearest button that way. */
  private move(dx: number, dy: number): void {
    const from = this.presses[this.focus];
    let best = -1;
    if (!from) best = 0;
    else {
      let score = Infinity;
      this.presses.forEach((p, i) => {
        const ax = p.x + p.w / 2 - (from.x + from.w / 2);
        const ay = p.y - from.y;
        const along = ax * dx + ay * dy;
        if (i === this.focus || along <= 0) return;
        const s = along + 4 * Math.abs(ax * dy) + 4 * Math.abs(ay * dx);
        if (s < score) [score, best] = [s, i];
      });
    }
    const p = this.presses[best];
    if (!p) return;
    this.focus = best;
    this.ring
      .clear()
      .lineStyle(4, COLOR.gold)
      .strokeRect(p.x - 2, p.y - 2, p.w + 4, p.h + 4);
  }

  private leave(): void {
    takeEsc(this);
    if (!this.inGame) {
      this.scene.start(this.back);
      return;
    }
    const game = this.registry.get(STATE_KEY) as GameState | undefined;
    if (game) paintPlayer(this, game);
    this.scene.resume("options");
    if (this.scene.isPaused("menu")) this.scene.resume("menu");
    this.scene.stop();
  }

  private listed(): SlotInfo[] {
    return allSlots(browserKv).filter(
      (s) => s.status !== "empty" || listBackups(rawKv, s.slot).length > 0,
    );
  }

  private drawList(): void {
    this.escape = () => this.leave();
    this.title("Saves");
    const saves = this.listed();
    const pages = Math.max(1, Math.ceil(saves.length / PER_PAGE));
    this.page = Math.min(this.page, pages - 1);
    this.press(700, 36, 212, "Load from file", () => this.pickFile());
    saves
      .slice(this.page * PER_PAGE, (this.page + 1) * PER_PAGE)
      .forEach((info, i) => this.card(info, 88 + i * 120));
    if (saves.length === 0) this.text(480, 240, "No saves yet.").setOrigin(0.5);
    if (this.inGame) {
      const at = lastSaved(slotStores(browserKv, this.playing!));
      this.text(
        48,
        446,
        `Copies and files of this game hold its last save, from ${when(at)}.`,
        INK.inkSoft,
      );
    }
    const turn = (step: number) => {
      this.page += step;
      this.show({ name: "list" });
    };
    if (pages > 1) {
      this.press(48, 476, 96, "Back", () => turn(-1), {
        disabled: this.page === 0,
      });
      this.press(160, 476, 96, "More", () => turn(1), {
        disabled: this.page === pages - 1,
      });
      this.text(272, 486, `Page ${this.page + 1} of ${pages}`, INK.inkSoft);
    }
    this.press(808, 476, 104, "Close", () => this.leave());
  }

  private card(info: SlotInfo, y: number): void {
    inset(this, 44, y, 872, 112);
    const slot = info.slot;
    const x = 148;
    const current = slot === activeSlot(browserKv);
    const busy = this.playing === slot;
    if (info.status === "used") {
      const g = info.play;
      const d = describeSave(g);
      this.face(g, 90, y + 102, `${slot}`, 2.75);
      this.text(x, y + 8, `${d.farmer}, ${d.farm}`);
      this.text(x, y + 30, `${d.date}, ${gold(d.money)}`);
      if (d.played)
        this.text(x + 300, y + 8, `Played ${d.played}`, INK.inkSoft);
      const at = when(lastSaved(slotStores(browserKv, slot)));
      this.text(
        x + 300,
        y + 30,
        info.resume
          ? `Saved ${at}, at ${clockText(info.resume.day.clock.minutes)}`
          : `Saved ${at}, in the morning`,
        INK.inkSoft,
      );
    } else if (info.status === "broken") {
      this.text(x, y + 8, `Slot ${slot}: this save could not be read`);
      this.text(x, y + 30, "It has not been changed.", INK.inkSoft);
    } else if (info.status === "newer") {
      this.text(x, y + 8, `Slot ${slot}: saved by a newer version of the game`);
      this.text(
        x,
        y + 30,
        "Update the game to open it. It has not been changed.",
        INK.inkSoft,
      );
    } else {
      const last = listBackups(rawKv, slot)[0]!;
      this.text(x, y + 8, `Slot ${slot}: empty`);
      this.text(
        x,
        y + 30,
        `Backups are kept here: ${last.farm || "a farm"}, ${gameDate(last.day)}`,
        INK.inkSoft,
      );
    }
    if (current && info.status !== "empty")
      this.text(
        900,
        y + 8,
        this.inGame ? "Playing now" : "Last played",
        this.inGame ? INK.good : INK.gold,
      ).setOrigin(1, 0);
    const row = y + 62;
    let bx = x;
    const add = (
      w: number,
      label: string,
      run: () => void,
      opts: { danger?: boolean; disabled?: boolean } = {},
    ) => {
      this.press(bx, row, w, label, run, opts);
      bx += w + 12;
    };
    if (info.status === "used" && !this.inGame)
      add(96, "Play", () => playSlot(this, slot, info.game));
    if (info.status === "used") {
      add(96, "Copy", () => this.copy(slot));
      add(150, "Save to file", () => this.toFile(slot));
    }
    add(120, "Backups", () => this.show({ name: "backups", slot }));
    if (info.status !== "empty")
      add(96, "Delete", () => this.askDelete(info), {
        danger: true,
        disabled: busy,
      });
  }

  /** The farmer as that save has him, hat and all. */
  private face(
    g: GameState,
    x: number,
    footY: number,
    id: string,
    scale: number,
  ): void {
    const look = dressedLook(g.look, g.wardrobe);
    const key = `save-face-${id}`;
    paintBody(
      this,
      `save-body-${id}`,
      look.body,
      personLookOf(look),
      look.hairStyle,
      key,
      g.wardrobe.worn !== undefined,
    );
    this.add
      .image(x, footY, key)
      .setOrigin(0.5, PLAYER_ORIGIN_Y)
      .setScale(scale);
    const hat = g.wardrobe.worn ? hatById(g.wardrobe.worn) : undefined;
    if (!hat) return;
    const cell = hatCell("down", 0, look.body);
    const ribbon = isGiftRibbon(hat.id);
    const tint = Phaser.Display.Color.HexStringToColor(
      wornColour(g.wardrobe, "hat") ?? "#ffffff",
    ).color;
    this.add
      .image(
        x,
        footY,
        ribbon ? ribbonHatKey(this, hat.id, hat.color, cell.key) : cell.key,
      )
      .setOrigin(0.5, PLAYER_ORIGIN_Y)
      .setScale(scale)
      .setFlipX(cell.flip)
      .setTint(ribbon ? 0xffffff : tint);
  }

  /** Another tab owns the saves: nothing may be written. */
  private blocked(): boolean {
    if (!tabGuard.blocked) return false;
    this.show(
      { name: "list" },
      "Another tab has the game. Nothing was changed.",
    );
    return true;
  }

  private copy(slot: number): void {
    if (this.blocked()) return;
    const to = freeSlot(browserKv);
    if (to === undefined)
      return this.show(this.view, "Every slot is used. Delete one first.");
    const r = copySlot(rawKv, slot, to);
    this.show(
      { name: "list" },
      r.ok
        ? `Copied to slot ${to}.`
        : "Could not store the copy. Nothing changed.",
    );
  }

  private toFile(slot: number): void {
    const r = exportSlot(slotStores(browserKv, slot), Date.now());
    if (!r.ok) return this.show(this.view, r.message);
    const view = this.view;
    void saveOut({ app: appSave, download }, r.filename, r.text).then(
      (line) => {
        if (this.scene.isActive() && this.view === view) this.show(view, line);
      },
    );
  }

  /** What a slot holds, in words, for a check before it is changed. */
  private nameOf(slot: number): string {
    const info = slotInfo(browserKv, slot);
    if (info.status === "used") {
      const d = describeSave(info.play);
      return `${d.farm} (slot ${slot}, ${d.date})`;
    }
    if (info.status === "newer")
      return `the newer-version save in slot ${slot}`;
    if (info.status === "broken") return `the unreadable save in slot ${slot}`;
    return `slot ${slot}`;
  }

  /**
   * Run an action that keeps a backup first. With no room for one, a further
   * check asks before going on without it.
   */
  private act(run: (force: boolean) => ActionResult, done: string): void {
    if (this.blocked()) return;
    const r = run(false);
    if (r.ok) return this.show({ name: "list" }, done);
    if (r.reason === "failed")
      return this.show({ name: "list" }, "That did not work. Nothing changed.");
    this.show({
      name: "confirm",
      title: "No room for a backup",
      lines: [
        "The browser's storage is full, so no backup can be kept.",
        "Go on anyway? This cannot be undone.",
        "Save to file first if you want to keep it.",
      ],
      yes: "Go on without",
      run: () => {
        const again = run(true);
        this.show(
          { name: "list" },
          again.ok ? done : "That did not work. Nothing changed.",
        );
      },
      back: { name: "list" },
    });
  }

  private askDelete(info: SlotInfo): void {
    const slot = info.slot;
    const name = this.nameOf(slot);
    this.show({
      name: "confirm",
      title: "Delete this save?",
      lines: [name, "A backup is kept: restore it from Backups."],
      yes:
        info.status === "used"
          ? `Delete ${farmTitle(info.play)}`
          : `Delete slot ${slot}`,
      run: () =>
        this.act(
          (force) => removeSave(rawKv, slot, Date.now(), force),
          `Deleted ${name}. It is under Backups.`,
        ),
      back: { name: "list" },
    });
  }

  private drawConfirm(v: Extract<View, { name: "confirm" }>): void {
    this.escape = () => this.show(v.back);
    this.title(v.title);
    v.lines.forEach((line, i) => this.text(48, 120 + i * 30, line));
    this.press(200, 300, 200, "Cancel", () => this.show(v.back));
    this.press(440, 300, 360, v.yes, v.run, { danger: true });
    // The safe answer is the one Enter gives.
    this.move(0, 0);
  }

  private drawBackups(slot: number): void {
    const back: View = { name: "list" };
    this.escape = () => this.show(back);
    this.title(`Backups of slot ${slot}`);
    const info = slotInfo(browserKv, slot);
    const busy = this.playing === slot;
    this.text(
      48,
      88,
      busy
        ? "This game is being played. Restore it from the title screen."
        : "Restoring keeps what is in the slot now as a new backup.",
      INK.inkSoft,
    );
    const list = listBackups(rawKv, slot);
    if (list.length === 0) this.text(48, 128, "No backups yet.");
    list.forEach((e, i) => {
      const y = 112 + i * 46;
      inset(this, 44, y, 872, 44);
      this.text(
        56,
        y + 10,
        `${BACKUP_NAMES[e.kind]}: ${e.farm ? `${e.farm} farm, ` : ""}${gameDate(e.day)}, ${gold(e.money)}`,
      );
      this.text(588, y + 10, when(e.at), INK.inkSoft);
      this.press(800, y + 2, 112, "Restore", () => this.askRestore(slot, e), {
        disabled: busy,
      });
    });
    if (info.status !== "empty")
      this.press(48, 476, 180, "Back up now", () => {
        if (this.blocked()) return;
        const r = keepBackup(rawKv, slot, "manual", Date.now());
        this.show(
          { name: "backups", slot },
          r.status === "kept"
            ? "Backup kept."
            : "No room for a backup. Nothing changed.",
        );
      });
    this.press(808, 476, 104, "Back", () => this.show(back));
  }

  private askRestore(slot: number, e: BackupEntry): void {
    const records = readBackup(rawKv, slot, e.id);
    const readable = [records?.resume, records?.night].some(
      (t) => t !== undefined && deserialize(t) !== undefined,
    );
    if (!readable)
      return this.show(this.view, "That backup could not be read.");
    const empty = slotInfo(browserKv, slot).status === "empty";
    const back: View = { name: "backups", slot };
    this.show({
      name: "confirm",
      title: "Restore this backup?",
      lines: [
        `Restore ${e.farm ? `${e.farm} farm, ` : ""}${gameDate(e.day)}, from ${when(e.at)}`,
        empty
          ? `into slot ${slot}, which is empty.`
          : `over ${this.nameOf(slot)}.`,
        ...(empty ? [] : ["What is there now is kept as a backup."]),
      ],
      yes: "Restore",
      run: () =>
        this.act(
          (force) => restoreBackup(rawKv, slot, e.id, Date.now(), force),
          `Restored into slot ${slot}.`,
        ),
      back,
    });
  }

  private pickFile(): void {
    this.picker?.remove();
    const input = document.createElement("input");
    this.picker = input;
    input.type = "file";
    // Android greys out a save whose folder or mail app does not call it JSON, so the
    // app offers every file and leaves the check to parseImport.
    if (!inApp) input.accept = ".json,application/json";
    input.style.display = "none";
    document.body.append(input);
    input.onchange = () => {
      const file = input.files?.[0];
      if (!file) return;
      if (file.size > MAX_IMPORT_BYTES)
        return this.show(this.view, "That file is too large to be a save.");
      void file.text().then((text) => {
        if (!this.scene.isActive()) return;
        const parsed = parseImport(text, file.size);
        if (!parsed.ok) return this.show(this.view, parsed.message);
        this.show({ name: "file", parsed, file: file.name });
      });
    };
    input.click();
  }

  /** What is in the chosen file, and where it can go. */
  private drawFile(parsed: Parsed, file: string): void {
    this.escape = () => this.show({ name: "list" });
    this.title("Load from file");
    const game =
      (parsed.resume ? deserialize(parsed.resume) : undefined) ?? parsed.game;
    const d = describeSave(game);
    this.text(48, 88, file, INK.inkSoft);
    inset(this, 44, 120, 872, 112);
    this.face(game, 90, 222, "file", 2.75);
    this.text(148, 140, `${d.farmer}, ${d.farm}`);
    this.text(148, 170, `${d.date}, ${gold(d.money)}`);
    if (d.played) this.text(448, 140, `Played ${d.played}`, INK.inkSoft);
    if (parsed.droppedResume)
      this.text(
        148,
        200,
        "The day in progress in it cannot be used.",
        INK.danger,
      );
    const free = freeSlot(browserKv);
    if (free !== undefined)
      this.press(148, 260, 320, `Put in free slot ${free}`, () =>
        this.act(
          (force) => putImport(rawKv, free, parsed, Date.now(), { force }),
          `Loaded into slot ${free}.`,
        ),
      );
    else this.text(148, 268, "Every slot is used.");
    this.press(484, 260, 240, "Replace a save...", () =>
      this.show({ name: "pick", parsed, file, page: 0 }),
    );
    this.press(808, 476, 104, "Cancel", () => this.show({ name: "list" }));
  }

  private drawPick(v: Extract<View, { name: "pick" }>): void {
    const back: View = { name: "file", parsed: v.parsed, file: v.file };
    this.escape = () => this.show(back);
    this.title("Replace which save?");
    const saves = allSlots(browserKv).filter(
      (s) => s.status !== "empty" && s.slot !== this.playing,
    );
    if (saves.length === 0)
      this.text(48, 100, "There is no save that can be replaced.");
    const pages = Math.max(1, Math.ceil(saves.length / PICKS));
    saves.slice(v.page * PICKS, (v.page + 1) * PICKS).forEach((s, i) => {
      this.press(48, 92 + i * 54, 864, this.nameOf(s.slot), () =>
        this.askReplace(s.slot, v.parsed, back),
      );
    });
    if (pages > 1) {
      this.press(
        48,
        476,
        96,
        "Back",
        () => this.show({ ...v, page: v.page - 1 }),
        { disabled: v.page === 0 },
      );
      this.press(
        160,
        476,
        96,
        "More",
        () => this.show({ ...v, page: v.page + 1 }),
        { disabled: v.page === pages - 1 },
      );
    }
    this.press(808, 476, 104, "Cancel", () => this.show(back));
  }

  private askReplace(slot: number, parsed: Parsed, back: View): void {
    const d = describeSave(parsed.game);
    const old = this.nameOf(slot);
    this.show({
      name: "confirm",
      title: "Replace this save?",
      lines: [
        `Replace ${old}`,
        `with ${d.farm} (${d.date}) from the file.`,
        "The old save is kept as a backup.",
      ],
      yes: "Replace",
      run: () =>
        this.act(
          (force) =>
            putImport(rawKv, slot, parsed, Date.now(), {
              replaceUsed: true,
              force,
            }),
          `Replaced slot ${slot}. The old save is under Backups.`,
        ),
      back,
    });
  }
}
