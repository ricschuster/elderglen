// The Runaway Cart as one page of its own (note 171): the game's rules and
// rides, drawn with plain shapes, with the cards, the input, what is saved and
// the Debug screen.
import { FONT_URL } from "virtual:cart-font";
import content from "../../../src/content/runaway-cart.json";
import {
  STEP,
  buildRide,
  crash,
  finishRide,
  lastRide,
  newCart,
  newRun,
  readRun,
  rideNow,
  stepCart,
  take,
  CELLAR_PLACE,
  timeScale,
  cartAngle,
  type Cart,
  type CartEvent,
  type Ride,
  type RideData,
  type Run,
  type Tuning,
} from "../../../src/core/runawaycart";
import { solve, type Jump } from "../../../tests/runawayCartBot";
import { H, TILE, W, draw, follow, newShow, type Show } from "./art";

const { rules } = content;
const rides = content.rides as RideData[];
const cellar = content.cellar as RideData;
/** Every ride there is, as Debug lists them: the six of a run, then the hidden one. */
const every = [...rides, cellar];
const HIDDEN = rides.length;
const tuning: Tuning = { ...content.tuning };
const HINTS = [
  "Tap to hop. Hold to jump higher.",
  "The faster you go, the further you jump.",
  "Ride the wheel. Jump off where you want to go.",
  "Hop into a bell to move the track.",
  "This track sinks. Keep moving.",
  "Everything at once. You know how.",
  "Nobody is looking. Eat!",
];
const HOW_TO = [
  "The goat ate the brake rope. The cart does not stop.",
  "One button: tap to hop, hold to jump higher.",
  "Downhill makes you faster, and a fast cart jumps further.",
  "Carrots: every " + rules.carrotsForLife + " give one more life.",
  "Pies: catch both on a ride for one more life.",
  "A crash costs a life. You go back to the last signal post.",
  "No lives left: start again from the first ride.",
];
const SAVE = "runawaycart.";
const CARD_GUARD = 600;
const CRASH_WAIT = 1.1;

type Page =
  | "title"
  | "howto"
  | "intro"
  | "game"
  | "paused"
  | "tally"
  | "over"
  | "won"
  | "debug";

interface Story {
  /** The ride of each life lost. */
  lost: number[];
  pies: number;
  time: number;
  reached: number;
}

interface Saved {
  run: Run;
  story: Story;
  post: number;
}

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

function loadSaved(): Saved | null {
  try {
    const s = JSON.parse(load("run") ?? "null") as Saved | null;
    const run = readRun(s?.run, rules);
    return run && s?.story ? { ...s, run } : null;
  } catch {
    return null;
  }
}

// ---------------------------------------------------------------- State

let saved = loadSaved();
let easy = load("easy") === "1";
let page: Page = "title";
let since = 0;
let debug = false;
let cannotLose = false;
let run: Run = newRun(rules, easy);
let story: Story = { lost: [], pies: 0, time: 0, reached: 1 };
let ride: Ride = buildRide(rides[0]!.road, tuning);
let cart: Cart = newCart(ride, tuning);
let show: Show = newShow(cart);
let post = -1;
/** What this ride has given, for the tally. */
let tally = { carrots: 0, pies: 0, lost: 0 };
let finished = 0;
let life = { delta: 0, age: 9 };
let pressed = false;
const held = new Set<string>();
let spare = 0;
// For the browser check: a rider that presses by itself, a faster clock and a stop.
let auto: Jump[] | null = null;
let autoOn = false;
let autoNext = 0;
let release = 0;
let steps = 0;
let clock = 1;
let stopAt = Infinity;
let crashes = 0;

function keep(): void {
  if (debug) return;
  saved = readRun(run, rules) ? { run, story, post } : null;
  store("run", JSON.stringify(saved));
}

// ---------------------------------------------------------------- Playing

/** Stands the cart at the start or a post, ready to roll. */
function place(at: number): void {
  post = at;
  cart = newCart(ride, tuning, at);
  show = newShow(cart);
  held.clear();
  pressed = false;
  spare = 0;
  if (autoOn) plan();
}

function plan(): void {
  const world = { ride, tuning, easy: run.easy, post };
  auto = solve({ ...world, bells: "ring" }).jumps ?? solve(world).jumps ?? null;
  autoNext = 0;
  release = 0;
  steps = 0;
}

/** The ride the run is on now. */
const current = () => rideNow(run, rules, rides, cellar);
const hint = () => HINTS[every.indexOf(current())] ?? "";

function loadRide(from = -1): void {
  ride = buildRide(current().road, tuning);
  tally = { carrots: 0, pies: 0, lost: 0 };
  finished = 0;
  life = { delta: 0, age: 9 };
  place(Math.min(from, ride.posts.length - 1));
}

function startRun(): void {
  debug = false;
  run = newRun(rules, easy);
  story = { lost: [], pies: 0, time: 0, reached: 1 };
  loadRide();
  keep();
  go("intro");
}

function continueRun(): void {
  if (!saved) return startRun();
  debug = false;
  ({ run, story } = saved);
  run.easy = easy;
  loadRide(saved.post);
  go("intro");
}

/** A debug ride: any ride from any post, nothing saved. */
function jumpTo(at: number, from = -1): void {
  debug = true;
  run = newRun(rules, easy);
  const which = (at + every.length) % every.length;
  run.ride = which === HIDDEN ? CELLAR_PLACE : which;
  // The hidden ride comes with the pies that open it.
  if (which === HIDDEN) run.taken = ["0:p:0", "0:p:1", "1:p:0", "1:p:1"];
  story = { lost: [], pies: 0, time: 0, reached: run.ride + 1 };
  loadRide(from);
  go("intro");
}

/** Goes to the ride `by` places on in the Debug list. */
const hopRide = (by: number) => jumpTo(every.indexOf(current()) + by);

function nextRide(): void {
  finishRide(run, rules);
  story.reached = Math.max(story.reached, run.ride + 1);
  loadRide();
  keep();
  go("intro");
}

const gainLife = () => (life = { delta: 1, age: 0 });

function spray(
  n: number,
  x: number,
  y: number,
  colour: string,
  vx: number,
  vy: number,
  size = 2,
): void {
  for (let i = 0; i < n; i++)
    show.bits.push({
      x,
      y,
      vx: vx * (0.4 + Math.random()),
      vy: vy * (Math.random() * 1.2 - 0.2),
      age: 0,
      life: 0.25 + Math.random() * 0.25,
      colour,
      size,
    });
}

function wreck(): void {
  crashes += 1;
  const y = Math.max(cart.y, show.bottom + 1);
  show.wreck = {
    age: 0,
    x: cart.x,
    y,
    vx: cart.vx * 0.3,
    vy: 5,
    goatX: cart.x,
    goatY: y + 1,
    goatVx: -2,
    goatVy: 11,
  };
  show.shake = 0.6;
  if (debug && cannotLose) return;
  crash(run);
  story.lost.push(every.indexOf(current()));
  tally.lost += 1;
  life = { delta: -1, age: 0 };
  keep();
}

function happened(e: CartEvent): void {
  if (e.type === "land") {
    show.squash = e.how === "hard" ? 1 : 0.5;
    if (e.how === "hard") {
      show.shake = 0.5;
      spray(10, cart.x, cart.y, "#b9a58c", -2, 3, 3);
    } else show.cheer = 0.7;
  } else if (e.type === "carrot") {
    const before = run.carrots;
    if (take(run, rules, "carrot", e.id)) gainLife();
    if (run.carrots !== before) tally.carrots += 1;
  } else if (e.type === "pie") {
    const key = `${run.ride}:p:${e.id}`;
    if (!run.taken.includes(key)) {
      tally.pies += 1;
      story.pies += 1;
      show.cheer = 1;
      spray(12, cart.x, cart.y + 1, "#ffe08a", 2, 4);
    }
    if (take(run, rules, "pie", e.id)) gainLife();
  } else if (e.type === "bell") show.rung.set(e.id, 0);
  else if (e.type === "post") {
    post = e.id;
    show.flipped.set(e.id, 0);
    keep();
  } else if (e.type === "finish") finished = 1e-6;
  else if (e.type === "crash") wreck();
}

function step(): void {
  let down = pressed;
  let hold = held.size > 0 || pressed;
  pressed = false;
  if (auto) {
    const j = auto[autoNext];
    if (j && cart.x >= j.x - 1e-9) {
      release = steps + j.hold;
      down = true;
      autoNext++;
    }
    hold = steps < release;
    steps++;
  }
  for (const e of stepCart(
    ride,
    cart,
    { held: hold, pressed: down },
    tuning,
    run.easy,
  ))
    happened(e);
}

/** One frame of the ride. `dt` is real time. */
function tick(dt: number): void {
  if (cart.x >= stopAt) return;
  const scaled = dt * clock;
  life.age += scaled;
  const w = show.wreck;
  if (w) {
    w.age += scaled;
    w.x += w.vx * scaled;
    w.vy -= 25 * scaled;
    w.y += w.vy * scaled;
    w.goatX += w.goatVx * scaled;
    w.goatVy -= 22 * scaled;
    w.goatY += w.goatVy * scaled;
    animate(scaled);
    if (w.age < CRASH_WAIT) return;
    if (run.lives === 0) return go("over");
    return place(post);
  }
  if (!finished) story.time += scaled;
  spare += scaled * timeScale(run, rules);
  // The last ride ends in the hay wagon.
  if (lastRide(run, rules) && cart.x >= ride.finish + 2) {
    spare = 0;
    cart.vx = 0;
    show.cheer = 1;
  }
  while (spare >= STEP && !show.wreck && cart.x < stopAt) {
    spare -= STEP;
    step();
  }
  animate(scaled);
  if (cart.grounded && !show.wreck && cart.vx > 8) {
    const s = Math.tan(cartAngle(ride, cart));
    if (s < -0.1 && Math.random() < scaled * 40)
      spray(1, cart.x - 0.4, cart.y + 0.1, "#ffd25a", -4, 3);
  }
  if (finished && (finished += scaled) > 1.2) {
    if (!lastRide(run, rules)) go("tally");
    else {
      if (!debug) {
        saved = null;
        store("run", "null");
      }
      go("won");
    }
  }
}

function animate(dt: number): void {
  show.time += dt;
  show.squash = Math.max(0, show.squash - dt * 6);
  show.shake = Math.max(0, show.shake - dt * 2);
  show.cheer = Math.max(0, show.cheer - dt);
  for (const m of [show.rung, show.flipped])
    for (const [k, v] of m) m.set(k, v + dt);
  for (const b of show.bits) {
    b.age += dt;
    b.x += b.vx * dt;
    b.vy -= 10 * dt;
    b.y += b.vy * dt;
  }
  show.bits = show.bits.filter((b) => b.age < b.life);
  if (show.wreck) return;
  show.wheel += (cart.vx * dt) / 0.28;
  const angle = cartAngle(ride, cart);
  show.angle += (angle - show.angle) * (1 - Math.exp(-dt * 20));
  follow(show, ride, cart, tuning, dt);
}

// ---------------------------------------------------------------- Cards

const byId = <T extends HTMLElement>(id: string) =>
  document.getElementById(id) as T;
const card = byId<HTMLDivElement>("card");
const canvas = byId<HTMLCanvasElement>("picture");
const words = byId<HTMLCanvasElement>("words");

type Choice = [string, () => void];

function button(label: string, act: () => void): HTMLButtonElement {
  const b = document.createElement("button");
  b.textContent = label;
  b.onclick = () => {
    const guarded = page === "tally" || page === "over" || page === "won";
    if (guarded && performance.now() - since < CARD_GUARD) return;
    b.blur();
    act();
  };
  return b;
}

function open(title: string, lines: string[], choices: Choice[]): void {
  card.innerHTML = `<h1>${title}</h1>${lines.map((l) => `<p>${l}</p>`).join("")}`;
  for (const [label, act] of choices) card.append(button(label, act));
  card.hidden = false;
  card.scrollTop = 0;
  card.querySelector("button")?.focus({ preventScroll: true });
}

const easyChoice = (): Choice => [
  `Easier setting: ${easy ? "on" : "off"}`,
  () => {
    easy = !easy;
    store("easy", easy ? "1" : "0");
    run.easy = easy;
    go(page);
  },
];

const clockText = (s: number) =>
  `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;

function summary(): string[] {
  const where = [...new Set(story.lost)].map(
    (r) => `${every[r]!.name}: ${story.lost.filter((x) => x === r).length}`,
  );
  return [
    `Rides reached: ${story.reached} of ${rides.length}`,
    `Lives lost: ${story.lost.length}${where.length ? ` (${where.join(", ")})` : ""}`,
    `Pies: ${story.pies} of ${rides.length * rules.piesForLife}`,
    `Time: ${clockText(story.time)}. ${run.easy ? "Easier" : "Standard"} setting.${debug ? " Debug run." : ""}`,
  ];
}

function go(next: Page): void {
  if (next !== page) since = performance.now();
  page = next;
  held.clear();
  pressed = false;
  byId("pause").hidden = page !== "game";
  (document.activeElement as HTMLElement | null)?.blur();
  const back: Choice = ["Back to the title", () => go("title")];
  if (page === "game") card.hidden = true;
  else if (page === "title") {
    const choices: Choice[] = saved
      ? [
          [
            `Go on: ${rideNow(saved.run, rules, rides, cellar).name}`,
            continueRun,
          ],
          ["Start over", startRun],
        ]
      : [["Start", startRun]];
    open(
      "The Runaway Cart",
      ["A goat, a cart, and no brake."],
      [
        ...choices,
        ["How to play", () => go("howto")],
        easyChoice(),
        ["Debug", debugCard],
      ],
    );
  } else if (page === "howto")
    open("How to play", HOW_TO, [["Back", () => go("title")]]);
  else if (page === "intro")
    open(
      current().name,
      [
        `Ride ${run.ride + 1} of ${rides.length}`,
        ...(current() === cellar
          ? ["All four pies! The cart turns off down a secret hatch."]
          : []),
        hint(),
      ],
      [["Go", () => go("game")], back],
    );
  else if (page === "paused")
    open(
      "Paused",
      [],
      [
        ["Go on", () => go("game")],
        ["Start over", () => (debug ? hopRide(0) : startRun())],
        easyChoice(),
        ["Debug", debugCard],
        back,
      ],
    );
  else if (page === "tally")
    open(
      `${current().name}: done`,
      [
        `Carrots: ${tally.carrots}`,
        `Pies: ${tally.pies} of ${ride.pies.length}`,
        `Lives lost: ${tally.lost}`,
      ],
      [["Next ride", nextRide], back],
    );
  else if (page === "over")
    open(
      "No lives left",
      ["The goat is fine. It wants another go.", ...summary()],
      [
        [
          debug ? "Same ride again" : "Start over from ride 1",
          () => (debug ? hopRide(0) : startRun()),
        ],
        back,
      ],
    );
  else if (page === "won")
    open(
      "The goat made it down!",
      ["It is eating the hay.", ...summary()],
      [["Play again", startRun], back],
    );
}

let debugFrom: Page = "title";

function debugCard(): void {
  if (page !== "debug") debugFrom = page;
  held.clear();
  page = "debug";
  byId("pause").hidden = true;
  open("Debug", ["Nothing here touches your saved run."], []);
  const lose = document.createElement("div");
  lose.className = "row";
  for (const [label, safe] of [
    ["Lose lives", false],
    ["Cannot lose", true],
  ] as const) {
    const b = button(label, () => {
      cannotLose = safe;
      debugCard();
    });
    if (cannotLose === safe) b.className = "on";
    lose.append(b);
  }
  card.append(lose);
  every.forEach((r, i) => {
    const title = document.createElement("p");
    title.textContent = `${i + 1}. ${r.name}`;
    const row = document.createElement("div");
    row.className = "row";
    const posts = buildRide(r.road, tuning).posts.length;
    for (let p = -1; p < posts; p++)
      row.append(button(p < 0 ? "Start" : `Post ${p + 1}`, () => jumpTo(i, p)));
    card.append(title, row);
  });
  card.append(
    button("Back", () => {
      if (debugFrom === "game" || debugFrom === "paused") go("paused");
      else go(debugFrom === "debug" ? "title" : debugFrom);
    }),
  );
  card.scrollTop = 0;
}

/** Under ?dev: the tuning values, with the ride rebuilt on a change. */
function sliders(): void {
  const panel = byId<HTMLDivElement>("sliders");
  panel.hidden = false;
  for (const key of Object.keys(tuning) as (keyof Tuning)[]) {
    const label = document.createElement("label");
    const name = document.createElement("div");
    const input = document.createElement("input");
    const base = content.tuning[key];
    input.type = "range";
    input.min = String(base * 0.25);
    input.max = String(base * 2.5);
    input.step = String(base / 100);
    input.value = String(base);
    name.textContent = `${key} ${base}`;
    input.oninput = () => {
      tuning[key] = Number(input.value);
      name.textContent = `${key} ${+tuning[key].toFixed(3)}`;
      ride = buildRide(current().road, tuning);
      place(Math.min(post, ride.posts.length - 1));
    };
    input.onchange = () => input.blur();
    label.append(name, input);
    panel.append(label);
  }
}

// ---------------------------------------------------------------- Input

function back(): void {
  if (page === "game") go("paused");
  else if (page === "paused") go("game");
  else if (page !== "title") go("title");
}

const JUMP = new Set(["Space", "ArrowUp", "KeyW", "KeyX"]);

const buttons = () => [...card.querySelectorAll("button")];
function moveFocus(by: number): void {
  const all = buttons();
  const at = all.indexOf(document.activeElement as HTMLButtonElement);
  all[(at + by + all.length) % all.length]?.focus();
}
function choose(): void {
  const at = document.activeElement;
  if (at instanceof HTMLButtonElement && card.contains(at)) at.click();
  else buttons()[0]?.click();
}

addEventListener("keydown", (e) => {
  if (e.ctrlKey || e.metaKey || e.altKey || e.code === "Tab") return;
  if (e.target instanceof HTMLInputElement) return;
  if (JUMP.has(e.code) || e.code === "Enter" || e.code.startsWith("Arrow"))
    e.preventDefault();
  if (e.repeat) return;
  if (e.code === "Escape") return back();
  if (debug && (e.code === "KeyN" || e.code === "KeyB"))
    return hopRide(e.code === "KeyN" ? 1 : -1);
  if (page === "game") {
    if (e.code === "KeyP") return go("paused");
    if (!JUMP.has(e.code)) return;
    held.add(e.code);
    pressed = true;
  } else if (e.code === "KeyP" && page === "paused") go("game");
  else if (e.code === "ArrowUp" || e.code === "ArrowLeft") moveFocus(-1);
  else if (e.code === "ArrowDown" || e.code === "ArrowRight") moveFocus(1);
  else if (JUMP.has(e.code) || e.code === "Enter") choose();
});
addEventListener("keyup", (e) => {
  // A focused button also clicks on the release of Space; the press has done it.
  if (e.code === "Space") e.preventDefault();
  held.delete(e.code);
});
addEventListener("pointerdown", (e) => {
  const on = e.target as HTMLElement;
  if (on.closest("button, #card, #sliders")) return;
  e.preventDefault();
  if (page === "intro") return go("game");
  if (page !== "game") return;
  held.add(`pointer${e.pointerId}`);
  pressed = true;
});
for (const type of ["pointerup", "pointercancel"] as const)
  addEventListener(type, (e) => held.delete(`pointer${e.pointerId}`));
addEventListener("contextmenu", (e) => e.preventDefault());
const lostFocus = () => {
  held.clear();
  if (page === "game") go("paused");
};
addEventListener("blur", lostFocus);
document.addEventListener("visibilitychange", () => {
  if (document.hidden) lostFocus();
});

let padWas = new Set<number>();
function readPad(): void {
  const down = new Set<number>();
  for (const pad of navigator.getGamepads?.() ?? [])
    pad?.buttons.forEach((b, i) => b.pressed && down.add(i));
  const newly = (i: number) => down.has(i) && !padWas.has(i);
  if (page === "game") {
    if ([0, 1, 2, 3, 12].some(newly)) pressed = true;
    if ([0, 1, 2, 3, 12].some((i) => down.has(i))) held.add("pad");
    else held.delete("pad");
  } else {
    held.delete("pad");
    if (newly(12)) moveFocus(-1);
    if (newly(13)) moveFocus(1);
    if (newly(0)) choose();
  }
  if (newly(9)) back();
  padWas = down;
}

// ---------------------------------------------------------------- Words and HUD

const ctx = canvas.getContext("2d")!;

/** Text on the canvas over the picture, at the screen's own resolution. */
function text(
  value: string,
  x: number,
  y: number,
  size = 14,
  colour = "#fff",
  align: CanvasTextAlign = "left",
): void {
  const c = words.getContext("2d")!;
  const k = words.width / W;
  c.font = `${Math.round(size * k)}px "Jersey 10", monospace`;
  c.textAlign = align;
  c.lineWidth = Math.max(2, 2.5 * k);
  c.strokeStyle = "#0b0f1f";
  c.lineJoin = "round";
  c.strokeText(value, x * k, y * k);
  c.fillStyle = colour;
  c.fillText(value, x * k, y * k);
}

function hud(): void {
  words.getContext("2d")!.clearRect(0, 0, words.width, words.height);
  if (page === "title" || page === "howto" || page === "debug") return;
  ctx.fillStyle = "#0b0f1fb0";
  ctx.fillRect(0, 0, W, 18);
  // Lives, carrots, the two pies.
  text("Lives", 5, 13);
  text(String(run.lives), 34, 13, 16, "#ff8f8f");
  ctx.fillStyle = "#ff8a1f";
  ctx.beginPath();
  ctx.moveTo(56, 5);
  ctx.lineTo(64, 5);
  ctx.lineTo(59, 15);
  ctx.fill();
  text(`${run.carrots}/${rules.carrotsForLife}`, 68, 13);
  text("Pies", 112, 13);
  ride.pies.forEach((p, i) => {
    const got = run.taken.includes(`${run.ride}:p:${p.id}`);
    ctx.fillStyle = got ? "#f2b95c" : "#3a4270";
    ctx.beginPath();
    ctx.ellipse(141 + i * 15, 11, 6, 5, 0, Math.PI, 0);
    ctx.fill();
    ctx.fillRect(136 + i * 15, 11, 10, 3);
  });
  // How far along the ride.
  const x0 = 220;
  const len = 156;
  const at = (x: number) =>
    x0 + len * Math.min(1, Math.max(0, x / ride.finish));
  ctx.fillStyle = "#3a4270";
  ctx.fillRect(x0, 8, len, 3);
  ctx.fillStyle = "#e9eeff";
  ctx.fillRect(x0, 8, at(cart.x) - x0, 3);
  ride.posts.forEach((p, i) => {
    ctx.fillStyle = post >= i ? "#5be37a" : "#ff5b5b";
    ctx.fillRect(at(p.x) - 1, 4, 2, 10);
  });
  ctx.fillStyle = "#fff";
  ctx.fillRect(at(cart.x) - 2, 6, 5, 7);
  if (life.age < 1.5 && life.delta)
    text(
      life.delta > 0 ? "+1 life" : "-1 life",
      W / 2,
      60 - life.age * 10,
      28,
      life.delta > 0 ? "#7dff9a" : "#ff7b7b",
      "center",
    );
  if (page === "game" && cart.x < 12 && post < 0)
    text(hint(), W / 2, 34, 14, "#ffe9a8", "center");
  if (debug) text("Debug", 5, H - 5, 12, "#ffd25a");
}

/** The picture at a whole number of screen pixels. */
function layout(): void {
  const dpr = devicePixelRatio || 1;
  const room = Math.min((innerWidth * dpr) / W, (innerHeight * dpr) / H);
  const k = room >= 1 ? Math.floor(room) : room;
  for (const c of [canvas, words]) {
    c.style.width = `${(W * k) / dpr}px`;
    c.style.height = `${(H * k) / dpr}px`;
  }
  words.width = Math.round(W * k);
  words.height = Math.round(H * k);
}

// ---------------------------------------------------------------- Start

let lastTime = 0;
function frame(now: number): void {
  const dt = Math.max(0, Math.min(50, now - lastTime)) / 1000;
  lastTime = now;
  readPad();
  if (page === "game") tick(dt);
  draw(ctx, show, {
    ride,
    cart,
    gone: (kind, id) => run.taken.includes(`${run.ride}:${kind[0]}:${id}`),
    last: lastRide(run, rules),
    sunset:
      current().time === "sunset"
        ? Math.min(1, Math.max(0, cart.x / ride.finish))
        : undefined,
  });
  hud();
  requestAnimationFrame(frame);
}

async function start(): Promise<void> {
  try {
    const face = new FontFace("Jersey 10", `url(${FONT_URL})`);
    document.fonts.add(await face.load());
  } catch {
    // Fall back to monospace.
  }
  byId("pause").onclick = () => {
    byId("pause").blur();
    go("paused");
  };
  addEventListener("resize", layout);
  layout();
  if (new URLSearchParams(location.search).has("dev")) sliders();
  go("title");
  requestAnimationFrame(frame);

  // For the browser check.
  Object.assign(window, {
    cartState: () => ({
      page,
      debug,
      ride: run.ride,
      name: current().name,
      x: cart.x,
      y: cart.y,
      speed: cart.vx,
      grounded: cart.grounded,
      jumping: held.size > 0,
      finish: ride.finish,
      lives: run.lives,
      carrots: run.carrots,
      pies: story.pies,
      post,
      bells: [...cart.bells],
      bellX: ride.bells[0]?.x,
      pieX: ride.pies[0]?.x,
      wheelX: ride.wheels[0]?.x0,
      chainX: ride.track.find((p) => p.chain !== undefined)?.x0,
      crashes,
      wrecked: !!show.wreck,
      /** The cart's place in the picture, in picture pixels. */
      screen: {
        x: (cart.x - show.left) * TILE,
        y: H - (cart.y - show.bottom) * TILE,
      },
      auto: auto?.length ?? null,
    }),
    /** Ride by itself, at a faster clock, stopping at a place. */
    cartDrive: (o: { auto?: boolean; clock?: number; stopAt?: number }) => {
      if (o.clock !== undefined) clock = o.clock;
      stopAt = o.stopAt ?? Infinity;
      if (o.auto !== undefined) {
        autoOn = o.auto;
        if (autoOn) plan();
        else auto = null;
      }
    },
  });
}
void start();
