// What the first fresh player stumbled on (note 148), as pictures and checks: door names in the village, a click out of
// reach, the end the day key, the bin's words and the name tags in the store.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/first-player.mjs
import { Bot, OUT, finding, findings, launch, log, sleepMs } from "./lib.mjs";

const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 1120, height: 630 } },
});
try {
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  await bot.dismissModals();
  const shot = (n) =>
    p.screenshot({ path: `${OUT}/shots/first-player-${n}.png` });
  // A far plant: a click on it with the can walks up and waters it.
  const at = await p.evaluate(() => {
    const s = window.__game.registry.get("state");
    const { x, y } = window.farmDebug().tile;
    s.farm.plots.set(`${x},${y + 3}`, {
      tilled: true,
      wateredToday: false,
      crop: { id: "parsnip", daysGrown: 1, harvests: 0 },
    });
    const f = window.__game.scene.getScene("farm");
    f.select(1);
    const c = f.cameras.main;
    const k = window.__game.scale.displayScale;
    return {
      x: ((x * 16 + 8 - c.worldView.x) * c.zoom + c.x) / k.x,
      y: (((y + 3) * 16 + 8 - c.worldView.y) * c.zoom + c.y) / k.y,
      key: `${x},${y + 3}`,
    };
  });
  await p.mouse.move(at.x, at.y);
  await p.mouse.down();
  await p.mouse.up();
  await sleepMs(2500);
  const wet = await p.evaluate(
    (key) =>
      window.__game.registry.get("state").farm.plots.get(key)?.wateredToday,
    at.key,
  );
  log("a click on a far plant waters it:", wet);
  if (!wet) finding("a click on a far plant did not water it");
  await shot("far");
  // The key that ends the day asks first.
  const day = () =>
    p.evaluate(() => window.__game.registry.get("state").day.clock.day);
  const before = await day();
  await p.keyboard.press("KeyZ");
  await sleepMs(600);
  if (!(await bot.snap()).scenes.includes("bed") || (await day()) !== before)
    finding("Z did not ask before ending the day");
  await p.keyboard.press("Escape");
  await sleepMs(400);
  const go = async (map, x, y) => {
    await p.evaluate(
      ([map, x, y]) => {
        window.__game.registry.get("state").day.clock.minutes = 660;
        window.__game.scene
          .getScene("farm")
          .scene.restart({ map, entry: "door", x, y });
      },
      [map, x, y],
    );
    await sleepMs(3500);
  };
  const tag = (words) =>
    p.evaluate(
      (w) =>
        window.__game.scene
          .getScene("farm")
          .labelTags.some((t) => t.o.text === w && t.o.alpha > 0.9),
      words,
    );
  await go("hearthwell", 26, 47);
  await bot.walkTo(26, 46);
  await sleepMs(900);
  if (!(await tag("Library"))) finding("the library door has no name");
  await shot("library");
  await bot.walkTo(88, 19);
  await sleepMs(900);
  if (!(await tag("Village Hall"))) finding("the hall door has no name");
  await shot("hall");
  await go("general-store", 6, 32);
  await sleepMs(600);
  await shot("store");
  if (errs.length) finding(errs.slice(0, 3).join(" ; "));
} catch (e) {
  finding(e.message);
} finally {
  await b.close();
}
log("FINDINGS:", findings.length ? findings : "none");
process.exit(findings.length ? 1 : 0);
