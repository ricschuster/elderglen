/* global process, window, console */
// The inn's common room as the game draws it, for `review.py` to stand the lantern box in: one world pixel
// drawn as SCALE screen pixels, without the interface.
//   BASE_URL=http://localhost:5199/ node art-source/lantern-box/inn-shot.mjs out.png [tileX tileY]
import { writeFileSync } from "node:fs";
import { launch, sleepMs } from "../../scripts/playtest/lib.mjs";

const [out, tx = "8", ty = "19"] = process.argv.slice(2);
const SCALE = 3;
const { b, p } = await launch({
  fresh: true,
  context: { viewport: { width: 1280, height: 800 } },
});
try {
  for (let i = 0; i < 40; i++) {
    if (await p.evaluate(() => window.__game?.scene.isActive("farm"))) break;
    await p.keyboard.press("Enter");
    await sleepMs(300);
  }
  await sleepMs(800);
  await p.evaluate(() => window.farmState({ map: "inn", minutes: 720 }));
  await sleepMs(2000);
  await p.evaluate(([x, y]) => window.farmWalk(x, y), [+tx, +ty]);
  await sleepMs(5000);
  const view = await p.evaluate((scale) => {
    const g = window.__game;
    for (const s of g.scene.getScenes(true))
      if (s.scene.key !== "farm") s.scene.setVisible(false);
    const c = g.scene.getScene("farm").cameras.main;
    c.stopFollow();
    c.removeBounds();
    c.setZoom(scale);
    c.centerOn(12 * 16, 17 * 16);
    return { w: c.width, h: c.height, x: c.x, y: c.y };
  }, SCALE);
  await sleepMs(1000);
  const info = await p.evaluate(() => {
    const c = window.__game.scene.getScene("farm").cameras.main;
    const r = window.__game.canvas.getBoundingClientRect();
    return {
      left: c.worldView.x,
      top: c.worldView.y,
      width: c.worldView.width,
      height: c.worldView.height,
      canvas: [r.x, r.y, r.width, r.height, window.__game.canvas.width],
      where: window.farmDebug().player ?? null,
    };
  });
  await p.screenshot({ path: out });
  writeFileSync(
    out.replace(/png$/, "json"),
    JSON.stringify({ ...view, ...info }),
  );
  console.log(JSON.stringify({ ...view, ...info }));
} finally {
  await b.close();
}
