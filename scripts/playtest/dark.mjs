// The evening as the twenty-third fresh player met it (note 148): the farm at ten, the hall and the house. Pictures to look
// at, and a tap on the far side of the pond, which walks to the near bank.
//   BASE_URL=http://localhost:5213/ node scripts/playtest/dark.mjs
import { Bot, launch, finding, findings, log, sleepMs, OUT } from "./lib.mjs";
const { b, p, errs } = await launch({
  fresh: true,
  profile: "touch",
  scheme: "tap",
  context: { viewport: { width: 1120, height: 630 }, hasTouch: true },
});
try {
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  await bot.dismissModals();
  await p.evaluate(() => {
    const g = window.__game.registry.get("state");
    g.pet.arrived = true;
    g.goals.beginner = false;
  });
  const go = async (map, entry, minutes, name) => {
    await p.evaluate(
      ([map, entry]) =>
        void window.__game.scene.getScene("farm").scene.restart({ map, entry }),
      [map, entry],
    );
    await sleepMs(2200);
    await bot.dismissModals();
    await p.evaluate(
      (m) => window.farmState({ day: 60, minutes: m, weather: "sunny" }),
      minutes,
    );
    await sleepMs(1500);
    await p.screenshot({ path: `${OUT}/shots/dark-${name}.png` });
  };
  await go("hall", "door", 1200, "hall");
  await go("hearthwell", "from_hall", 1320, "village");
  await go("farm", "from_house", 1320, "farm");
  // Nearer the pond by the house, so that its middle is in view.
  await p.evaluate(() => {
    const s = window.__game.scene.getScene("farm");
    for (let y = 14; y < 24; y++)
      for (let x = 60; x < 78; x++)
        if (s.map.isWater(x, y)) {
          s.pos = { x: (x - 3.5) * 16, y: (y + 1) * 16 };
          return;
        }
  });
  await sleepMs(1200);
  // The middle of the pond, from the door: the farmer walks to its bank.
  const pond = await p.evaluate(() => {
    const s = window.__game.scene.getScene("farm");
    const c = s.cameras.main;
    const k = window.__game.scale.displayScale;
    const at = window.farmDebug().tile;
    for (let r = 0; r < 8; r++)
      for (let dx = 2; dx <= 12; dx++) {
        const t = { x: at.x + dx, y: at.y + r };
        const deep = [-1, 0, 1].every((i) =>
          [-1, 0, 1].every((j) => s.map.isWater(t.x + i, t.y + j)),
        );
        if (!deep) continue;
        const x = ((t.x + 0.5) * 16 - c.worldView.x) * c.zoom;
        const y = ((t.y + 0.5) * 16 - c.worldView.y) * c.zoom;
        if (y > 500 || x < 100 || x > 900) continue;
        return { t, at, x: x / k.x, y: y / k.y };
      }
    return null;
  });
  if (!pond) finding("no pond in view");
  else {
    await p.touchscreen.tap(pond.x, pond.y);
    await sleepMs(5000);
    const to = await p.evaluate(() => window.farmDebug().tile);
    const off = (v) => Math.hypot(v.x - pond.t.x, v.y - pond.t.y);
    if (off(to) < off(pond.at) - 1) log("walks to the bank", "ok", to);
    else finding(`stood still: ${JSON.stringify({ to, ...pond })}`);
  }
} catch (e) {
  finding(`crashed: ${e.message}`);
} finally {
  await b.close();
}
if (errs.length) finding(`page errors: ${errs.join(" | ")}`);
log(findings.length ? `FINDINGS: ${findings.length}` : "FINDINGS: none");
process.exit(findings.length ? 1 : 0);
