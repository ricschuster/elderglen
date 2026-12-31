// Outdoor heart events after dark (note 129): the stage is lit for the hour it plays at.
// Pictures only, for the owner's look: event-night-<name>.png in art-source/build/review/.
// Run: npm run dev, then `node scripts/playtest/event-night-look.mjs`. Exit code 1 on a failed check.
import { launch, Bot, log, sleepMs } from "./lib.mjs";

const OUT = "art-source/build/review/";
const SHOTS = [
  // name, event, the farm's clock, weather, replay, whether the stage is dark
  ["square", "cuthbert-square-6", 1140, "sunny", false, true],
  ["path", "aurelle-river-path-2", 1230, "sunny", false, true],
  ["path-rain", "aurelle-river-path-2", 1230, "rainy", false, true],
  ["dock", "rushie-dock-10", 1190, "sunny", false, true],
  ["noon", "cuthbert-square-6", 720, "sunny", false, false],
  ["replay", "aurelle-river-path-2", 720, "sunny", true, true],
];
const w = await launch({ fresh: true });
let failed = 0;
try {
  w.bot = new Bot(w.p, w.errs);
  for (const [name, id, minutes, weather, replay, dark] of SHOTS) {
    await w.p.evaluate((p) => window.farmState(p), {
      season: "fall",
      dayOfSeason: 3,
      minutes,
      weather,
      map: "hearthwell",
      entry: "from_farm",
    });
    await sleepMs(900);
    await w.p.evaluate(
      (d) => window.__game.scene.getScene("farm").open("heart-event", d),
      { id, replay },
    );
    await sleepMs(3500);
    const night = await w.p.evaluate(() => {
      const sc = window.__game.scene.getScene("heart-event");
      return sc.children.list.some(
        (o) =>
          o.type === "RenderTexture" && o.depth === 1000 && o.blendMode === 2,
      );
    });
    if (night !== dark) failed += 1;
    log(night === dark ? "pass" : "FAIL", name, night ? "dark" : "day");
    await w.p.screenshot({ path: `${OUT}event-night-${name}.png` });
    await w.p.evaluate(() =>
      window.__game.scene.getScene("heart-event").close(),
    );
    await sleepMs(300);
  }
  if (w.errs.length) {
    failed += 1;
    log("FAIL page errors", w.errs.slice(0, 3).join(" | "));
  }
} finally {
  await w.b.close();
}
log(failed ? `${failed} failed` : "all passed");
process.exit(failed ? 1 : 0);
