// Winter track review (note 127 G9): the farm yard path near the house, two spots.
//   node scripts/playtest/farm-yard-path.mjs <out dir> [season]
import { launch, sleepMs } from "./lib.mjs";

const out = process.argv[2];
const season = process.argv[3] ?? "winter";
const { b, p } = await launch({
  fresh: true,
  context: { viewport: { width: 1600, height: 1000 } },
});
for (let i = 0; i < 40; i++) {
  if (
    await p.evaluate(() =>
      window.__game?.scene.getScenes(true).some((s) => s.scene.key === "farm"),
    )
  )
    break;
  await p.keyboard.press("Enter");
  await sleepMs(300);
}
await sleepMs(800);
await p.evaluate(
  (season) => window.farmState({ minutes: 600, season }),
  season,
);
await sleepMs(3000);
for (let i = 0; i < 3; i++) {
  await p.keyboard.press("Escape");
  await sleepMs(300);
}
await p.evaluate(() => {
  window.__game.scene.stop("orders");
  window.__game.scene.stop("name-horse");
});
await p.evaluate(() => window.__game.scene.resume("farm"));
await sleepMs(1500);
for (const [name, x, y] of [
  ["house", 900, 300],
  ["east", 1060, 330],
]) {
  await p.evaluate(
    ([x, y]) => {
      const cam = window.__game.scene.getScene("farm").cameras.main;
      cam.stopFollow();
      cam.setZoom(3);
      cam.centerOn(x, y);
    },
    [x, y],
  );
  await p.evaluate(() => {
    for (const sc of window.__game.scene.scenes)
      if (sc.scene.key !== "farm" && sc.scene.key !== "hud")
        sc.scene.setVisible(false);
  });
  await sleepMs(500);
  await p.screenshot({ path: `${out}/yard-${name}-${season}.png` });
}
await b.close();
