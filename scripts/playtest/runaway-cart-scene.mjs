// The Runaway Cart in the game (note 171): open it through Debug, let the test player finish
// every ride at a faster clock, then the moments to look at: a wheel, sinking track, a crash
// and the hay wagon. Fails on console errors; says what a frame of the picture costs.
// About a minute, one browser.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/runaway-cart-scene.mjs
import fs from "node:fs";
import {
  clickText,
  finding,
  findings,
  launch,
  log,
  sleepMs,
  toStage,
  waitHooks,
} from "./lib.mjs";

const REVIEW = new URL("../../art-source/build/review/", import.meta.url)
  .pathname;
fs.mkdirSync(REVIEW, { recursive: true });
const CLOCK = 16;

const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 1200, height: 700 } },
});

const state = () => p.evaluate(() => window.cartState?.());
let shots = 0;
const shot = async (what) => {
  const path = `${REVIEW}cart-scene-${++shots}.png`;
  await p.screenshot({ path });
  log(`shot ${shots}: ${what}`);
};
async function until(what, test, ms = 30000) {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    if (await test()) return true;
    await sleepMs(100);
  }
  finding(`timed out: ${what} (${JSON.stringify(await state())})`);
  return false;
}
async function card(words) {
  await sleepMs(750);
  await clickText(p, words);
  await sleepMs(300);
}
async function open(ride, post = -1) {
  await p.evaluate(
    (data) => {
      delete window.cartState;
      window.__game.scene.getScene("runaway-cart").scene.restart(data);
    },
    { ride, post },
  );
  await until("the ride card", async () => (await state())?.page === "intro");
}
/** The test player presses, as the prototype's does; planned again after a crash. */
const drive = (options) =>
  p.evaluate(async (o) => {
    const { solve } = await import("/tests/runawayCartBot.ts");
    const content = (await import("/src/content/runaway-cart.json")).default;
    const { ride } = window.cartDrive({});
    let jumps = null;
    let next = 0;
    let release = 0;
    let steps = 0;
    const plan = (post) => {
      const world = { ride, tuning: content.tuning, easy: false, post };
      jumps =
        solve({ ...world, bells: "ring" }).jumps ?? solve(world).jumps ?? [];
      next = 0;
      release = 0;
    };
    let last = -1;
    const pilot = (cart) => {
      if (!jumps || cart.time < last) plan(cart.post);
      last = cart.time;
      const j = jumps[next];
      const down = !!j && cart.x >= j.x - 1e-9;
      if (down) {
        release = steps + j.hold;
        next++;
      }
      return { held: steps++ < release, pressed: down };
    };
    window.cartDrive({ pilot, go: true, ...o });
  }, options);
/** Ride to a place and stand there. `where` gives it from the ride as built. */
async function moment(ride, where, what, post = -1) {
  await open(ride, post);
  const x = await p.evaluate(
    (src) => new Function(`return (${src})`)()(window.cartDrive({}).ride),
    where.toString(),
  );
  // Fast most of the way, then slower, so the camera and the goat are as in play.
  await drive({ clock: CLOCK, stopAt: x - 8 });
  await until(what, async () => (await state()).x >= x - 8);
  await p.evaluate((at) => {
    window.cartDrive({ clock: 1, stopAt: at });
  }, x);
  await until(what, async () => (await state()).x >= x);
  await sleepMs(200);
  await shot(what);
}

try {
  await waitHooks(p);
  await toStage(p, "lantern-box");
  await waitHooks(p);
  await sleepMs(1000);

  // Through the Debug menu, as a person would.
  await p.evaluate(() => {
    window.__game.scene.getScene("farm").open("debug");
  });
  await sleepMs(500);
  await clickText(p, "Story");
  await sleepMs(300);
  await clickText(p, "Rides");
  await sleepMs(300);
  await clickText(p, "Play");
  await until("the box opens", async () => (await state())?.page === "intro");

  // Every ride to its end.
  let frames = 0;
  let ms = 0;
  let worst = 0;
  for (let ride = 0; ride < 7; ride++) {
    if (ride) await open(ride);
    await drive({ clock: CLOCK, cannotLose: true });
    const end = ride === 5 ? "won" : "tally";
    // The hidden ride is the third of a run.
    await until(
      `ride ${ride + 1} finished`,
      async () => (await state()).page === end,
    );
    const s = await state();
    frames += s.cost.frames;
    ms += s.cost.ms;
    worst = Math.max(worst, s.cost.worst);
    log(
      `ride ${ride + 1}: x ${s.x.toFixed(0)} of ${s.finish}, lives ${s.lives}`,
    );
  }
  log(
    `a frame of the picture: ${(ms / frames).toFixed(2)} ms mean, ${worst.toFixed(1)} ms worst, ${frames} frames`,
  );

  // The card flow: on to the next ride, pause, go on, leave.
  await open(0);
  await drive({ clock: CLOCK });
  await until("the tally", async () => (await state()).page === "tally");
  await card("Next ride");
  if ((await state()).ride !== 1) finding("Next ride did not go on");
  await card("Go");
  await p.keyboard.press("Escape");
  await sleepMs(200);
  if ((await state()).page !== "paused") finding("Esc does not pause");
  await card("Leave");
  const back = await p.evaluate(() => ({
    cart: window.__game.scene.isActive("runaway-cart"),
    farm: window.__game.scene.isActive("farm"),
  }));
  if (back.cart || !back.farm) finding("Leave does not go back to the farm");
  // Blocks, so that no scene object is handed back to the script.
  await p.evaluate(() => {
    window.__game.scene.getScene("farm").scene.launch("runaway-cart", {});
    window.__game.scene.pause("farm");
  });
  await until("open again", async () => (await state())?.page === "intro");

  // One moment of each ride.
  await moment(0, (r) => r.pies[0].x - 5, "pit head, a pie");
  await moment(1, (r) => r.finish * 0.45, "long drop");
  await moment(2, (r) => (r.wheels[0].x0 + r.wheels[0].x1) / 2, "wheel");
  await moment(3, (r) => r.bells[0].x - 3, "bell line");
  await moment(
    4,
    (r) => r.track.find((q) => q.chain !== undefined).x0 + 2,
    "hanging track",
  );
  await moment(5, (r) => r.finish * 0.8, "last mile at sunset");
  await moment(6, (r) => r.finish * 0.4, "root cellar");
  await moment(
    2,
    (r) => r.wheels[1].x0 + (r.wheels[1].x1 - r.wheels[1].x0) * 0.08,
    "wheel, getting on",
  );
  await moment(
    4,
    // The far end of the first chained piece, when it has had time to sink.
    (r) => r.track.find((q) => q.chain !== undefined).x1 - 1,
    "sinking track",
  );

  // A crash: nobody presses.
  await open(0);
  await p.evaluate(() => window.cartDrive({ go: true, clock: 3 }));
  await until("a crash", async () => (await state()).phase === "crash");
  await p.evaluate(() => window.cartDrive({ clock: 1 }));
  await sleepMs(250);
  await shot("crash");

  await open(5, 1);
  await drive({ clock: 3 });
  await until(
    "the hay wagon",
    async () => (await state()).page === "won",
    60000,
  );
  await p.evaluate(() => window.cartDrive({ clock: 1 }));
  await sleepMs(900);
  await shot("hay wagon");

  if (errs.length) finding(`console errors: ${errs.join(" | ")}`);
} finally {
  await b.close();
}
log(findings.length ? `${findings.length} findings` : "no findings");
process.exit(findings.length ? 1 : 0);
