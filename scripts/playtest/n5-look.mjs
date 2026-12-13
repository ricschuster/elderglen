// N5 look: mine floors (upper, ice, lava, shadow 35) with the worn ring, and a farm night lamp pool.
//   BASE_URL=http://localhost:5199/ node scripts/playtest/n5-look.mjs
// Writes art-source/build/review/n5-<name>.png (game view); compose into n5-mines.png by hand.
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
await p.evaluate(() => {
  const st = window.__game.registry.get("state");
  st.inventory?.add?.("glow-ring", 1);
  st.equipment.wear(st.inventory, 0, "glow-ring");
});
const shots = [
  ["upper", { map: "mine-10", minutes: 720 }],
  ["ice", { map: "mine-50", minutes: 720 }],
  ["lava", { map: "mine-90", minutes: 720 }],
  ["shadow", { map: "mine-35", minutes: 720 }],
  ["farm", { map: "farm", minutes: 1260, season: "spring", weather: "sunny" }],
];
for (const [name, patch] of shots) {
  await p.evaluate((patch) => {
    window.__game.registry.set("worldZoom", 100);
    window.farmState(patch);
  }, patch);
  await sleepMs(2500);
  await p.evaluate((name) => {
    const m = window.__game.scene;
    if (m.isActive("name-horse")) m.stop("name-horse");
    m.resume("farm");
    if (name === "farm") {
      const s = m.getScene("farm");
      const ts = s.map.tileSize;
      s.state.placed.add("farm", {
        x: Math.round(s.pos.x / ts) + 2,
        y: Math.round(s.pos.y / ts),
        id: "wood-lamp-post",
      });
    }
  }, name);
  await sleepMs(1200);
  await p.screenshot({ path: `${out}/n5-${name}.png` });
  console.log("shot", name);
}
await b.close();
