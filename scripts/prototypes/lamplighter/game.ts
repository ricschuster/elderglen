// The Lamplighter, a standalone prototype (note 157). Drawing, input, sound and
// the screens. The rules are in src/core/lamplighter.ts.
import content from "../../../src/content/lamplighter.json";
import {
  HERO_HEIGHT,
  PLATFORM_WIDTH,
  STEP,
  buildStretch,
  endlessPace,
  endlessScore,
  extendEndless,
  fallen,
  flameOut,
  lampX,
  lightLamp,
  mothsInPart,
  moverLeft,
  newEndless,
  newHero,
  newRun,
  parseRun,
  stepHero,
  takeMoth,
  takeOil,
  type Endless,
  type Hero,
  type Level,
  type Run,
  type Tuning,
} from "../../../src/core/lamplighter";

const { rules, stretches, parts, pieces, board } = content;
const W = 384;
const H = 216;
const TILE = 14;
const HERO_SCREEN = 84;
const GROUND = 160;
const SAVE = "lamplighter.";

// Storage can be refused for a page opened from disk.
function load(key: string): string | null {
  try {
    return localStorage.getItem(SAVE + key);
  } catch {
    return null;
  }
}
function store(key: string, value: string | null): void {
  try {
    if (value === null) localStorage.removeItem(SAVE + key);
    else localStorage.setItem(SAVE + key, value);
  } catch {
    // Nothing is kept then.
  }
}

// The sliders are only there with ?dev in the address.
const DEV = new URLSearchParams(location.search).has("dev");

const tuning: Tuning = { ...content.tuning };
try {
  if (!DEV) throw new Error("built in numbers");
  const saved = JSON.parse(load("tuning") ?? "{}") as Record<string, unknown>;
  for (const k of Object.keys(tuning) as (keyof Tuning)[])
    if (typeof saved[k] === "number") tuning[k] = saved[k] as number;
} catch {
  // Keep the built in numbers.
}

// ---------------------------------------------------------------- State

type Screen = "menu" | "ready" | "play" | "out" | "lit" | "over" | "won";

let screen: Screen = "menu";
let paused = false;
// A debug run: any stretch, nothing saved.
let debug = false;
let cannotLose = false;
let endlessHead = 0;
let level: Level = buildStretch(stretches[0]!.road);
let hero: Hero = newHero();
let run: Run = newRun(rules, false);
let endless: Endless | null = null;
let endlessOil = 0;
let endlessMoths = 0;
let oilSeen = 0;
let mothSeen = 0;
let timer = 0;
let clock = 0;
let message = "";
const PACES = content.paces;
let paceKey = load("pace.v2") ?? "normal";
const pace = () => PACES.find((p) => p.key === paceKey) ?? PACES[1]!;
// An endless run keeps the pace it started with, so its best is honest.
let endlessRunPace = pace();
// Bests are kept by speed, so a renamed pace cannot inherit a slower score.
const bestKey = (speed: number) => (speed === 1 ? "best" : `best.x${speed}`);
const bestAt = (speed: number) => Number(load(bestKey(speed))) || 0;
let lifeFx = { delta: 0, age: 9, oil: false };
let floats: { x: number; y: number; text: string; age: number }[] = [];
let puffs: { x: number; y: number; vx: number; vy: number; age: number }[] = [];
let squash = 0;

const slot = (easy: boolean) => (easy ? "run.easy" : "run.standard");
const saved = (easy: boolean) => parseRun(load(slot(easy)), stretches.length);
const save = () => {
  if (!debug && !endless) store(slot(run.easy), JSON.stringify(run));
};
const distance = () => Math.max(0, Math.floor(hero.x - 2));
const score = () => endlessScore(hero.x - 2, endlessOil, endlessMoths, rules);
const partOf = (stretch: number) => Math.floor(stretch / rules.partSize);
const paceNow = () =>
  endless
    ? endlessRunPace.speed *
      endlessPace(
        distance() + endlessHead,
        rules.endlessTopPace,
        rules.endlessRampTiles,
      )
    : pace().speed * (run.easy ? rules.easyPace : 1);
const windScale = () => (!endless && run.easy ? rules.easyWind : 1);

// ---------------------------------------------------------------- Sound

let audio: AudioContext | null = null;
let muted = load("muted") === "1";

function tone(
  from: number,
  to: number,
  seconds: number,
  type: OscillatorType = "triangle",
  volume = 0.08,
  delay = 0,
): void {
  if (muted || !audio) return;
  const at = audio.currentTime + delay;
  const osc = audio.createOscillator();
  const gain = audio.createGain();
  osc.type = type;
  osc.frequency.setValueAtTime(from, at);
  osc.frequency.exponentialRampToValueAtTime(to, at + seconds);
  gain.gain.setValueAtTime(volume, at);
  gain.gain.exponentialRampToValueAtTime(0.001, at + seconds);
  osc.connect(gain).connect(audio.destination);
  osc.start(at);
  osc.stop(at + seconds);
}

const sounds = {
  jump: () => tone(260, 440, 0.09),
  land: () => tone(150, 70, 0.07, "sine", 0.12),
  oil: () => tone(880, 1320, 0.12, "sine"),
  moth: () =>
    [1047, 1319, 1568].forEach((f, i) =>
      tone(f, f, 0.14, "sine", 0.06, i * 0.07),
    ),
  out: () => tone(200, 60, 0.45, "sawtooth", 0.05),
  lamp: () =>
    [523, 659, 784, 1047].forEach((f, i) =>
      tone(f, f, 0.35, "triangle", 0.07, i * 0.11),
    ),
  life: () =>
    [659, 988].forEach((f, i) =>
      tone(f, f, 0.2, "square", 0.04, 0.1 + i * 0.12),
    ),
};

function wakeAudio(): void {
  try {
    audio ??= new AudioContext();
    if (audio.state === "suspended") void audio.resume();
  } catch {
    audio = null;
  }
}

// ---------------------------------------------------------------- Input

const downBy = new Set<string>();
let pressed = false;

function press(source: string): void {
  wakeAudio();
  downBy.add(source);
  if (paused) return;
  if (screen === "play" || screen === "ready") pressed = true;
}
function release(source: string): void {
  downBy.delete(source);
}

const byId = <T extends HTMLElement>(id: string) =>
  document.getElementById(id) as T;
const card = byId<HTMLDivElement>("card");
const panel = byId<HTMLDivElement>("panel");
const stage = byId<HTMLDivElement>("stage");
const canvas = document.querySelector("canvas")!;
const ctx = canvas.getContext("2d")!;

const JUMP_KEYS = ["Space", "ArrowUp", "KeyW"];
addEventListener("keydown", (e) => {
  const inPlay = card.hidden && screen !== "menu" && !endless;
  if (e.code === "KeyT") togglePanel();
  else if ((e.code === "KeyN" || e.code === "KeyB") && inPlay) {
    const lit = screen === "lit" ? 1 : 0;
    jumpTo(run.lamps - lit + (e.code === "KeyN" ? 1 : -1));
  } else if (e.code === "KeyM") toggleMute();
  else if (e.code === "Escape" || e.code === "KeyP") openMenu();
  else if (JUMP_KEYS.includes(e.code)) {
    // On a card, Space and Enter work the button that has the focus.
    if (!card.hidden && e.code === "Space") return;
    e.preventDefault();
    if (!e.repeat) press(e.code);
  }
});
addEventListener("keyup", (e) => release(e.code));
stage.addEventListener("pointerdown", (e) => {
  e.preventDefault();
  (document.activeElement as HTMLElement | null)?.blur();
  press(`pointer${e.pointerId}`);
});
for (const type of ["pointerup", "pointercancel"] as const)
  addEventListener(type, (e) => release(`pointer${e.pointerId}`));
addEventListener("contextmenu", (e) => e.preventDefault());
addEventListener("blur", () => downBy.clear());
document.addEventListener("visibilitychange", () => {
  if (document.hidden && (screen === "play" || screen === "ready")) openMenu();
});

let padDown = false;
let padMenu = false;
function readPad(): void {
  const pads = navigator.getGamepads?.() ?? [];
  let jump = false;
  let start = false;
  for (const p of pads) {
    if (!p) continue;
    if ([0, 1, 2, 3, 12].some((i) => p.buttons[i]?.pressed)) jump = true;
    if (p.buttons[9]?.pressed) start = true;
  }
  if (jump && !padDown) {
    if (card.hidden) press("pad");
    else (card.querySelector("button") as HTMLButtonElement | null)?.click();
  }
  if (!jump && padDown) release("pad");
  if (start && !padMenu) openMenu();
  padDown = jump;
  padMenu = start;
}

// ---------------------------------------------------------------- Screens

type Choice = [string, () => void];

function show(title: string, body: string, choices: Choice[]): void {
  card.innerHTML = `<h1>${title}</h1>${body}`;
  card.classList.remove("wide");
  for (const [label, act] of choices) {
    const b = document.createElement("button");
    b.textContent = label;
    b.onclick = () => {
      wakeAudio();
      b.blur();
      act();
    };
    card.append(b);
  }
  card.hidden = false;
  card.querySelector("button")?.focus();
}

/** The one simple choice: how fast everything goes. */
function paceRow(): HTMLDivElement {
  const row = document.createElement("div");
  row.className = "paces";
  row.innerHTML = "<span>Pace</span>";
  for (const p of PACES) {
    const b = document.createElement("button");
    b.textContent = p.name;
    b.dataset.pace = p.key;
    b.className = p.key === pace().key ? "on" : "";
    b.onclick = () => {
      paceKey = p.key;
      store("pace.v2", p.key);
      b.blur();
      for (const other of document.querySelectorAll<HTMLElement>("[data-pace]"))
        other.className = other.dataset.pace === p.key ? "on" : "";
      const bestLine = document.getElementById("best");
      if (bestLine) bestLine.textContent = String(bestAt(p.speed));
    };
    row.append(b);
  }
  return row;
}

// ---------------------------------------------------------------- Debug

function button(label: string, act: () => void): HTMLButtonElement {
  const b = document.createElement("button");
  b.textContent = label;
  b.onclick = () => {
    wakeAudio();
    b.blur();
    act();
  };
  return b;
}

/** Any stretch or the endless road, from the menu, a pause or in play. */
function debugMenu(): void {
  const from = screen;
  if (from !== "menu") paused = true;
  downBy.clear();
  show(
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
    button("Back", () => {
      if (from === "menu" || from === "over" || from === "won") mainMenu();
      else {
        paused = false;
        hide();
      }
    }),
  );
  card.append(road);
  card.scrollTop = 0;
}

/** Starts a debug run at a stretch, with full lives. */
function jumpTo(i: number): void {
  const easy = !endless && run.easy;
  endless = null;
  debug = true;
  run = newRun(rules, easy);
  run.lamps = Math.max(0, Math.min(stretches.length - 1, i));
  startStretch();
}
const hide = () => {
  card.hidden = true;
};

function mainMenu(): void {
  screen = "menu";
  paused = false;
  endless = null;
  debug = false;
  const choice = (easy: boolean): Choice => {
    const r = saved(easy);
    const name = easy ? "Twelve lamps, easier" : "Twelve lamps";
    return [
      r ? `${name}: go on (lamps ${r.lamps}, lives ${r.lives})` : name,
      () => startLamps(easy, r),
    ];
  };
  const choices: Choice[] = [
    choice(false),
    choice(true),
    ["The endless road", () => startEndless()],
  ];
  if (saved(false) || saved(true))
    choices.push([
      "Forget saved lamps",
      () => {
        store(slot(false), null);
        store(slot(true), null);
        mainMenu();
      },
    ]);
  show(
    "The Lamplighter",
    `<p>Carry the flame. Tap to jump, hold to jump further.</p>
     <p>Space, Up, click, touch or a gamepad button.</p>
     <p>Oil: every ${rules.oilForLife} drops is one more life.</p>
     <p>Moths: catch all 3 of a part for one more life at once. On the endless road they are points.</p>
     <p>Best on the endless road: <b id="best">${bestAt(pace().speed)}</b></p>`,
    [...choices, ["Debug", debugMenu]],
  );
  card.querySelector("h1")!.after(paceRow());
}

function openMenu(): void {
  if (screen === "menu") {
    if (card.querySelector(".grid")) mainMenu();
    return;
  }
  if (paused) {
    paused = false;
    hide();
    return;
  }
  if (screen === "over" || screen === "won") return;
  paused = true;
  downBy.clear();
  show("Paused", "", [
    [
      "Go on",
      () => {
        paused = false;
        hide();
      },
    ],
    ["Debug", debugMenu],
    ["Leave", mainMenu],
  ]);
  card.append(paceRow());
}

function startLamps(easy: boolean, from: Run | null): void {
  endless = null;
  debug = false;
  run = from ?? newRun(rules, easy);
  save();
  startStretch();
}

function startStretch(): void {
  level = buildStretch(stretches[run.lamps]!.road);
  hero = newHero();
  // Oil and moths caught before stay caught.
  const mine = (list: string[]) =>
    list
      .filter((k) => k.startsWith(`${run.lamps}:`))
      .map((k) => Number(k.split(":")[1]));
  hero.got = mine(run.taken);
  hero.moths = mine(run.moths);
  oilSeen = hero.got.length;
  mothSeen = hero.moths.length;
  const part = partOf(run.lamps);
  message = stretches[run.lamps]!.hint;
  if (run.lamps % rules.partSize === 0)
    message = `${parts[part]!.name}. ${message}`;
  ready(1.4);
}

function startEndless(asDebug = false, head = 0): void {
  debug = asDebug;
  endlessHead = head;
  endlessRunPace = pace();
  endless = newEndless(Math.floor(Math.random() * 1e9), pieces, head);
  extendEndless(endless, 60);
  level = endless.level;
  hero = newHero();
  endlessOil = endlessMoths = oilSeen = mothSeen = 0;
  message = "One flame. How far can you go?";
  ready(1.2);
}

function ready(seconds: number): void {
  screen = "ready";
  paused = false;
  timer = seconds;
  puffs = [];
  floats = [];
  lifeFx.age = 9;
  pressed = false;
  hide();
}

function goOut(): void {
  screen = "out";
  timer = 1;
  if (!endless && !(debug && cannotLose)) {
    // The life goes now, so the count changes while the smoke is up.
    flameOut(run);
    lifeFx = { delta: -1, age: 0, oil: false };
    message =
      run.lives > 0
        ? `-1. ${run.lives} ${run.lives === 1 ? "life" : "lives"} left.`
        : "-1. No lives left.";
    timer = 2;
    save();
  } else message = "";
  sounds.out();
  for (let i = 0; i < 14; i++)
    puffs.push({
      x: hero.x + 0.3,
      y: Math.max(hero.y, -1) + 1,
      vx: (Math.random() - 0.5) * 1.5,
      vy: 0.6 + Math.random() * 1.8,
      age: -Math.random() * 0.25,
    });
}

function afterOut(): void {
  if (endless) {
    if (debug && cannotLose) return startEndless(true, endlessHead);
    return endlessOver();
  }
  if ((debug && cannotLose) || run.lives > 0) return startStretch();
  screen = "over";
  const told = summary(run);
  const at = run.lamps;
  const easy = run.easy;
  const again: Choice[] = [
    [
      "Start again from the first lamp",
      () => {
        run = newRun(rules, easy);
        save();
        startStretch();
      },
    ],
    ["Leave", mainMenu],
  ];
  if (debug) again.unshift(["Same stretch again", () => jumpTo(at)]);
  // The lost run is over at once, also if the page is closed now.
  if (!debug) store(slot(easy), null);
  show("The flame is out", `<p>All lives are gone.</p>${told}`, again);
}

/** What happened in a run, in a few lines the player can pass on. */
function summary(r: Run): string {
  const where = [...new Set(r.lost)]
    .sort((a, b) => a - b)
    .map((s) => {
      const n = r.lost.filter((x) => x === s).length;
      return `stretch ${s + 1}${n > 1 ? ` x${n}` : ""}`;
    });
  const reached = Math.min(r.lamps + 1, stretches.length);
  return `<p class="summary">Reached stretch ${reached} of ${stretches.length}.<br>
    Lives lost: ${r.lost.length}${where.length ? ` (${where.join(", ")})` : ""}.<br>
    Moths found: ${r.moths.length} of ${parts.length * rules.partMoths}.<br>
    Pace: ${pace().name}. ${r.easy ? "Easier" : "Standard"} setting.${debug ? " Debug run." : ""}</p>`;
}

function endlessOver(): void {
  screen = "over";
  const s = score();
  const key = endlessRunPace.speed;
  const isBest = !debug && s > bestAt(key);
  if (isBest) store(bestKey(key), String(s));
  const best = isBest ? s : bestAt(key);
  const head = endlessHead;
  const wasDebug = debug;
  const rows = [
    ...board.map((b) => ({ ...b })),
    { name: "You (best)", score: best },
  ]
    .sort((a, b) => b.score - a.score)
    .map(
      (r) =>
        `<tr class="${r.name.startsWith("You") ? "you" : ""}"><td>${r.name}</td><td>${r.score}</td></tr>`,
    )
    .join("");
  show(
    `Score ${s}`,
    `<p>${distance()} paces, ${endlessOil} oil, ${endlessMoths} moths. Pace: ${endlessRunPace.name}.${isBest ? " Your best yet." : ""}</p><table>${rows}</table>`,
    [
      ["Again", () => startEndless(wasDebug, head)],
      ["Leave", mainMenu],
    ],
  );
  card.querySelector(".you")?.scrollIntoView({ block: "nearest" });
  card.scrollTop = 0;
}

function lampReached(): void {
  screen = "lit";
  timer = 2.2;
  sounds.lamp();
  const before = run.lives;
  const end = lightLamp(run, rules, stretches.length);
  message = `Lamp ${run.lamps} of ${stretches.length} is lit.`;
  if (end) {
    const moths = mothsInPart(run, rules, end.part);
    if (end.refilled) message += " Lives filled up.";
    message += ` Moths ${moths} of ${rules.partMoths}.`;
    if (run.lives > before) {
      lifeFx = { delta: run.lives - before, age: 0, oil: false };
      sounds.life();
    }
    timer = 3.5;
  }
  if (run.lamps < stretches.length) save();
}

function afterLamp(): void {
  if (run.lamps < stretches.length) return startStretch();
  screen = "won";
  const told = summary(run);
  if (!debug) {
    store(slot(run.easy), null);
    store("won", "1");
  }
  show("You won the lantern box", `<p>All twelve lamps are lit.</p>${told}`, [
    ["Back to the start", mainMenu],
    ["Try the endless road", () => startEndless(debug)],
  ]);
}

// ---------------------------------------------------------------- Update

function step(): void {
  const input = { held: downBy.size > 0 || pressed, pressed };
  pressed = false;
  if (endless) {
    extendEndless(endless, hero.x + 40);
    const behind = hero.x - 20;
    level.ground = level.ground.filter((g) => g.x1 > behind);
  }
  for (const e of stepHero(level, hero, input, tuning, windScale())) {
    if (e === "jump") sounds.jump();
    if (e === "land") {
      sounds.land();
      squash = 0.1;
    }
  }
  while (hero.got.length > oilSeen) {
    const id = hero.got[oilSeen++]!;
    sounds.oil();
    if (endless) endlessOil++;
    else if (takeOil(run, rules, id)) {
      sounds.life();
      lifeFx = { delta: 1, age: 0, oil: true };
      message = "+1. The flask is full: one more life.";
      timer = 2;
    }
  }
  while (hero.moths.length > mothSeen) {
    const id = hero.moths[mothSeen++]!;
    sounds.moth();
    if (endless) {
      endlessMoths++;
      const points = `+${rules.mothPoints}`;
      floats.push({ x: hero.x, y: hero.y + 2.4, text: points, age: 0 });
    } else {
      const got = takeMoth(run, rules, id);
      if (got.life) {
        sounds.life();
        lifeFx = { delta: 1, age: 0, oil: false };
        message = "+1. All three moths: one more life.";
        timer = 2;
      } else if (got.caught && run.moths.length === 1) {
        message = "A moth. Catch all three of this part for an extra life.";
        timer = 3;
      }
    }
  }
  if (hero.out) goOut();
  else if (!endless && hero.x >= lampX(level)) lampReached();
}

let acc = 0;
let lastTime = 0;
function frame(now: number): void {
  const dt = Math.min(0.05, (now - lastTime) / 1000 || 0);
  lastTime = now;
  readPad();
  if (!paused) {
    clock += dt;
    squash = Math.max(0, squash - dt);
    lifeFx.age += dt;
    for (const f of floats) f.age += dt;
    floats = floats.filter((f) => f.age < 1.2);
    for (const p of puffs) {
      p.age += dt;
      if (p.age > 0) {
        p.x += p.vx * dt;
        p.y += p.vy * dt;
        p.vx *= 0.97;
      }
    }
    puffs = puffs.filter((p) => p.age < 1.1);
    if (screen === "play") {
      timer = Math.max(0, timer - dt);
      acc += dt * paceNow();
      while (acc >= STEP && screen === "play") {
        step();
        acc -= STEP;
      }
    } else if (screen === "ready" || screen === "out" || screen === "lit") {
      timer -= dt;
      // A press skips the wait before a stretch, once it has been seen.
      if (screen === "ready" && pressed && timer < 0.8) timer = 0;
      if (timer <= 0) {
        if (screen === "ready") {
          screen = "play";
          pressed = false;
          acc = 0;
          timer = 1.6;
        } else if (screen === "out") afterOut();
        else afterLamp();
      }
    }
  }
  draw();
  requestAnimationFrame(frame);
}

// ---------------------------------------------------------------- Drawing

type Rgb = [number, number, number];
interface Look {
  sky: Rgb[]; // dim and warm: edge, glow
  hills: Rgb[];
  shape: (x: number, layer: number) => number;
}
const hex = (s: string): Rgb => [
  parseInt(s.slice(0, 2), 16),
  parseInt(s.slice(2, 4), 16),
  parseInt(s.slice(4, 6), 16),
];
const tri = (x: number) => Math.abs((((x % 2) + 2) % 2) - 1);
const LOOKS: Record<string, Look> = {
  rolling: {
    sky: [hex("a97a4c"), hex("c99a62"), hex("f7bd5c"), hex("ffe3a0")],
    hills: [hex("e59d48"), hex("b86e34")],
    shape: (x, l) =>
      Math.sin(x / (47 - l * 9)) * 13 + Math.sin(x / 19 + l * 2) * 6,
  },
  crags: {
    sky: [hex("96685a"), hex("bd8b70"), hex("ee9f62"), hex("ffd2a0")],
    hills: [hex("d98a58"), hex("b0653f")],
    shape: (x, l) =>
      Math.round((Math.sin(x / (37 + l * 5)) + Math.sin(x / 13 + l)) * 2.2) * 8,
  },
  peaks: {
    sky: [hex("7d6668"), hex("a88780"), hex("dc9a6e"), hex("f8d4a4")],
    hills: [hex("c4877a"), hex("9c6258")],
    shape: (x, l) => tri(x / (58 - l * 8) + l) * 42 - 20 + tri(x / 21) * 8,
  },
  woods: {
    sky: [hex("a07238"), hex("c79246"), hex("fbb43c"), hex("fff0b4")],
    hills: [hex("d98e2c"), hex("9c5a22")],
    shape: (x, l) =>
      Math.sin(x / (61 - l * 7)) * 9 +
      Math.abs(Math.sin(x / (7 - l) + l)) * (6 + l * 4),
  },
};

const INK = "#2e1812";
const css = (c: Rgb) => `rgb(${c[0]},${c[1]},${c[2]})`;
const mix = (a: Rgb, b: Rgb, t: number): Rgb => [
  Math.round(a[0] + (b[0] - a[0]) * t),
  Math.round(a[1] + (b[1] - a[1]) * t),
  Math.round(a[2] + (b[2] - a[2]) * t),
];
function rect(x: number, y: number, w: number, h: number, colour = INK): void {
  ctx.fillStyle = colour;
  ctx.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h));
}
function disc(x: number, y: number, r: number, colour: string): void {
  ctx.fillStyle = colour;
  for (let dy = -r; dy <= r; dy++) {
    const w = Math.round(Math.sqrt(r * r - dy * dy));
    ctx.fillRect(Math.round(x) - w, Math.round(y) + dy, w * 2, 1);
  }
}
function text(
  s: string,
  x: number,
  y: number,
  align: CanvasTextAlign = "left",
  size = 9,
): void {
  ctx.font = `bold ${size}px monospace`;
  ctx.textAlign = align;
  ctx.textBaseline = "top";
  ctx.fillStyle = INK;
  ctx.fillText(s, Math.round(x), Math.round(y));
}

const sx = (x: number) => HERO_SCREEN + (x - hero.x) * TILE;
const sy = (y: number) => GROUND - y * TILE;

function background(look: Look, warmth: number): void {
  const [edge, glow] = [0, 1].map((i) =>
    mix(look.sky[i]!, look.sky[i + 2]!, warmth),
  );
  rect(0, 0, W, H, css(edge!));
  const radii = [230, 180, 130, 84];
  radii.forEach((r, i) =>
    disc(W * 0.6, 112, r, css(mix(edge!, glow!, (i + 1) / radii.length))),
  );
  look.hills.forEach((colour, l) => {
    const scroll = (menuScroll() + hero.x * TILE) * (0.18 + l * 0.22);
    ctx.fillStyle = css(mix(mix(colour, look.sky[0]!, 0.35), colour, warmth));
    for (let x = 0; x < W; x += 2) {
      const top =
        Math.round((118 + l * 26 - look.shape(x + scroll, l)) / 2) * 2;
      ctx.fillRect(x, top, 2, H - top);
    }
  });
}
const menuScroll = () => (screen === "menu" ? clock * 30 : 0);

function lamp(x: number, baseY: number, lit: boolean): void {
  const X = Math.round(x);
  const top = baseY - 42;
  if (lit) {
    disc(X, top + 6, 17, "rgba(255,240,180,0.35)");
    disc(X, top + 6, 11, "rgba(255,246,205,0.55)");
  }
  rect(X - 1, top + 12, 3, 30);
  rect(X - 5, top, 11, 13);
  rect(X - 3, top - 3, 7, 3);
  rect(X - 1, top - 5, 3, 2);
  rect(X - 3, top + 2, 7, 9, lit ? "#fffbe0" : "#6d3f26");
}

function flame(x: number, y: number): void {
  const f = Math.sin(clock * 17) > 0 ? 1 : 0;
  disc(x, y, 7, "rgba(255,236,150,0.6)");
  disc(x, y, 4, "rgba(255,248,200,0.8)");
  rect(x - 1, y - 2 - f, 3, 4 + f, "#fffbe0");
}

function drawHero(): void {
  if (screen === "out" || screen === "over") return;
  const x = sx(hero.x);
  const y = sy(hero.y);
  const tall = Math.round(HERO_HEIGHT * TILE) - (squash > 0 ? 3 : 0);
  const wide = squash > 0 ? 2 : 0;
  const stride = Math.floor(hero.x * 2.2) % 2;
  if (hero.grounded && screen === "play") {
    rect(x - 4 - stride, y - 5, 3, 5);
    rect(x + 1 + stride, y - 5, 3, 5);
  } else if (hero.grounded) {
    rect(x - 3, y - 5, 3, 5);
    rect(x + 1, y - 5, 3, 5);
  } else {
    rect(x - 6, y - 6, 4, 3);
    rect(x + 1, y - 4, 4, 4);
  }
  rect(x - 4 - wide, y - tall + 7, 8 + wide * 2, tall - 11); // cloak
  rect(x - 5 - wide, y - 8, 10 + wide * 2, 4);
  rect(x - 3, y - tall + 2, 7, 6); // head
  rect(x - 5, y - tall + 2, 11, 2); // hat
  rect(x - 2, y - tall, 5, 2);
  rect(x + 3, y - 12, 6, 2); // arm
  rect(x + 8, y - 13, 1, 4);
  flame(x + 8, y - 16);
}

function windFlag(x: number, y: number, dir: number): void {
  const X = sx(x);
  if (X < -40 || X > W + 40) return;
  const top = sy(y) - 46;
  rect(X, top, 2, 46);
  for (let i = 0; i < 14; i++) {
    const wave = Math.round(Math.sin(clock * 12 + i / 2) * 1.5);
    rect(
      dir > 0 ? X + 2 + i : X - 1 - i,
      top + 1 + wave,
      1,
      8 - Math.floor(i / 2.5),
    );
  }
  text(dir > 0 ? ">>>" : "<<<", X, top - 11, "center");
}

function world(): void {
  for (const w of level.winds) {
    windFlag(w.x0 - 5, groundAt(w.x0 - 5), w.dir);
    const from = Math.max(0, sx(w.x0));
    const to = Math.min(W, sx(w.x1));
    for (let i = 0; i < 16; i++) {
      const x = ((((i * 83 + clock * 150 * w.dir) % W) + W) % W) | 0;
      const y = 34 + ((i * 47) % 100);
      if (x > from && x < to - 14) rect(x, y, 14, 1, "rgba(255,250,225,0.8)");
    }
  }
  for (const g of level.ground) {
    let x0 = sx(g.x0);
    const x1 = sx(g.x1);
    if (x1 < 0 || x0 > W) continue;
    let top = sy(g.y);
    if (g.crumble !== undefined) {
      const from = hero.cracked[g.crumble];
      if (fallen(hero, g, tuning)) {
        top += Math.min(H, (hero.x - from! - tuning.crumbleTiles) ** 2 * 14);
      } else if (from !== undefined) top += Math.sin(clock * 60) > 0 ? 1 : 0;
      // Cracked ground is a thin slab in pieces.
      for (x0 = sx(g.x0); x0 < x1 - 1; x0 += TILE) {
        const w = Math.min(TILE, x1 - x0);
        rect(x0 + 1, top, w - 2, 7);
        rect(x0 + 3, top + 7, w - 8, 4);
        rect(x0 + w / 2, top, 1, 5, "#c98a4a");
      }
      continue;
    }
    rect(x0, top, x1 - x0, H - top);
    for (let x = x0 + 3; x < x1 - 2; x += 9) rect(x, top - 2, 1, 2);
  }
  for (const m of level.movers) {
    if (sx(m.x1) < 0 || sx(m.x0) > W) continue;
    const x = sx(moverLeft(m, hero.x));
    const y = sy(m.y);
    rect(sx(m.x0), y + 11, (m.x1 - m.x0) * TILE, 1, "rgba(46,24,18,0.55)");
    rect(x, y, PLATFORM_WIDTH * TILE, 5);
    rect(x + 6, y + 5, 2, 7);
    rect(x + PLATFORM_WIDTH * TILE - 8, y + 5, 2, 7);
  }
  for (const s of level.stones) {
    const x = sx(s.x);
    const y = sy(s.y);
    rect(x - 5, y - 5, 10, 5);
    rect(x - 3, y - 8, 7, 3);
  }
  for (const o of level.oils) {
    if (hero.got.includes(o.id)) continue;
    const x = sx(o.x);
    const y = sy(o.y) + Math.round(Math.sin(clock * 4 + o.id) * 1.5);
    disc(x, y, 5, "rgba(255,244,190,0.35)");
    rect(x - 2, y - 1, 5, 5);
    rect(x - 1, y - 4, 3, 3);
    rect(x - 1, y, 2, 2, "#ffd25a");
  }
  for (const m of level.moths) {
    if (hero.moths.includes(m.id)) continue;
    const x = sx(m.x) + Math.round(Math.sin(clock * 3 + m.id) * 2);
    const y = sy(m.y) + Math.round(Math.cos(clock * 5) * 2);
    const flap = Math.sin(clock * 22) > 0 ? 3 : 1;
    disc(x, y, 8, "rgba(255,255,225,0.4)");
    rect(x - 5, y - flap, 4, 3, "#fffff0");
    rect(x + 2, y - flap, 4, 3, "#fffff0");
    rect(x - 1, y - 2, 3, 5);
  }
}

function groundAt(x: number): number {
  return level.ground.find((g) => x >= g.x0 && x < g.x1)?.y ?? 0;
}

function hud(): void {
  if (endless) {
    text(`Score ${score()}`, 6, 6, "left", 11);
    const next = [...board]
      .sort((a, b) => a.score - b.score)
      .find((b) => b.score > score());
    if (next) text(`Next: ${next.name} ${next.score}`, 6, 20);
    return;
  }
  for (let i = 0; i < stretches.length; i++) {
    const x = 6 + i * 9 + partOf(i) * 4;
    const lit = i < run.lamps;
    rect(x, 6, 7, 10);
    rect(x + 2, 8, 3, 6, lit ? "#fffbe0" : "#8a5a36");
  }
  lifeCount();
  oilFlask();
  mothMarks();
}

/** A big flame and the number of lives, always in the same place. */
function lifeCount(): void {
  rect(5, 20, 44, 18, "#f6e3ae");
  // A flame: a point over a round belly, bright inside.
  disc(13, 31, 5, "#d8601c");
  rect(10, 26, 7, 4, "#d8601c");
  rect(11, 23, 4, 4, "#d8601c");
  rect(12, 21, 2, 3, "#d8601c");
  disc(13, 32, 3, "#ffc83a");
  rect(12, 27, 3, 4, "#ffc83a");
  text(`x${run.lives}`, 22, 23, "left", 13);
  if (lifeFx.age < 1.8) {
    rect(14, 40, 26, 16, "#f6e3ae");
    text(`${lifeFx.delta > 0 ? "+" : ""}${lifeFx.delta}`, 27, 42, "center", 13);
  }
}

/** The flask fills with oil, and pours into the flame when it is full. */
function oilFlask(): void {
  const pour = lifeFx.oil && lifeFx.age < 1.2 ? 1 - lifeFx.age / 1.2 : 0;
  const h = Math.round(Math.max(pour, run.oil / rules.oilForLife) * 10);
  rect(52, 20, 50, 18, "#f6e3ae");
  rect(56, 23, 8, 12);
  rect(58, 21, 4, 2);
  rect(57, 24, 6, 10, "#f6e3ae");
  rect(57, 34 - h, 6, h, "#c9781f");
  text(`${run.oil}/${rules.oilForLife}`, 69, 25, "left", 9);
  if (!pour) return;
  for (let i = 0; i < 6; i++) {
    const t = (lifeFx.age * 1.8 + i / 6) % 1;
    disc(60 - t * 46, 26 - Math.sin(t * Math.PI) * 10, 2, "#c9781f");
  }
}

/** The three moths of this part: outlines that fill in as they are caught. */
function mothMarks(): void {
  const lit = screen === "lit" || screen === "won" ? 1 : 0;
  const stretch = Math.min(run.lamps - lit, stretches.length - 1);
  const have = mothsInPart(run, rules, partOf(Math.max(0, stretch)));
  rect(105, 20, 56, 18, "#f6e3ae");
  for (let i = 0; i < rules.partMoths; i++) {
    const x = 115 + i * 18;
    const wing = i < have ? "#e8901c" : "#f6e3ae";
    // Two broad upper wings, two small lower ones, a body and feelers.
    for (const side of [-1, 1]) {
      disc(x + side * 4, 28, 4, INK);
      disc(x + side * 3, 33, 3, INK);
      disc(x + side * 4, 28, 3, wing);
      disc(x + side * 3, 33, 2, wing);
      rect(x + side * 2, 22, 1, 2);
      rect(x + side * 3, 21, 1, 1);
    }
    rect(x - 1, 24, 2, 12);
  }
}

function banner(s: string, y: number): void {
  if (!s) return;
  const lines: string[] = [""];
  for (const word of s.split(" ")) {
    const last = lines.length - 1;
    const next = lines[last] ? `${lines[last]} ${word}` : word;
    if (next.length > 50 && lines[last]) lines.push(word);
    else lines[last] = next;
  }
  const w = Math.max(...lines.map((l) => l.length)) * 5.6 + 16;
  rect((W - w) / 2, y, w, lines.length * 12 + 7);
  rect((W - w) / 2 + 1, y + 1, w - 2, lines.length * 12 + 5, "#f6e3ae");
  lines.forEach((l, i) => text(l, W / 2, y + 5 + i * 12, "center"));
}

function draw(): void {
  const stretch = Math.min(
    run.lamps - (screen === "lit" || screen === "won" ? 1 : 0),
    stretches.length - 1,
  );
  const part = endless
    ? Math.floor(distance() / 250) % parts.length
    : partOf(Math.max(0, stretch));
  const warmth = endless
    ? Math.min(1, 0.3 + distance() / 700)
    : screen === "menu"
      ? 0.7
      : run.lamps / stretches.length;
  background(LOOKS[parts[part]!.look]!, warmth);
  if (screen === "menu") return;
  world();
  if (!endless) {
    lamp(sx(0.6), sy(0), true);
    const lit = screen === "lit" || screen === "won";
    lamp(sx(lampX(level) + 1), sy(groundAt(lampX(level) + 1)), lit);
  }
  drawHero();
  for (const f of floats)
    text(f.text, sx(f.x), sy(f.y) - f.age * 18, "center", 11);
  for (const p of puffs) {
    if (p.age < 0) continue;
    disc(
      sx(p.x),
      sy(p.y),
      2 + Math.floor(p.age * 4),
      `rgba(70,45,38,${0.6 * (1 - p.age / 1.1)})`,
    );
  }
  hud();
  const shown = endless ? endlessRunPace : pace();
  rect(4, H - 15, 76, 12, "#f6e3ae");
  text(`Pace ${shown.name}`, 8, H - 13);
  if (debug) {
    rect(84, H - 15, 36, 12, "#ffd25a");
    text("Debug", 88, H - 13);
  }
  if (screen === "ready" || screen === "lit") banner(message, 60);
  else if (screen === "out") banner(message, 60);
  else if (screen === "play" && timer > 0) banner(message, 60);
}

// ---------------------------------------------------------------- Tuning

const SLIDERS: [keyof Tuning, string, number, number, number][] = [
  ["runSpeed", "Run speed (tiles a second)", 4, 9, 0.1],
  ["jumpHeight", "Jump height, full hold (tiles)", 2, 4.5, 0.05],
  ["holdTime", "Hold length (seconds)", 0.05, 0.4, 0.01],
  ["gravity", "Gravity", 25, 90, 1],
  ["wind", "Wind strength", 0, 0.5, 0.01],
  ["holdGravity", "Gravity while held (share)", 0.1, 1, 0.05],
  ["fallGravity", "Gravity while falling (times)", 1, 2.2, 0.05],
  ["coyoteTime", "Late jump grace (seconds)", 0, 0.25, 0.01],
  ["bufferTime", "Early press memory (seconds)", 0, 0.25, 0.01],
  ["crumbleTiles", "Cracked ground holds (tiles run)", 1.5, 5, 0.1],
];

function buildPanel(): void {
  panel.innerHTML = `<b>${DEV ? "Pace and tuning" : "Pace"}</b> (T to close).
    ${(DEV ? SLIDERS : [])
      .map(
        ([k, label, min, max, st]) =>
          `<label>${label}: <b id="v_${k}">${tuning[k]}</b><input type="range" id="s_${k}" min="${min}" max="${max}" step="${st}" value="${tuning[k]}"></label>`,
      )
      .join("")}
    ${DEV ? '<button id="reset">Reset numbers</button><button id="copy">Copy numbers</button><textarea id="numbers" readonly></textarea>' : ""}`;
  panel.querySelector("b")!.after(paceRow());
  if (!DEV) return;
  const numbers = byId<HTMLTextAreaElement>("numbers");
  const write = () => {
    numbers.value = JSON.stringify(tuning);
    for (const [k] of SLIDERS) byId(`v_${k}`).textContent = String(tuning[k]);
  };
  write();
  for (const [k] of SLIDERS) {
    const input = byId<HTMLInputElement>(`s_${k}`);
    input.oninput = () => {
      tuning[k] = Number(input.value);
      store("tuning", JSON.stringify(tuning));
      write();
    };
    // Give the keys back to the game after a change.
    input.onchange = () => input.blur();
  }
  byId("reset").onclick = () => {
    Object.assign(tuning, content.tuning);
    store("tuning", null);
    buildPanel();
  };
  byId("copy").onclick = () => {
    numbers.select();
    document.execCommand("copy");
    void navigator.clipboard?.writeText(numbers.value).catch(() => {});
    byId("copy").textContent = "Copied";
  };
}

function togglePanel(): void {
  panel.hidden = !panel.hidden;
  if (!panel.hidden) buildPanel();
}
function toggleMute(): void {
  muted = !muted;
  store("muted", muted ? "1" : "0");
  byId("mute").textContent = muted ? "Sound off" : "Sound on";
}

byId("debug").onclick = () => {
  byId("debug").blur();
  wakeAudio();
  debugMenu();
};
byId("tune").onclick = () => {
  byId("tune").blur();
  togglePanel();
};
byId("mute").onclick = () => {
  byId("mute").blur();
  wakeAudio();
  toggleMute();
};
byId("menuButton").onclick = () => {
  byId("menuButton").blur();
  openMenu();
};
byId("mute").textContent = muted ? "Sound off" : "Sound on";

function fit(): void {
  const dpr = devicePixelRatio || 1;
  const room = Math.min((innerWidth * dpr) / W, (innerHeight * dpr) / H);
  const scale = room >= 1 ? Math.floor(room) : room;
  canvas.style.width = `${(W * scale) / dpr}px`;
  canvas.style.height = `${(H * scale) / dpr}px`;
}
addEventListener("resize", fit);
fit();
mainMenu();
requestAnimationFrame(frame);

// For the browser check.
Object.assign(window, {
  lamplighterSkip: () => {
    if (screen === "play") hero.x = lampX(level) - 0.5;
    hero.y = groundAt(lampX(level));
  },
  lamplighter: () => ({
    screen,
    x: hero.x,
    y: hero.y,
    lamps: run.lamps,
    lives: run.lives,
    endless: !!endless,
  }),
});
