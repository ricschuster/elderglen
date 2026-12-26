// The Woodland farm (note 147, F1): a new game there, every exit and door by key both ways, the shrine.
// Run with `npm run dev` going: node scripts/playtest/woodland-farm.mjs
// (BASE_URL=http://localhost:5174/ if the dev server picked another port.) SHOTS=<folder> saves a picture at each exit.
import {
  arrived,
  launch,
  Bot,
  log,
  sleepMs,
  finding,
  findings,
} from "./lib.mjs";

const URL = process.env.BASE_URL ?? "http://localhost:5173/";
const { b, p, errs } = await launch({ fresh: true });
const KEYS = {
  up: "ArrowUp",
  down: "ArrowDown",
  left: "ArrowLeft",
  right: "ArrowRight",
};
const BACK = { up: "down", down: "up", left: "right", right: "left" };
const HOME = "farm-woodland";

/** Name, the tile to stand on, the way out, and whether it opens by walking alone. */
const EXITS = [
  ["house", [6, 6], "up", false],
  ["forest", [28, 2], "up", true],
  ["cave", [33, 1], "up", false],
  ["hearthwell", [37, 17], "right", true],
  ["beach", [22, 27], "down", true],
];

try {
  await p.goto(`${URL}?new&farm=woodland`);
  // The start takes as long as the machine needs: wait for the game, not the clock.
  await p.waitForFunction(() => typeof window.farmDebug === "function", null, {
    timeout: 30000,
  });
  await sleepMs(1000);
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  await bot.dismissModals();
  const map = async () => (await bot.dbg()).map;
  const hold = async (dir) => {
    await p.keyboard.down(KEYS[dir]);
    await sleepMs(1300);
    await p.keyboard.up(KEYS[dir]);
    await arrived(p);
  };
  if ((await map()) !== HOME) finding(`the game starts on ${await map()}`);
  for (const [name, [x, y], dir, walks] of EXITS) {
    await bot.walkTo(x, y);
    if (process.env.SHOTS)
      await p.screenshot({ path: `${process.env.SHOTS}/woodland-${name}.png` });
    await hold(dir);
    if (walks && (await map()) === HOME)
      finding(`${name}: walking out does nothing`);
    if ((await map()) === HOME) {
      await p.keyboard.press("KeyX");
      await arrived(p);
    }
    const there = await map();
    if (there === HOME) finding(`${name}: no way out`);
    await bot.dismissModals();
    await hold(BACK[dir]);
    if ((await map()) !== HOME) {
      await p.keyboard.press("KeyX");
      await arrived(p);
    }
    log(`${name}: ${there}, back on ${await map()}`);
    if ((await map()) !== HOME) {
      finding(`${name}: no way back`);
      await p.evaluate(
        (m) => window.farmState({ map: m, entry: "start" }),
        "farm",
      );
      await sleepMs(1500);
    }
    await bot.dismissModals();
  }
  await bot.walkTo(6, 23);
  log("the shrine is reached");
  for (const e of errs) finding(`console: ${e}`);
} catch (e) {
  finding(`stopped: ${e.message.slice(0, 200)}`);
} finally {
  await b.close();
}
log(findings.length ? `FINDINGS:\n- ${findings.join("\n- ")}` : "no findings");
process.exit(findings.length ? 1 : 0);
