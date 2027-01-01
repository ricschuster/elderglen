// The sounds of The Runaway Cart (note 171) in the running game: open the box through Debug, let the
// test player ride for 20 seconds on a normal clock, read what the audio engine played, leave, and
// hear the farm's music come back. Under a minute, one browser.
//   BASE_URL=http://localhost:5191/ node scripts/playtest/runaway-cart-sound.mjs
import {
  finding,
  findings,
  launch,
  log,
  sleepMs,
  toStage,
  waitHooks,
} from "./lib.mjs";

const { b, p, errs } = await launch({ fresh: true });
const audio = () =>
  p.evaluate(() => ({
    events: window.farmAudio.events.map((e) => `${e.kind}:${e.id}`),
    music: window.farmAudio.currentMusic,
    errors: window.farmAudio.errors,
    loaded: window.farmAudio.loaded,
    state: window.farmAudio.state,
  }));
const wait = async (what, test) => {
  for (let i = 0; i < 100; i++) {
    if (await test()) return;
    await sleepMs(100);
  }
  finding(`timed out: ${what}`);
};

try {
  await waitHooks(p);
  await toStage(p, "lantern-box");
  await waitHooks(p);
  await p.keyboard.press("Shift");
  await sleepMs(800);
  const farm = (await audio()).music;
  await p.evaluate(() => {
    window.__game.scene.getScene("farm").scene.pause();
    window.__game.scene.getScene("farm").scene.launch("cart-box", { ride: 0 });
  });
  await wait("the ride card", () =>
    p.evaluate(() => window.cartState?.()?.page === "intro"),
  );
  await wait("the tune", async () => (await audio()).music === "runaway-cart");
  await p.evaluate(async () => {
    const { solve } = await import("/tests/runawayCartBot.ts");
    const content = (await import("/src/content/runaway-cart.json")).default;
    const { ride } = window.cartDrive({});
    const jumps = solve({ ride, tuning: content.tuning }).jumps ?? [];
    let next = 0;
    let release = 0;
    let steps = 0;
    const pilot = (cart) => {
      const j = jumps[next];
      const down = !!j && cart.x >= j.x - 1e-9;
      if (down) {
        release = steps + j.hold;
        next++;
      }
      return { held: steps++ < release, pressed: down };
    };
    window.cartDrive({ pilot, go: true, cannotLose: true });
  });
  await sleepMs(20000);
  const ridden = await audio();
  const heard = ridden.events.filter((e) => e.includes("cart"));
  const count = {};
  for (const e of heard) count[e] = (count[e] ?? 0) + 1;
  log(
    `played: ${JSON.stringify(count)}; ${ridden.loaded} files, ${ridden.state}`,
  );
  for (const want of ["ambient:cart.roll", "sfx:cart.hop", "sfx:cart.carrot"])
    if (!count[want]) finding(`not heard: ${want}`);
  if (ridden.music !== "runaway-cart") finding(`music is ${ridden.music}`);
  if (count["music:runaway-cart"] !== 1) finding("the tune restarted");
  await p.evaluate(() => {
    const m = window.__game.scene;
    m.stop("cart-box");
    m.resume("farm");
  });
  await wait("the farm's music", async () => (await audio()).music === farm);
  const after = await audio();
  log(`music: ${farm}, runaway-cart, ${after.music}`);
  if (after.errors.length) finding(`audio errors: ${after.errors.join("; ")}`);
  if (errs.length) finding(`console: ${errs.join("; ")}`);
} finally {
  await b.close();
}
log(`${findings.length} findings`);
process.exit(findings.length ? 1 : 0);
