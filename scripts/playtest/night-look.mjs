// Note 129 look: lamp, brazier, campfire and torch on the farm at 19:00, 22:00 and 01:00.
//   node scripts/playtest/night-look.mjs <out dir>
// Writes night-<minutes>.png (full viewport) for the sheet to be composed from.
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
let first = true;
for (const minutes of [1140, 1320, 1500]) {
  await p.evaluate(
    ({ minutes, first }) => {
      window.__game.registry.set("worldZoom", 100);
      const g = window.__game.scene.getScene("farm").state;
      if (first)
        for (const [x, id] of [
          [57, "wood-lamp-post"],
          [60, "wood-brazier"],
          [63, "campfire"],
          [66, "torch"],
        ])
          g.placed.add("farm", { x, y: 17, id });
      window.farmState({ map: "farm", minutes, season: "summer" });
    },
    { minutes, first },
  );
  first = false;
  await sleepMs(6000);
  await p.evaluate(() => {
    const cam = window.__game.scene.getScene("farm").cameras.main;
    cam.stopFollow();
    cam.centerOn(61 * 16, 14 * 16);
  });
  await sleepMs(500);
  await p.screenshot({ path: `${out}/night-${minutes}.png` });
  console.log("shot", minutes);
}
await b.close();
