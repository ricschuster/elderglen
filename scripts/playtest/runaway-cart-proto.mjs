// Checks the standalone page of The Runaway Cart in a real browser, opened from
// disk: input, pause, crashes, the run over the rides, and screenshots.
// Run `npm run proto:runaway-cart` first.
import { fileURLToPath, pathToFileURL } from "node:url";
import { chromium } from "playwright";

const root = fileURLToPath(new URL("../../", import.meta.url));
const dir = `${root}art-source/build/review`;
const URL_PAGE = pathToFileURL(`${dir}/runaway-cart.html`).href;

let passed = 0;
let failed = 0;
const check = (name, ok, extra = "") => {
  if (ok) passed++;
  else failed++;
  console.log(`${ok ? "ok  " : "FAIL"} ${name} ${extra}`);
};
const errors = [];

const browser = await chromium.launch();
try {
  const open = async (options = {}) => {
    const context = await browser.newContext({
      viewport: { width: 1152, height: 648 },
      ...options,
    });
    const page = await context.newPage();
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
    await page.goto(URL_PAGE);
    await page.waitForFunction(() => window.cartState);
    return page;
  };
  const state = (p) => p.evaluate(() => window.cartState());
  const drive = (p, o) => p.evaluate((a) => window.cartDrive(a), o);
  const until = (p, body, timeout = 60000) =>
    p.waitForFunction(
      `(() => { const s = window.cartState(); return ${body}; })()`,
      null,
      { timeout, polling: "raf" },
    );
  const press = (p, name) => p.getByRole("button", { name }).click();
  const shot = (p, name) =>
    p.screenshot({ path: `${dir}/runaway-cart-${name}.png` });
  const airborne = async (p, name) => {
    await until(p, "!s.grounded", 3000).then(
      () => check(name, true),
      () => check(name, false),
    );
    await until(p, "s.grounded", 3000).catch(() => {});
  };

  // Keyboard.
  let p = await open();
  await p.keyboard.press("Space");
  check("keys: title to ride card", (await state(p)).page === "intro");
  await p.keyboard.press("Space");
  check("keys: ride card to ride", (await state(p)).page === "game");
  await p.waitForTimeout(500);
  await shot(p, "1-ride-start");
  for (const key of ["Space", "ArrowUp", "w", "x"]) {
    await p.keyboard.down(key);
    await airborne(p, `keys: ${key} hops`);
    await p.keyboard.up(key);
  }

  // Pause.
  for (const key of ["Escape", "p"]) {
    await p.keyboard.press(key);
    const a = await state(p);
    await p.waitForTimeout(200);
    const b = await state(p);
    check(`pause: ${key} stops the cart`, a.page === "paused" && a.x === b.x);
    await p.keyboard.press(key);
    check(`pause: ${key} goes on`, (await state(p)).page === "game");
  }
  await p.evaluate(() => dispatchEvent(new Event("blur")));
  check("pause: losing focus pauses", (await state(p)).page === "paused");

  // Mouse and touch.
  p = await open();
  await press(p, "Start");
  await press(p, "Go");
  await p.mouse.move(600, 400);
  await p.mouse.down();
  await airborne(p, "mouse hops");
  await p.mouse.up();
  const touch = await open({ hasTouch: true, isMobile: true });
  await touch.getByRole("button", { name: "Start" }).tap();
  await touch.touchscreen.tap(100, 100);
  check(
    "touch: tap anywhere starts the ride",
    (await state(touch)).page === "game",
  );
  await touch.waitForTimeout(100);
  await touch.touchscreen.tap(600, 300);
  await airborne(touch, "touch hops");
  await touch.context().close();

  // Closing the page in the air counts as the fall.
  p = await open();
  await press(p, "Start");
  await press(p, "Go");
  await p.keyboard.down("Space");
  await until(p, "!s.grounded", 3000);
  await p.reload();
  await p.waitForFunction(() => window.cartState);
  await press(p, /Go on/);
  check("leaving in the air costs a life", (await state(p)).lives === 2);

  // A crash after a post goes back to it.
  p = await open();
  await press(p, "Start");
  await drive(p, { auto: true, clock: 8 });
  await press(p, "Go");
  await until(p, "s.post >= 0 || s.page !== 'game'");
  await drive(p, { auto: false, clock: 2 });
  await until(p, "s.wrecked");
  const hit = await state(p);
  check("crash: costs a life", hit.lives === 2, `lives ${hit.lives}`);
  await until(p, "!s.wrecked");
  await drive(p, { clock: 0 });
  const back = await state(p);
  check(
    "crash: restarts at the post",
    back.post === 0 && back.x < hit.x && back.x > 20,
    `post ${back.post} x ${back.x.toFixed(1)} from ${hit.x.toFixed(1)}`,
  );

  // The save holds, then all lives go.
  await p.reload();
  await p.waitForFunction(() => window.cartState);
  await press(p, /Go on/);
  const resumed = await state(p);
  check("save: goes on at the post", resumed.post === 0 && resumed.lives === 2);
  await press(p, "Go");
  await drive(p, { clock: 8 });
  await until(
    p,
    "((window.least = Math.min(window.least ?? 9, s.lives)), s.page === 'over')",
  );
  const end = await state(p);
  check("lives gone: over card on the third crash", end.crashes === 2);
  check(
    "lives: the count never shows 0",
    (await p.evaluate(() => window.least)) === 1,
  );
  await p.waitForTimeout(700);
  await press(p, /Start over/);
  const again = await state(p);
  check(
    "over: starts again at ride 1",
    again.ride === 0 && again.lives === 3 && again.post === -1,
  );

  // A whole run by the rider.
  p = await open();
  await press(p, "Start");
  await drive(p, { auto: true, clock: 1 });
  await press(p, "Go");
  await until(p, "!s.grounded && s.x > 20");
  await p.waitForTimeout(180);
  await drive(p, { clock: 0 });
  await shot(p, "2-mid-jump");
  for (let ride = 0; ride < 6; ride++) {
    if (ride > 0) await press(p, "Go");
    if (ride === 1) {
      await drive(p, { clock: 3 });
      await until(p, "s.grounded && s.speed > 10.5 && s.x > 20");
      await drive(p, { clock: 0 });
      await shot(p, "3-downhill");
    }
    // A machine in use: ride onto it, stop the clock and take the picture.
    const machine = async (at, name) => {
      await drive(p, { clock: 3, stopAt: at });
      await until(p, `s.x >= ${at}`);
      await p.waitForTimeout(400);
      await shot(p, name);
    };
    if (ride === 2) await machine((await state(p)).wheelX + 6, "wheel");
    if (ride === 4) await machine((await state(p)).chainX + 5.5, "hanging");
    if (ride === 3) {
      const { bellX } = await state(p);
      await drive(p, { clock: 2, stopAt: bellX - 3.5 });
      await until(p, `s.x >= ${bellX - 3.5}`);
      await p.waitForTimeout(200);
      await shot(p, "4-bell-before");
      await drive(p, { clock: 1, stopAt: bellX + 4 });
      await until(p, `s.x >= ${bellX + 4}`);
      check("bell: the rider rings it", (await state(p)).bells.length > 0);
      await shot(p, "5-bell-after");
    }
    // The evening comes on along the last ride.
    if (ride === 5) await machine((await state(p)).finish * 0.6, "lastmile");
    await drive(p, { clock: 25 });
    await until(p, "s.page !== 'game'", 90000);
    const s = await state(p);
    check(
      `ride ${ride + 1} finished`,
      s.page === (ride < 5 ? "tally" : "won"),
      `page ${s.page}, crashes ${s.crashes}`,
    );
    await p.waitForTimeout(700);
    if (ride < 5) {
      if (ride === 0) {
        // A finished ride stays finished, even from the title.
        await press(p, "Back to the title");
        await press(p, "Go on: The Long Drop");
      } else await press(p, "Next ride");
      check(`ride ${ride + 2} begins`, (await state(p)).ride === ride + 1);
    }
  }
  await shot(p, "6-won");

  // The hidden ride, from Debug.
  await press(p, "Back to the title");
  await press(p, "Debug");
  check(
    "debug: lists all seven",
    (await p.locator("#card .row").count()) === 8,
  );
  await p.getByRole("button", { name: "Start", exact: true }).nth(6).click();
  const cellar = await state(p);
  check(
    "cellar: takes the third place",
    cellar.name === "The Root Cellar" && cellar.ride === 2,
    `${cellar.name} at ${cellar.ride}`,
  );
  check(
    "cellar: the ride card tells the surprise",
    (await p.locator("#card").innerText()).includes("secret hatch"),
  );
  await drive(p, { auto: true, clock: 1, stopAt: 128 });
  await press(p, "Go");
  await drive(p, { clock: 4 });
  await until(p, "s.x >= 128");
  await p.waitForTimeout(300);
  await shot(p, "cellar");
  await drive(p, { clock: 25 });
  await until(p, "s.page !== 'game'", 60000);
  check("cellar: finished", (await state(p)).page === "tally");

  // The endless line: ride it, crash, and the best score is kept.
  await p.goto(URL_PAGE);
  await p.waitForFunction(() => window.cartState);
  await press(p, "The Endless Line");
  await press(p, "Start");
  await drive(p, { auto: true, clock: 6, stopAt: 1e9 });
  await press(p, "Go");
  await until(p, "s.x > 300 || s.page !== 'game'");
  await drive(p, { clock: 0 });
  await shot(p, "endless");
  const far = await state(p);
  check(
    "endless: rides with a live score",
    far.endless && far.page === "game" && far.score > 300,
    `score ${far.score}`,
  );
  await drive(p, { auto: false, clock: 6 });
  await until(p, "s.page === 'over'");
  const done = await state(p);
  check("endless: one life", done.crashes === 1 && done.best === done.score);
  await shot(p, "endless-over");
  await p.reload();
  await p.waitForFunction(() => window.cartState);
  check("endless: best is kept", (await state(p)).best === done.score);

  // Debug leaves the save alone, and ?dev has the sliders.
  await p.goto(`${URL_PAGE}?dev`);
  await p.waitForFunction(() => window.cartState);
  await press(p, "Debug");
  await p.getByRole("button", { name: "Post 2" }).nth(1).click();
  const dbg = await state(p);
  check(
    "debug: a ride from a post",
    dbg.debug && dbg.ride === 1 && dbg.post === 1,
  );
  await p.keyboard.press("n");
  check("debug: N is the next ride", (await state(p)).ride === 2);
  await p.keyboard.press("b");
  check("debug: B is the ride before", (await state(p)).ride === 1);
  check("dev: sliders shown", (await p.locator("#sliders input").count()) > 10);
  await p.locator("#sliders input").first().fill("9");
  check("dev: a slider rebuilds", (await state(p)).ride === 1);
} finally {
  await browser.close();
}
check("no console errors", errors.length === 0, errors.join(" | "));
console.log(`${passed} passed, ${failed} failed`);
process.exitCode = failed ? 1 : 0;
