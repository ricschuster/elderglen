// Two frames of one moment for the colour mock (note 125): the full frame
// (<out>/full.png) and the ground only (<out>/ground.png), farm at 3x, hints off.
//   node scripts/playtest/look-ground-split.mjs <out dir>
// Then: python3 scripts/art/mock_grade.py <out>/full.png <out>/ground.png <out>/graded.png
import { launch, sleepMs } from "./lib.mjs";
const out = process.argv[2];
const { b, p } = await launch({
  fresh: true,
  context: { viewport: { width: 2050, height: 1210 } },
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
await p.keyboard.press("g");
await p.evaluate(() => {
  window.__game.registry.set("worldZoom", 150);
  window.farmState({ map: "farm", minutes: 600 });
});
// Wait out the fade in after the restart, or the full frame comes out dark.
await sleepMs(6000);
// freeze the scene so both shots are the same frame
await p.evaluate(() => {
  const s = window.__game.scene.getScene("farm");
  window.__game.loop.sleep();
});
await sleepMs(300);
await p.evaluate(() => {
  const s = window.__game.scene.getScene("farm");
  s.sys.displayList.list.forEach((o) => {
    o.__v = o.visible;
  });
  window.__game.loop.wake();
});
const hideNonGround = (keepGround) =>
  p.evaluate((keepGround) => {
    const g = window.__game;
    const s = g.scene.getScene("farm");
    for (const o of s.sys.displayList.list) {
      const k = o.texture?.key ?? "";
      const ground = k.startsWith("mapart") || k.startsWith("ground");
      o.visible = keepGround ? ground && o.__v : o.__v;
    }
    for (const sc of g.scene.getScenes(true))
      if (sc.scene.key !== "farm") sc.sys.setVisible(!keepGround);
  }, keepGround);
await hideNonGround(false);
await sleepMs(50);
await p.evaluate(() => window.__game.loop.sleep());
await p.evaluate(() => window.__game.loop.step(performance.now()));
await p.screenshot({ path: `${out}/full.png` });
await hideNonGround(true);
await p.evaluate(() => window.__game.loop.step(performance.now() + 16));
await p.screenshot({ path: `${out}/ground.png` });
await b.close();
