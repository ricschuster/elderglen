// N3 look: village green and farm at 21:00 spring, clear and rain.
//   BASE_URL=http://localhost:5199/ node scripts/playtest/n3-look.mjs
// Writes art-source/build/review/n1-<name>.png crops (game view only); compose by hand.
import { launch, sleepMs } from "./lib.mjs";

const out = process.argv[2] ?? "art-source/build/review";
const { b, p } = await launch({
  fresh: true,
  context: { viewport: { width: 1280, height: 720 } },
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
const shots = [
  [
    "farm-clear",
    { map: "farm", minutes: 1260, season: "spring", weather: "sunny" },
  ],
  [
    "green-clear",
    { map: "green", minutes: 1260, season: "spring", weather: "sunny" },
  ],
  [
    "green-rain",
    { map: "green", minutes: 1260, season: "spring", weather: "rainy" },
  ],
];
for (const [name, patch] of shots) {
  await p.evaluate((patch) => {
    window.__game.registry.set("worldZoom", 100);
    window.farmState(patch);
  }, patch);
  await sleepMs(3000);
  await p.evaluate((name) => {
    const m = window.__game.scene;
    if (m.isActive("name-horse")) m.stop("name-horse");
    m.resume("farm");
  }, name);
  await sleepMs(1200);
  await p.screenshot({ path: `${out}/n3-${name}.png` });
  console.log("shot", name);
}
await b.close();
