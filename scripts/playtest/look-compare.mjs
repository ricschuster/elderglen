// Same window as the Stardew study set (2050 by 1210): farm and green at the
// default zoom and at 3x, for the art direction comparison (note 125).
import { launch, sleepMs } from "./lib.mjs";
const out = process.argv[2];
const { b, p } = await launch({
  fresh: true,
  context: { viewport: { width: 2050, height: 1210 } },
});
const inFarm = () =>
  p.evaluate(() =>
    window.__game?.scene.getScenes(true).some((s) => s.scene.key === "farm"),
  );
for (let i = 0; i < 40 && !(await inFarm()); i++) {
  await p.keyboard.press("Enter");
  await sleepMs(300);
}
await sleepMs(800);
await p.keyboard.press("g");
const zoomInfo = () =>
  p.evaluate(() => window.__game.scene.getScene("farm").cameras.main.zoom);
const fading = () =>
  p.evaluate(() => {
    const fx = window.__game.scene.getScene("farm").cameras.main.fadeEffect;
    return fx.isRunning || fx.alpha > 0;
  });
for (const map of ["farm", "green"]) {
  for (const pct of [100, 150]) {
    await p.evaluate(
      ({ map, pct }) => {
        window.__game.registry.set("worldZoom", pct);
        window.farmState({ map, minutes: 600 });
      },
      { map, pct },
    );
    // Wait out the camera fade in after the map switch (it outlasts 2.5 s; a frame taken
    // mid fade is about a third darker, note 125 step 1).
    await sleepMs(500);
    for (let i = 0; i < 40 && (await fading()); i++) await sleepMs(250);
    await sleepMs(500);
    console.log(map, pct, "zoom", await zoomInfo());
    await p.screenshot({ path: `${out}/ours-${map}-${pct}.png` });
  }
}
await b.close();
