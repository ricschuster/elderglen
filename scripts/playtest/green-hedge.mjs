// Visits the Harvest Showing and Hollow Eve in both years (note 147 M7): takes pictures at the festivals'
// hours, and walks a maze from the plaza to its chest with the arrow keys.
// Run with `npm run dev` going: node scripts/playtest/green-hedge.mjs [green|odd|even]
import { mkdirSync, readFileSync } from "node:fs";
import {
  launch,
  Bot,
  log,
  sleepMs,
  finding,
  findings,
  OUT as ROOT_OUT,
} from "./lib.mjs";

const only = process.argv[2];
const OUT = `${ROOT_OUT}/green-hedge`;
mkdirSync(OUT, { recursive: true });
const mapOf = (id) =>
  JSON.parse(
    readFileSync(
      new URL(`../../src/content/maps/${id}.json`, import.meta.url),
      "utf8",
    ),
  );
const { b, p, errs } = await launch({ fresh: true });
const bot = new Bot(p, errs);
bot.skipScenes = true;
const shot = (tag) => p.screenshot({ path: `${OUT}/${tag}.png` });
const farm = (fn, arg) =>
  p.evaluate(
    `(${fn})(window.__game.scene.getScene("farm"), ${JSON.stringify(arg)})`,
  );
/** The same, in a large window that shows most of the map. */
const wide = async (tag) => {
  const was = p.viewportSize();
  await p.setViewportSize({ width: 1600, height: 1000 });
  await sleepMs(700);
  await shot(`${tag}-wide`);
  await p.setViewportSize(was);
  await sleepMs(400);
};
let hints = true;
const goto = async (patch) => {
  await p.evaluate((x) => window.farmState(x), {
    season: "fall",
    weather: "sunny",
    ...patch,
  });
  await sleepMs(1500);
  await bot.dismissModals();
  if (hints) await p.keyboard.press("KeyG");
  hints = false;
  await sleepMs(500);
};
const place = (x, y) =>
  farm(
    (f, at) => {
      f.pos = { x: (at[0] + 0.5) * 16, y: (at[1] + 1) * 16 - 2 };
    },
    [x, y],
  );
const tile = () =>
  farm((f) => [Math.floor(f.pos.x / 16), Math.floor((f.pos.y - 1) / 16)]);

async function green() {
  for (const [minutes, x, y] of [
    [780, 16, 11],
    [780, 17, 18],
    [1020, 9, 14],
    [1200, 16, 11],
    [1200, 9, 6],
    [1260, 27, 11],
  ]) {
    await goto({ year: 1, dayOfSeason: 9, minutes, map: "green" });
    await place(x, y);
    await sleepMs(700);
    await shot(`green-${minutes}-${x}-${y}`);
    if (x === 16) await wide(`green-${minutes}`);
  }
}

/** The steps from a tile to another on the map's own open cells. */
function route(id, from, to) {
  const map = mapOf(id);
  const shut = map.layers.find((l) => l.name === "collision").data;
  const back = new Map([[String(from), null]]);
  const queue = [from];
  for (const at of queue) {
    if (String(at) === String(to)) break;
    for (const [dx, dy] of [
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
    ]) {
      const next = [at[0] + dx, at[1] + dy];
      if (shut[next[1] * map.width + next[0]] || back.has(String(next)))
        continue;
      back.set(String(next), at);
      queue.push(next);
    }
  }
  const out = [];
  for (let at = to; at; at = back.get(String(at))) out.unshift(at);
  return out;
}

/** Walk one tile with a held arrow key, until the feet stand near the middle of it. */
async function stepTo([x, y]) {
  for (const axis of ["x", "y"]) {
    const want = axis === "x" ? x * 16 + 8 : y * 16 + 11;
    const at = () => farm((f, a) => f.pos[a], axis);
    const off = want - (await at());
    if (Math.abs(off) < 4) continue;
    const key = {
      x: ["ArrowLeft", "ArrowRight"],
      y: ["ArrowUp", "ArrowDown"],
    }[axis][off > 0 ? 1 : 0];
    await p.keyboard.down(key);
    for (let i = 0; i < 80; i++) {
      if ((want - (await at())) * Math.sign(off) < 3) break;
      await sleepMs(10);
    }
    await p.keyboard.up(key);
  }
}

/** How long the scene takes to make a map, in ms: a first visit, then a second. */
async function enterMs(id) {
  const times = [];
  for (const map of [id, "green", id]) {
    const ms = await farm(
      (f, to) =>
        new Promise((done) => {
          let shut = 0;
          f.events.once("shutdown", () => (shut = performance.now()));
          f.events.once("create", () => done(performance.now() - shut));
          f.travel(to, "door");
        }),
      map,
    );
    if (map === id) times.push(Math.round(ms));
    await sleepMs(800);
  }
  log(`${id}: made in ${times[0]} ms, again in ${times[1]} ms`);
}

async function maze(id, year, chest) {
  await goto({ year, dayOfSeason: 21, minutes: 1200, map: "green" });
  await enterMs(id);
  for (const minutes of [1200, 1320]) {
    await goto({ year, dayOfSeason: 21, minutes, map: id });
    await shot(`${id}-${minutes}-plaza`);
    await wide(`${id}-${minutes}`);
  }
  const way = route(id, await tile(), [chest[0] - 1, chest[1]]);
  log(`${id}: ${way.length} tiles to the chest`);
  for (const [i, cell] of way.entries()) {
    await stepTo(cell);
    if (i % Math.ceil(way.length / 5) === 4) await shot(`${id}-walk-${i}`);
  }
  await p.keyboard.press("ArrowRight", { delay: 60 });
  await sleepMs(300);
  log(`${id}: stands at ${await tile()}`);
  await shot(`${id}-chest-shut`);
  await p.keyboard.press("KeyX");
  await sleepMs(1200);
  const said = await farm((f) => f.message ?? "");
  log(`${id}: ${said}`);
  if (!/chest holds/.test(said)) finding(`${id}: the chest gave "${said}"`);
  await shot(`${id}-chest-open`);
}

try {
  if (!only || only === "green") await green();
  if (!only || only === "odd") await maze("hedge", 1, [21, 14]);
  if (!only || only === "even") await maze("hedge-even", 2, [21, 4]);
  if (errs.length) finding(`console errors: ${errs.slice(0, 5).join(" | ")}`);
  log(findings.length ? `FINDINGS ${findings.length}` : "PASS");
  for (const x of findings)
    log(` - ${typeof x === "string" ? x : JSON.stringify(x)}`);
  process.exitCode = findings.length ? 1 : 0;
} finally {
  await b.close();
}
