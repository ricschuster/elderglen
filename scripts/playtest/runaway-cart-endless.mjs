// The endless line of The Runaway Cart (note 171): the test rider runs it for about 2500
// tiles at a fast clock, through several sceneries. Fails on console errors, missing
// textures or a pile of display objects; says what memory and a frame cost. Also looks at
// a finish gate and a mill trough. About a minute, one browser.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/runaway-cart-endless.mjs
import fs from "node:fs";
import {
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
const FAR = 2500;

const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 1200, height: 700 } },
});
const warnings = [];
p.on("console", (m) => {
  if (/texture|frame|missing/i.test(m.text())) warnings.push(m.text());
});

const state = () => p.evaluate(() => window.cartState?.());
const shot = async (name) => {
  await p.screenshot({ path: `${REVIEW}${name}.png` });
  log(`shot ${name}`);
};
async function until(what, test, ms = 60000) {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    if (await test()) return true;
    await sleepMs(50);
  }
  finding(`timed out: ${what} (${JSON.stringify(await state())})`);
  return false;
}
async function open(data) {
  await p.evaluate((d) => {
    delete window.cartState;
    window.__game.scene.getScene("cart-box").scene.restart(d);
  }, data);
  await until("the box", async () => !!(await state()));
}
const cdp = await p.context().newCDPSession(p);
async function heap() {
  await cdp.send("HeapProfiler.collectGarbage");
  const { usedSize } = await cdp.send("Runtime.getHeapUsage");
  return usedSize / 1e6;
}
const objects = () =>
  p.evaluate(() => ({
    objects: window.__game.scene.getScene("cart-box").children.length,
    textures: window.__game.textures.getTextureKeys().length,
  }));

try {
  await waitHooks(p);
  await toStage(p, "lantern-box");
  await waitHooks(p);
  await sleepMs(500);
  await p.evaluate(() => {
    window.__game.scene.getScene("farm").scene.launch("cart-box", {});
    window.__game.scene.pause("farm");
  });
  await until("the title", async () => (await state())?.page === "title");
  await sleepMs(500);
  await shot("cart-title-endless");
  await p.evaluate(() => {
    window.__game.scene.getScene("cart-box").startEndless();
  });
  await until("the ride card", async () => (await state()).page === "intro");

  await p.evaluate(async () => {
    const { lineRider, lineOf } = await import("/tests/runawayCartLineBot.ts");
    const scene = window.__game.scene.getScene("cart-box");
    const rider = lineRider(lineOf(scene.game_));
    window.cartDrive({ pilot: rider.pilot, go: true, clock: 8 });
  });

  const samples = [];
  const seen = [];
  let shots = 0;
  let last = "";
  let next = 250;
  await until(
    "the far end",
    async () => {
      const s = await state();
      if (s.page !== "game") return true;
      if (s.scenery !== last) {
        last = s.scenery;
        if (!seen.includes(last)) seen.push(last);
      }
      if (s.distance >= next) {
        next += 250;
        samples.push({
          at: s.distance,
          mb: await heap(),
          ...(await objects()),
        });
      }
      // Four looks, each at play speed so the picture is as a player has it.
      if (shots < 4 && s.distance > [120, 600, 1300, 2200][shots]) {
        await p.evaluate(() => window.cartDrive({ clock: 1 }));
        await sleepMs(700);
        await shot(`cart-endless-${++shots}`);
        await p.evaluate(() => window.cartDrive({ clock: 8 }));
      }
      return s.distance >= FAR;
    },
    120000,
  );
  const s = await state();
  if (s.distance < FAR) finding(`the rider stopped at ${s.distance} tiles`);
  log(
    `rode ${s.distance} tiles, score ${s.score}, sceneries ${seen.join(" ")}`,
  );
  if (seen.length < 4) finding(`only ${seen.length} sceneries`);
  for (const x of samples)
    log(
      `at ${x.at}: heap ${x.mb.toFixed(1)} MB, ${x.objects} objects, ${x.textures} textures`,
    );
  const first = samples[1];
  const end = samples.at(-1);
  if (end.objects > first.objects + 5) finding("display objects pile up");
  if (end.textures > first.textures) finding("textures pile up");
  if (end.mb > first.mb * 1.25) finding("the heap grows");
  log(
    `a frame of the picture: ${(s.cost.ms / s.cost.frames).toFixed(2)} ms mean, ${s.cost.worst.toFixed(1)} ms worst, ${s.cost.frames} frames`,
  );

  // Nobody presses: the run ends and the panel comes up.
  await p.evaluate(() => window.cartDrive({ pilot: null, clock: 3 }));
  await until("the over panel", async () => (await state()).page === "over");
  await sleepMs(900);
  await shot("cart-endless-over");
  const over = await state();
  if (over.best < FAR) finding(`the best was not kept: ${over.best}`);

  // A finish gate, just before and inside it.
  for (const [ride, name] of [
    [0, "cart-finish-gate"],
    [2, "cart-trough"],
  ]) {
    await open({ ride });
    const x = await p.evaluate((wheel) => {
      const { ride } = window.cartDrive({});
      window.__game.scene.getScene("cart-box").game_.cannotLose = true;
      return wheel
        ? (ride.wheels[2].x0 + ride.wheels[2].x1) / 2
        : ride.finish - 0.5;
    }, ride === 2);
    await p.evaluate(
      async ([at]) => {
        const { solve } = await import("/tests/runawayCartBot.ts");
        const content = (await import("/src/content/runaway-cart.json"))
          .default;
        const { ride } = window.cartDrive({});
        const jumps =
          solve({ ride, tuning: content.tuning, easy: false, post: -1 })
            .jumps ?? [];
        let release = 0;
        let steps = 0;
        const pilot = (cart) => {
          const j = jumps[0];
          const down = !!j && cart.x >= j.x - 1e-9;
          if (down) {
            release = steps + j.hold;
            jumps.shift();
          }
          return { held: steps++ < release, pressed: down };
        };
        window.cartDrive({ pilot, go: true, clock: 10, stopAt: at - 6 });
      },
      [x],
    );
    await until(name, async () => (await state()).x >= x - 6);
    await p.evaluate((at) => window.cartDrive({ clock: 1, stopAt: at }), x);
    await until(name, async () => (await state()).x >= x);
    await sleepMs(300);
    await shot(name);
  }

  if (errs.length) finding(`console errors: ${errs.join(" | ")}`);
  if (warnings.length) finding(`warnings: ${warnings.slice(0, 5).join(" | ")}`);
} finally {
  await b.close();
}
log(findings.length ? `${findings.length} findings` : "no findings");
process.exit(findings.length ? 1 : 0);
