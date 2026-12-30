// The Lamplighter as one page of its own: a thin shell round the game's code. Play is
// `LanternGame`, drawing is `LanternArt` and `drawCabinetFrame`, sound is the game's
// audio engine. Here are only the cards, the input, what is saved and the Debug screen.
import { AUDIO, FONT_URL, MUSIC_ID, SHEET, SHEET_URL } from "virtual:assets";
import { CARD_GUARD, HOW_TO, SOFTER, SOUNDS } from "virtual:box";
import type Phaser from "phaser";
import { audio } from "../../../src/audio/engine";
import content from "../../../src/content/lamplighter.json";
import { cellRect } from "../../../src/core/artsheets";
import { DEFAULT_AUDIO } from "../../../src/core/audio";
import { defaultBindings } from "../../../src/core/bindings";
import {
  endlessPace,
  extendEndless,
  newEndless,
  newRun,
  parseRun,
  type Run,
} from "../../../src/core/lamplighter";
import {
  LAMPS,
  LANTERN_FIRST_LINE,
  lanternBoard,
  loadLanternBox,
  type LanternBox,
} from "../../../src/core/lanternbox";
import {
  BOX_PACE,
  LanternGame,
  type LanternEvent,
} from "../../../src/core/lanterngame";
import {
  drawCabinetFrame,
  LanternArt,
  PICTURE_H,
  PICTURE_W,
  TEXT_COLOUR,
  wordFont,
  type Word,
} from "../../../src/scenes/lantern-art";

const { rules, stretches, parts, pieces, paces } = content;
const SAVE = "lamplighter.";

type Page =
  "menu" | "howto" | "board" | "game" | "paused" | "over" | "won" | "debug";

// ---------------------------------------------------------------- Saved

// Storage can be refused for a page opened from disk.
function load(key: string): string | null {
  try {
    return localStorage.getItem(SAVE + key);
  } catch {
    return null;
  }
}
function store(key: string, value: string): void {
  try {
    localStorage.setItem(SAVE + key, value);
  } catch {
    // Nothing is kept then.
  }
}

function loadBox(): LanternBox {
  const text = load("box");
  if (text !== null)
    try {
      return loadLanternBox(JSON.parse(text));
    } catch {
      return loadLanternBox(undefined);
    }
  // What the first page of this kind kept.
  return loadLanternBox({
    standard: parseRun(load("run.standard"), LAMPS),
    easier: parseRun(load("run.easy"), LAMPS),
    best: Number(load("best.x1.12")),
    won: load("won") === "1",
  });
}

const box = loadBox();
let firstVisit = !box.seen;
box.seen = true;
const keep = () => store("box", JSON.stringify(box));
keep();

const copy = (run: Run): Run => ({
  ...run,
  taken: [...run.taken],
  moths: [...run.moths],
  lost: [...run.lost],
});

// ---------------------------------------------------------------- State

let game: LanternGame | null = null;
let page: Page = "menu";
let since = 0;
let newWin = false;
let newBest = false;
// A debug run: any stretch, nothing saved.
let debug = false;
let cannotLose = false;
let endlessHead = 0;
let debugPace = paces.find((p) => p.key === load("debugpace"))?.key ?? "normal";
const paceOf = () => paces.find((p) => p.key === debugPace)!;
const held = new Set<string>();
let pressed = false;

/** Keep the run being played (or the endless score), as the box in the game does. */
function keepGame(): void {
  if (!game || debug) return;
  const run = game.run;
  if (!run) {
    if (game.score > box.best) {
      box.best = game.score;
      newBest = true;
    }
    return keep();
  }
  const slot = run.easy ? "easier" : "standard";
  if (run.lamps >= LAMPS) {
    newWin ||= !box.won;
    box.won = true;
    box.clean ||= !run.easy && run.lost.length === 0;
    box[slot] = null;
  } else box[slot] = run.lives > 0 ? copy(run) : null;
  keep();
}

const speedOfGame = Object.getOwnPropertyDescriptor(
  LanternGame.prototype,
  "speed",
)!.get!;

/** A debug run goes at the chosen pace, and the endless road may start far on. */
function debugSpeed(g: LanternGame, head: number): void {
  const pace = paceOf().speed;
  Object.defineProperty(g, "speed", {
    configurable: true,
    get(): number {
      const own = (speedOfGame.call(g) as number) * (pace / BOX_PACE);
      if (!g.isEndless || !head) return own;
      const at = (d: number) =>
        endlessPace(d, rules.endlessTopPace, rules.endlessRampTiles);
      return (own * at(g.distance + head)) / at(g.distance);
    },
  });
}

// ---------------------------------------------------------------- Playing

function startLamps(fresh = false): void {
  const kept = fresh ? null : box[box.easy ? "easier" : "standard"];
  debug = false;
  newWin = false;
  game = LanternGame.lamps(kept ? copy(kept) : newRun(rules, box.easy));
  audio.sfx("lantern.lever");
  keepGame();
  show("game");
}

/** A debug run from a stretch, with full lives. */
function jumpTo(i: number): void {
  const easy = game?.run ? game.run.easy : box.easy;
  const run = newRun(rules, easy);
  run.lamps = Math.max(0, Math.min(LAMPS - 1, i));
  debug = true;
  game = LanternGame.lamps(run);
  debugSpeed(game, 0);
  audio.sfx("lantern.lever");
  show("game");
}

function startEndless(asDebug = false, head = 0): void {
  debug = asDebug;
  endlessHead = head;
  newBest = false;
  const seed = Math.floor(Math.random() * 1e9);
  game = LanternGame.endlessRoad(seed);
  if (head) {
    // The same road, laid as if this far had been run: the harder pieces join at once.
    const road = newEndless(seed, pieces, head);
    extendEndless(road, 60);
    Object.assign(game, { endless: road, level: road.level });
  }
  if (debug) debugSpeed(game, head);
  audio.sfx("lantern.lever");
  show("game");
}

function pause(): void {
  if (page !== "game") return;
  held.clear();
  pressed = false;
  show("paused");
}

function toMenu(): void {
  // Leaving in the air is a fall, as at the box in the game.
  game?.leave();
  keepGame();
  game = null;
  debug = false;
  show("menu");
}

function tick(g: LanternGame, dt: number): void {
  const safe = debug && cannotLose;
  const run = g.run;
  const before = run ? { lives: run.lives, lost: run.lost.length } : null;
  const events: LanternEvent[] = g.tick(dt, held.size > 0 || pressed, pressed);
  pressed = false;
  if (safe && run && before && events.includes("out")) {
    // The life is given back before anything shows it gone.
    run.lives = before.lives;
    run.lost.length = before.lost;
    g.lifeChange = { delta: 0, age: 9, oil: false };
    g.message = "";
    g.timer = 1;
  }
  for (const e of events) {
    if (safe && !run && e === "over") return startEndless(true, endlessHead);
    const sound = SOUNDS[e];
    if (sound) audio.sfx(sound, SOFTER[e]);
    art.happened(e, g);
    if (e === "save" || e === "over") keepGame();
    if (e === "over") show("over");
    if (e === "won") show("won");
  }
}

// ---------------------------------------------------------------- Screens

const byId = <T extends HTMLElement>(id: string) =>
  document.getElementById(id) as T;
const card = byId<HTMLDivElement>("card");
const stage = byId<HTMLDivElement>("stage");
const canvas = byId<HTMLCanvasElement>("picture");
const cabinet = byId<HTMLCanvasElement>("cabinet");
const words = byId<HTMLCanvasElement>("words");

type Choice = [string, () => void];

function button(label: string, act: () => void): HTMLButtonElement {
  const b = document.createElement("button");
  b.textContent = label;
  b.onclick = () => {
    if (
      (page === "over" || page === "won") &&
      performance.now() - since < CARD_GUARD
    )
      return;
    audio.sfx("ui.click");
    b.blur();
    act();
  };
  return b;
}

function open(title: string, body: string, choices: Choice[]): void {
  card.innerHTML = `<h1>${title}</h1>${body}`;
  card.classList.remove("wide");
  for (const [label, act] of choices) card.append(button(label, act));
  card.hidden = false;
  card.scrollTop = 0;
  focusButton(0);
}

const buttons = () => [...card.querySelectorAll("button")];

function focusButton(i: number): void {
  buttons()[i]?.focus({ preventScroll: true });
}

function moveFocus(step: number): void {
  const all = buttons();
  if (!all.length) return;
  const at = all.indexOf(document.activeElement as HTMLButtonElement);
  const next = at < 0 ? 0 : (at + step + all.length) % all.length;
  all[next]!.focus();
  audio.sfx("ui.move");
}

function chooseFocused(): void {
  const at = document.activeElement;
  if (at instanceof HTMLButtonElement && card.contains(at)) at.click();
  else buttons()[0]?.click();
}

function table(): string {
  const rows = lanternBoard(box.best);
  const half = Math.ceil(rows.length / 2);
  const column = (list: typeof rows) =>
    `<table>${list
      .map(
        (r) =>
          `<tr class="${r.you ? "you" : ""}"><td>${r.name}</td><td>${r.score}</td></tr>`,
      )
      .join("")}</table>`;
  return `<div class="board">${column(rows.slice(0, half))}${column(rows.slice(half))}</div>`;
}

/** What happened in a run of the lamps, in a few lines the player can pass on. */
function summary(r: Run): string {
  const where = [...new Set(r.lost)]
    .sort((a, b) => a - b)
    .map((s) => {
      const n = r.lost.filter((x) => x === s).length;
      return `stretch ${s + 1}${n > 1 ? ` x${n}` : ""}`;
    });
  const pace = debug ? paceOf() : paces.find((p) => p.speed === BOX_PACE)!;
  return `<p class="summary">Reached stretch ${Math.min(r.lamps + 1, LAMPS)} of ${LAMPS}.<br>
    Lives lost: ${r.lost.length}${where.length ? ` (${where.join(", ")})` : ""}.<br>
    Moths found: ${r.moths.length} of ${parts.length * rules.partMoths}.<br>
    Pace: ${pace.name}. ${r.easy ? "Easier" : "Standard"} setting.${debug ? " Debug run." : ""}</p>`;
}

function menuCard(): void {
  const run = box[box.easy ? "easier" : "standard"];
  const line = firstVisit
    ? LANTERN_FIRST_LINE
    : run
      ? `Lamps lit: ${run.lamps} of ${LAMPS}. Lives: ${run.lives}.`
      : "Carry the flame and light twelve lamps.";
  open("The Lamplighter", `<p>${line}</p>`, [
    [
      run ? "The twelve lamps: go on" : "The twelve lamps: start",
      () => startLamps(),
    ],
    [
      `Easier setting: ${box.easy ? "on" : "off"}`,
      () => {
        box.easy = !box.easy;
        firstVisit = false;
        keep();
        show("menu");
        focusButton(1);
      },
    ],
    ["The endless road", () => show("board")],
    ["How to play", () => show("howto")],
    ["Debug", debugMenu],
  ]);
}

function overCard(g: LanternGame): void {
  const run = g.run;
  if (!run) {
    const head = endlessHead;
    const asDebug = debug;
    open(
      `Score ${g.score}`,
      `<p>${g.distance} paces, ${g.endlessOil} oil, ${g.endlessMoths} moths.${newBest ? " Your best yet." : ""}</p>${table()}`,
      [
        ["Again", () => startEndless(asDebug, head)],
        ["Back to the box", toMenu],
      ],
    );
    return;
  }
  const at = run.lamps;
  const choices: Choice[] = [
    ["Start again from the first lamp", () => startLamps(true)],
    ["Back to the box", toMenu],
  ];
  if (debug) choices.unshift(["Same stretch again", () => jumpTo(at)]);
  open(
    "The flame is out",
    `<p>All lives are gone. You lit ${at} of ${LAMPS} lamps.</p>${summary(run)}`,
    choices,
  );
}

function wonCard(g: LanternGame): void {
  open(
    "All twelve lamps are lit",
    `<p>${newWin ? "Korvi will hear of this. Look in your mailbox tomorrow." : "The whole road is bright again."}</p>${summary(g.run!)}`,
    [
      ["Back to the box", toMenu],
      ["The endless road", () => startEndless(debug)],
    ],
  );
}

function show(next: Page): void {
  if (next !== page) since = performance.now();
  page = next;
  byId("pause").hidden = page !== "game";
  (document.activeElement as HTMLElement | null)?.blur();
  if (page === "game") {
    card.hidden = true;
  } else if (page === "menu") menuCard();
  else if (page === "howto")
    open("How to play", HOW_TO.map((l) => `<p>${l}</p>`).join(""), [
      ["Back", toMenu],
    ]);
  else if (page === "board")
    open(
      "The endless road",
      `<p>One flame. The villagers have tried it.</p>${table()}`,
      [
        ["Start", () => startEndless()],
        ["Back", toMenu],
      ],
    );
  else if (page === "paused")
    open("Paused", "", [
      ["Go on", () => show("game")],
      ["Back to the box", toMenu],
      ["Debug", debugMenu],
    ]);
  else if (page === "over") overCard(game!);
  else if (page === "won") wonCard(game!);
}

// ---------------------------------------------------------------- Debug

function paceRow(): HTMLDivElement {
  const row = document.createElement("div");
  row.className = "paces";
  row.innerHTML = "<span>Pace</span>";
  for (const p of paces) {
    const b = button(p.name, () => {
      debugPace = p.key;
      store("debugpace", p.key);
      for (const other of row.querySelectorAll("button"))
        other.className = other === b ? "on" : "";
      // A debug run under way takes the new pace when it goes on.
      if (debug && game) debugSpeed(game, endlessHead);
    });
    b.className = p.key === debugPace ? "on" : "";
    row.append(b);
  }
  return row;
}

let debugFrom: Page = "menu";

/** Any stretch or the endless road, from the menu, a pause or in play. */
function debugMenu(): void {
  if (page !== "debug") debugFrom = page;
  held.clear();
  pressed = false;
  page = "debug";
  byId("pause").hidden = true;
  open(
    "Debug",
    "<p>Nothing here touches your saved run or best scores.</p>",
    [],
  );
  card.classList.add("wide");
  card.append(paceRow());
  const switches = document.createElement("div");
  switches.className = "paces";
  switches.innerHTML = `<label><input type="radio" name="lose" ${cannotLose ? "" : "checked"}> Lose lives as normal</label>
    <label><input type="radio" name="lose" id="safe" ${cannotLose ? "checked" : ""}> Cannot lose</label>`;
  switches.onchange = () => {
    cannotLose = byId<HTMLInputElement>("safe").checked;
  };
  card.append(switches);
  parts.forEach((part, p) => {
    const title = document.createElement("p");
    title.innerHTML = `<b>${part.name}</b>`;
    const grid = document.createElement("div");
    grid.className = "grid";
    for (let n = 0; n < rules.partSize; n++) {
      const i = p * rules.partSize + n;
      const b = button(`${i + 1}. ${stretches[i]!.name}`, () => jumpTo(i));
      const idea = document.createElement("small");
      idea.textContent = stretches[i]!.hint;
      b.append(idea);
      grid.append(b);
    }
    card.append(title, grid);
  });
  const road = document.createElement("div");
  road.className = "grid";
  road.append(
    button("Endless road from 0", () => startEndless(true)),
    button("Endless road at top speed", () =>
      startEndless(true, rules.endlessRampTiles),
    ),
    button("Back", closeDebug),
  );
  card.append(road);
  card.scrollTop = 0;
}

function closeDebug(): void {
  if (debugFrom === "game" || debugFrom === "paused") show("game");
  else toMenu();
}

// ---------------------------------------------------------------- Input

/** Esc and Start: pause, go back a page. */
function back(): void {
  if (page === "game") pause();
  else if (page === "paused") show("game");
  else if (page === "debug") closeDebug();
  else if (page !== "menu") toMenu();
}

const keys = defaultBindings();
const jump = new Set([
  "Space",
  "ArrowUp",
  "KeyW",
  keys.moveUp!,
  keys.use!,
  keys.action!,
]);
const choose = new Set(["Enter", "Space", keys.use!, keys.action!]);
const prev = new Set(["ArrowUp", "ArrowLeft", keys.moveUp!, keys.moveLeft!]);
const next = new Set([
  "ArrowDown",
  "ArrowRight",
  keys.moveDown!,
  keys.moveRight!,
]);

// First, so the first press has woken the sound before it is acted on.
audio.attach(window);

addEventListener("keydown", (e) => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.code === "Tab") return;
  if (page === "game" || jump.has(e.code) || choose.has(e.code))
    e.preventDefault();
  if (e.repeat) return;
  if (e.code === "Escape") return back();
  if (e.code === "KeyM") return toggleMute();
  if (page === "game") {
    if (e.code === "KeyP") return pause();
    if ((e.code === "KeyN" || e.code === "KeyB") && game?.run) {
      const lit = game.phase === "lit" ? 1 : 0;
      return jumpTo(game.run.lamps - lit + (e.code === "KeyN" ? 1 : -1));
    }
    if (!jump.has(e.code)) return;
    held.add(e.code);
    pressed = true;
  } else if (prev.has(e.code)) moveFocus(-1);
  else if (next.has(e.code)) moveFocus(1);
  else if (choose.has(e.code)) chooseFocused();
});
// A focused button also clicks on the release of Space; the press has done it.
addEventListener("keyup", (e) => {
  if (choose.has(e.code)) e.preventDefault();
  held.delete(e.code);
});
stage.addEventListener("pointerdown", (e) => {
  e.preventDefault();
  (document.activeElement as HTMLElement | null)?.blur();
  if (page !== "game") return;
  held.add(`pointer${e.pointerId}`);
  pressed = true;
});
for (const type of ["pointerup", "pointercancel"] as const)
  addEventListener(type, (e) => held.delete(`pointer${e.pointerId}`));
addEventListener("contextmenu", (e) => e.preventDefault());
const lost = () => {
  held.clear();
  pause();
};
addEventListener("blur", lost);
document.addEventListener("visibilitychange", () => {
  if (document.hidden) lost();
});
addEventListener("pagehide", () => {
  game?.leave(false);
  keepGame();
});

let padWas = new Set<number>();
/** One button does it all on a gamepad too; Start pauses. */
function readPad(): void {
  const down = new Set<number>();
  for (const pad of navigator.getGamepads?.() ?? [])
    pad?.buttons.forEach((b, i) => b.pressed && down.add(i));
  const newly = (i: number) => down.has(i) && !padWas.has(i);
  if ([0, 9, 12].some(newly)) audio.unlock();
  if (page === "game") {
    if ([0, 1, 2, 3, 12].some(newly)) pressed = true;
    if ([0, 1, 2, 3, 12].some((i) => down.has(i))) held.add("pad");
    else held.delete("pad");
  } else {
    held.delete("pad");
    if (newly(12)) moveFocus(-1);
    if (newly(13)) moveFocus(1);
    if (newly(0)) chooseFocused();
  }
  if (newly(9)) back();
  padWas = down;
}

// ---------------------------------------------------------------- Sound

let muted = load("muted") === "1";

function applyMute(): void {
  audio.applySettings({ ...DEFAULT_AUDIO, muted });
  byId("mute").textContent = muted ? "Sound off" : "Sound on";
}
function toggleMute(): void {
  muted = !muted;
  store("muted", muted ? "1" : "0");
  applyMute();
}

// The engine reads its files through the desktop wrapper's bridge when there is one:
// here the bridge hands out what is embedded, and silence for the rest of the game's sounds.
const SILENCE =
  "UklGRiYAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YQIAAAAAAA==";
const bytes = (b64: string): ArrayBuffer =>
  Uint8Array.from(atob(b64), (c) => c.charCodeAt(0)).buffer;
Object.assign(window, {
  elderAudio: {
    read: (rel: string) => Promise.resolve(bytes(AUDIO[rel] ?? SILENCE)),
  },
});

// ---------------------------------------------------------------- Pictures

/** The few texture calls `LanternArt` makes, over plain canvases. */
const textures = new Map<string, HTMLCanvasElement>();
const scene = {
  textures: {
    exists: (key: string) => textures.has(key),
    get: (key: string) => ({ getSourceImage: () => textures.get(key)! }),
    remove: (key: string) => textures.delete(key),
    createCanvas: (key: string) => {
      textures.set(key, canvas);
      return { getContext: () => canvas.getContext("2d")!, refresh() {} };
    },
  },
} as unknown as Phaser.Scene;
let art: LanternArt;

async function loadPictures(): Promise<void> {
  const sheet = new Image();
  sheet.src = SHEET_URL;
  await sheet.decode();
  SHEET.names.forEach((key, i) => {
    const r = cellRect(i, SHEET.cell, sheet.width);
    const [w = r.w, h = r.h] = SHEET.sizes?.[key] ?? [];
    const cell = document.createElement("canvas");
    cell.width = w;
    cell.height = h;
    cell.getContext("2d")!.drawImage(sheet, r.x, r.y, w, h, 0, 0, w, h);
    textures.set(key, cell);
  });
}

async function loadFont(): Promise<void> {
  try {
    const face = new FontFace("Jersey 10", `url(${FONT_URL})`);
    document.fonts.add(await face.load());
  } catch {
    // Fall back to monospace.
  }
}

/** The picture at a whole number of screen pixels, in its cabinet. */
function layout(): void {
  const dpr = devicePixelRatio || 1;
  const width = innerWidth * dpr;
  const height = innerHeight * dpr;
  const room = Math.min((width - 16) / PICTURE_W, (height - 16) / PICTURE_H);
  const k = room >= 1 ? Math.floor(room) : room;
  const w = PICTURE_W * k;
  const h = PICTURE_H * k;
  canvas.style.width = `${w / dpr}px`;
  canvas.style.height = `${h / dpr}px`;
  words.width = Math.round(w);
  words.height = Math.round(h);
  words.style.width = canvas.style.width;
  words.style.height = canvas.style.height;
  cabinet.width = width;
  cabinet.height = height;
  const ctx = cabinet.getContext("2d")!;
  const graphics = {
    clear: () => ctx.clearRect(0, 0, width, height),
    fillStyle(colour: number) {
      ctx.fillStyle = `#${colour.toString(16).padStart(6, "0")}`;
      return graphics;
    },
    fillRect(x: number, y: number, bw: number, bh: number) {
      ctx.fillRect(x, y, bw, bh);
      return graphics;
    },
  };
  // The corner buttons sit inside the picture, clear of its frame.
  const corner = byId("corner");
  corner.style.top = `${(height - h) / 2 / dpr + 6}px`;
  corner.style.right = `${(width - w) / 2 / dpr + 6}px`;
  const margin = Math.min((width - w) / 2, (height - h) / 2);
  drawCabinetFrame(
    graphics as unknown as Phaser.GameObjects.Graphics,
    Math.round((width - w) / 2),
    Math.round((height - h) / 2),
    w,
    h,
    Math.min(28, Math.max(4, margin)),
  );
}

/** The words on the picture, at the screen's own resolution, on a canvas over it. */
function paintWords(list: Word[]): void {
  const ctx = words.getContext("2d")!;
  const k = words.width / PICTURE_W;
  ctx.clearRect(0, 0, words.width, words.height);
  ctx.font = wordFont(k);
  ctx.fillStyle = TEXT_COLOUR;
  for (const word of list) {
    ctx.textAlign = word.align;
    ctx.fillText(word.text, word.x * k, word.y * k);
  }
}

// ---------------------------------------------------------------- Start

let lastTime = 0;
function frame(now: number): void {
  const dt = Math.max(0, Math.min(50, now - lastTime)) / 1000;
  lastTime = now;
  readPad();
  if (page === "game" && game) tick(game, dt);
  const still = page === "paused" || page === "debug";
  paintWords(art.draw(game, still ? 0 : dt, page !== "game"));
  requestAnimationFrame(frame);
}

async function start(): Promise<void> {
  await Promise.all([loadPictures(), loadFont()]);
  art = new LanternArt(scene);
  if (matchMedia("(pointer: coarse)").matches) art.press = "Tap";
  byId("pause").onclick = pause;
  byId("debug").onclick = () => {
    byId("debug").blur();
    debugMenu();
  };
  byId("mute").onclick = () => {
    byId("mute").blur();
    toggleMute();
  };
  applyMute();
  audio.setMusic(MUSIC_ID);
  addEventListener("resize", layout);
  layout();
  show("menu");
  requestAnimationFrame(frame);

  // For the browser check.
  Object.assign(window, {
    lamplighterSkip: () => game?.skipToLamp(),
    lamplighter: () => ({
      page,
      debug,
      phase: game?.phase,
      x: game?.hero.x,
      y: game?.hero.y,
      lamps: game?.run?.lamps,
      lives: game?.run?.lives,
      endless: !!game?.isEndless,
      speed: game?.speed,
      pictures: textures.size - 1,
      audio: {
        state: audio.state,
        loaded: audio.loaded,
        errors: audio.errors,
        music: audio.currentMusic,
        log: audio.events.map((e) => e.id),
      },
      files: Object.keys(AUDIO),
    }),
  });
}
void start();
