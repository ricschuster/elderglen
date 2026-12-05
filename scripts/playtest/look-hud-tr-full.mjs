// Full 960 by 540 shot to check the top right panel against the other HUD parts.
import { launch, sleepMs } from "./lib.mjs";
const { b, p } = await launch({
  fresh: true,
  context: { viewport: { width: 960, height: 540 } },
});
for (let i = 0; i < 40; i++) {
  const ok = await p.evaluate(() =>
    window.__game?.scene.getScenes(true).some((s) => s.scene.key === "farm"),
  );
  if (ok) break;
  await p.keyboard.press("Enter");
  await sleepMs(300);
}
await sleepMs(800);
await p.screenshot({ path: process.argv[2] });
await b.close();
