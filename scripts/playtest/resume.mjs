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
  // Passed out in the village, and the app closed on the morning's report: the day begins at home (note 148).
  await p.evaluate(
    () =>
      void window.__game.scene
        .getScene("farm")
        .scene.restart({ map: "hearthwell" }),
  );
  await sleepMs(2200);
  await bot.dismissModals();
  await p.evaluate(() => void window.__game.scene.getScene("farm").endDay());
  await sleepMs(1500);
  await p.reload();
  await waitTitle(p);
  await clickText(p, "Continue");
  await sleepMs(4000);
  await bot.dismissModals();
  const woke = await bot.dbg().catch(() => undefined);
  if (woke?.map !== "house") finding(`after passing out: woke in ${woke?.map}`);
  else log("after passing out: wakes at home");
} finally {
  await b.close();
}
log(`FINDINGS: ${findings.length ? findings.join("\n") : "none"}`);
process.exit(findings.length ? 1 : 0);
