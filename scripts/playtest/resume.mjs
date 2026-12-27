// A farm goes on wherever it was left (note 148, played on the tablets): the game is closed on every kind of map and
// Continue is pressed. In the village it stopped for good: the mill wheel was made before the camera it is kept off.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/resume.mjs
import {
  Bot,
  clickText,
  finding,
  findings,
  launch,
  log,
  sleepMs,
  waitTitle,
} from "./lib.mjs";

const MAPS = [
  "hearthwell",
  "forest",
  "secret-woods",
  "mountain",
  "delta",
  "beach",
  "hall",
  "house",
];
const { b, p, errs } = await launch({ fresh: true });
try {
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  await bot.dismissModals();
  // A night first: Continue needs a save.
  await p.evaluate(() => {
    const g = window.__game.registry.get("state");
    g.pet.arrived = true;
  });
  for (const map of MAPS) {
    const before = errs.length;
    await p.evaluate(
      (map) => void window.__game.scene.getScene("farm").scene.restart({ map }),
      map,
    );
    await sleepMs(2200);
    await bot.dismissModals();
    const left = (await bot.dbg()).map;
    if (left !== map) {
      finding(`${map}: could not go there (${left})`);
      continue;
    }
    await p.reload();
    await waitTitle(p);
    await clickText(p, "Continue");
    await p
      .waitForFunction(
        () => typeof window.farmDebug === "function",
        undefined,
        {
          timeout: 15000,
        },
      )
      .catch(() => undefined);
    await sleepMs(800);
    await bot.dismissModals();
    const now = await bot.dbg().catch(() => undefined);
    if (now?.map !== map || errs.length > before)
      finding(
        `${map}: Continue came to ${now?.map} ${errs.slice(before).join(" | ").slice(0, 200)}`,
      );
    else log(`${map}: goes on`);
  }
} finally {
  await b.close();
}
log(`FINDINGS: ${findings.length ? findings.join("\n") : "none"}`);
process.exit(findings.length ? 1 : 0);
