// The front door (note 148): the loading view, a failed load, the title with and without a save, the Load page
// and the new game screen, by keyboard, at several window sizes. Pictures go to playtest-out/shots/front-*.png.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/front-door.mjs
import { chromium } from "playwright";
import {
  GAME_URL,
  OUT,
  clickText,
  finding,
  log,
  sleepMs,
  waitTitle,
} from "./lib.mjs";

const browser = await chromium.launch();
const errors = [];
const page = async (width, height, options = {}) => {
  const ctx = await browser.newContext({
    viewport: { width, height },
    ...options,
  });
  const p = await ctx.newPage();
  p.on("pageerror", (e) => errors.push(e.message));
  return p;
};
// Reach the game as lib.mjs does; `wait` holds the script back.
const main = async (p, wait) =>
  p.route(/\/src\/main\.ts/, async (route) => {
    await wait;
    const res = await route.fetch();
    const body = (await res.text()).replace(
      /new Phaser\.Game\(|new [\w$]+\.Game\(/,
      (m) => `window.__game = ${m}`,
    );
    await route.fulfill({ response: res, body });
  });
const shot = (p, name) =>
  p.screenshot({ path: `${OUT}/shots/front-${name}.png` });
const active = (p, key) =>
  p.waitForFunction((k) => window.__game?.scene.isActive(k), key, {
    timeout: 60000,
  });
try {
  // 1. The picture stands before the game's script has come.
  let p = await page(1120, 630);
  let release;
  const held = new Promise((r) => (release = r));
  await main(p, held);
  await p.goto(GAME_URL, { waitUntil: "commit" });
  await p.waitForFunction(
    () => document.getElementById("boot-valley")?.naturalWidth > 0,
  );
  await shot(p, "loading");
  release();
  await waitTitle(p);
  await shot(p, "title-new");
  await sleepMs(400);
  if (await p.$("#boot")) finding("the loading view is still up on the title");

  // 2. The keyboard alone starts a new game.
  await p.keyboard.press("Enter");
  await active(p, "creator");
  await sleepMs(500);
  await shot(p, "creator");
  await p.keyboard.type("Wren");
  await p.keyboard.press("ArrowDown");
  await p.keyboard.type("Alderbrook");
  await p.keyboard.press("ArrowDown");
  await p.keyboard.type("Tea");
  await sleepMs(300);
  await clickText(p, "OK");
  await p.waitForFunction(
    () => Object.keys(localStorage).some((k) => k.includes("save-slot-1")),
    null,
    { timeout: 60000 },
  );

  // 3. With a save: Continue names the farm, and Load has it.
  await p.goto(GAME_URL);
  await waitTitle(p);
  await shot(p, "title-save");
  for (const [w, h] of [
    [960, 540],
    [1920, 1080],
    [1280, 800],
    [800, 1200],
  ]) {
    await p.setViewportSize({ width: w, height: h });
    await sleepMs(500);
    await shot(p, `title-${w}`);
  }
  await p.setViewportSize({ width: 1120, height: 630 });
  await sleepMs(300);
  await clickText(p, "Load");
  await active(p, "slots");
  await sleepMs(400);
  await shot(p, "slots");
  await p.keyboard.press("Escape");
  await active(p, "title");
  await sleepMs(300);
  await p.keyboard.press("Enter");
  await active(p, "farm");
  await p.context().close();

  // 4. A script that does not come, and pictures that do not come, both say so.
  p = await page(1120, 630);
  await p.route(/\/src\/main\.ts/, (r) => r.abort());
  await p.goto(GAME_URL);
  await sleepMs(500);
  if (!(await p.isVisible("#boot-retry")))
    finding("a missing script shows no Try again");
  await shot(p, "failed");
  await p.context().close();
  p = await page(1120, 630);
  await main(p);
  await p.route(/art\/crops\/[^?]*\.png$/, (r) => r.abort());
  await p.goto(GAME_URL);
  await p
    .waitForSelector("#boot-go:not([hidden])", { timeout: 60000 })
    .catch(() => finding("missing pictures are not told"));
  await shot(p, "failed-pictures");
  await p.click("#boot-go");
  await waitTitle(p);
  if (!(await p.evaluate(() => window.__game.scene.isActive("title"))))
    finding("Play anyway did not reach the title");
  await p.context().close();
  if (errors.length) finding(`page errors: ${errors.join(" | ")}`);
  log("front door done");
} finally {
  await browser.close();
}
