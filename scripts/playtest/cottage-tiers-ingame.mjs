// Step 6 A4 look: the farm yard with the cottage at house tiers 0 to 3 (and tier 2 at night).
//   node scripts/playtest/cottage-tiers-ingame.mjs <out dir>
// Writes tier<N>-<day|night>.png (screen crops of the cottage) and a JSON line per shot.
import { launch, sleepMs } from "./lib.mjs";

const out = process.argv[2];
const shots = [
  [0, 600],
  [1, 600],
  [2, 600],
  [3, 600],
  [2, 1260],
  [1, 1260],
];
for (const [tier, minutes] of shots) {
  const { b, p } = await launch({
    fresh: true,
    context: { viewport: { width: 1600, height: 1000 } },
  });
  for (let i = 0; i < 40; i++) {
    if (
      await p.evaluate(() =>
        window.__game?.scene
          .getScenes(true)
          .some((s) => s.scene.key === "farm"),
      )
    )
      break;
    await p.keyboard.press("Enter");
    await sleepMs(300);
  }
  await sleepMs(800);
  await p.evaluate(
    ({ tier, minutes }) => {
      window.__game.registry.set("worldZoom", 150);
      window.farmState({ map: "farm", minutes, houseTier: tier });
    },
    { tier, minutes },
  );
  await sleepMs(6000);
  // Park the camera on the cottage (the player stands below the door).
  await p.evaluate(() => {
    const cam = window.__game.scene.getScene("farm").cameras.main;
    cam.stopFollow();
    cam.centerOn(62 * 16 + 8, 12 * 16 - 60);
  });
  await sleepMs(500);
  const r = await p.evaluate(() => {
    const s = window.__game.scene.getScene("farm");
    const cam = s.cameras.main;
    const z = cam.zoom;

    const wx = 62 * 16 + 8 - 80;
    const wy = 12 * 16 - 150;
    const rect = document.querySelector("canvas").getBoundingClientRect();
    const k = rect.width / cam.width;
    return {
      x: rect.left + (wx - cam.worldView.x) * z * k,
      y: rect.top + (wy - cam.worldView.y) * z * k,
      w: 160 * z * k,
      h: 160 * z * k,
      z,
    };
  });
  const name = `tier${tier}-${minutes > 1000 ? "night" : "day"}`;
  console.log(name, JSON.stringify(r));
  await p.screenshot({
    path: `${out}/${name}.png`,
    clip: {
      x: Math.max(0, r.x),
      y: Math.max(0, r.y),
      width: Math.min(r.w, 1600 - Math.max(0, r.x)),
      height: Math.min(r.h, 1000 - Math.max(0, r.y)),
    },
  });
  await b.close();
}
