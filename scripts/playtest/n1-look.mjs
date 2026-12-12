// N1 look: farm clear 20:00, farm rain noon and 23:00, cottage interior 21:00 winter with a lamp.
//   BASE_URL=http://localhost:5199/ node scripts/playtest/n1-look.mjs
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
    "farm-clear-2000",
    { map: "farm", minutes: 1200, season: "summer", weather: "sunny" },
  ],
  [
    "farm-rain-1200",
    { map: "farm", minutes: 720, season: "summer", weather: "rainy" },
  ],
  [
    "farm-rain-2300",
    { map: "farm", minutes: 1380, season: "summer", weather: "rainy" },
  ],
  [
    "house-winter-2100",
    {
      map: "house",
      houseTier: 2,
      minutes: 1260,
      season: "winter",
      weather: "sunny",
    },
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
    const sc = m.getScene("farm");
    if (name.startsWith("house")) {
      let n = 0;
      for (let y = 2; y < 14 && n < 2; y++)
        for (let x = 2; x < 14 && n < 2; x++)
          if (sc.state.furniture.add("house", x, y, "oil-lamp", 0)) n++;
      sc.render();
    }
  }, name);
  await sleepMs(1200);
  await p.screenshot({ path: `${out}/n1-${name}.png` });
  console.log("shot", name);
}
await b.close();
