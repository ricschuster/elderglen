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
// NL5: lit state. The four lights plus the three lanterns by day (all unlit) and at night
// (campfire lit through the core function, brazier left unlit). Crops go to nl5-<minutes>-<n>.png.
await p.evaluate(() => {
  const g = window.__game.scene.getScene("farm").state;
  for (const [x, id] of [
    [57, "keepsake-lantern"],
    [60, "hollow-lantern"],
    [63, "gourd-lantern"],
  ])
    g.placed.add("farm", { x, y: 20, id });
});
const SPOTS = [
  [57, 17],
  [60, 17],
  [63, 17],
  [66, 17],
  [57, 20],
  [60, 20],
  [63, 20],
];
for (const minutes of [600, 1320]) {
  await p.evaluate(
    async ({ minutes }) => {
      const sc = window.__game.scene.getScene("farm");
      window.farmState({ map: "farm", minutes, season: "summer" });
      if (minutes === 1320) {
        const { toggleFire } = await import("/src/core/lights.ts");
        toggleFire(sc.state, "farm", 63, 17);
        sc.render();
      }
    },
    { minutes },
  );
  await sleepMs(3000);
  // The horse naming screen opens over the farm on day one: close it.
  await p.evaluate(() => {
    const m = window.__game.scene;
    if (m.isActive("name-horse")) m.stop("name-horse");
    m.resume("farm");
  });
  await sleepMs(500);
  await p.evaluate(() => {
    const cam = window.__game.scene.getScene("farm").cameras.main;
    cam.stopFollow();
    cam.centerOn(61 * 16, 18.5 * 16);
  });
  await sleepMs(600);
  const view = await p.evaluate(() => {
    const c = window.__game.scene.getScene("farm").cameras.main;
    return { x: c.worldView.x, y: c.worldView.y, z: c.zoom };
  });
  let n = 0;
  for (const [tx, ty] of SPOTS) {
    const sx = (tx * 16 + 8 - view.x) * view.z;
    const sy = (ty * 16 - view.y) * view.z;
    const r = (90 * view.z) / 3;
    await p.screenshot({
      path: `${out}/nl5-${minutes}-${n++}.png`,
      clip: {
        x: Math.max(0, sx - r),
        y: Math.max(0, sy - r),
        width: 2 * r,
        height: 1.6 * r,
      },
    });
  }
  console.log("nl5", minutes, JSON.stringify(view));
}
await b.close();
