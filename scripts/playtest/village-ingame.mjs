// Village building pictures in game (note 127 C-P1): every lot, door over its door tile.
//   node scripts/playtest/village-ingame.mjs <out dir> [season] [hall]
// `season` is spring (default) or winter; give `hall` as a third argument for the restored hall
// set. Writes <lot>-<season>.png crops (the hall also <state>) and a JSON line per shot.
import { launch, sleepMs } from "./lib.mjs";

const out = process.argv[2];
const season = process.argv[3] ?? "spring";
const restored = process.argv[4] === "hall";
// Lot centre column, door row (tiles) from the town plan's Lots table.
const LOTS = {
  library: [25, 43],
  "burrow-young": [36, 43],
  smithy: [46, 43],
  hatter: [39, 59],
  "general-store": [50, 59],
  "burrow-gardener": [67, 59],
  inn: [78, 59],
  "burrow-retired": [93, 59],
  outpost: [103, 59],
  healer: [50, 75],
  sawmill: [49, 87],
  hall: [87, 15],
};
const only = restored ? ["hall"] : Object.keys(LOTS);
const { b, p } = await launch({
  fresh: true,
  context: { viewport: { width: 1600, height: 1000 } },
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
await p.evaluate(
  ({ season, restored }) => {
    window.__game.registry.set("worldZoom", 70);
    const rooms = restored
      ? window.__game.scene.getScene("farm").state.hall.rooms.map((r) => r.id)
      : undefined;
    window.farmState({
      map: "hearthwell",
      minutes: 600,
      season,
      ...(rooms ? { hallRooms: rooms } : {}),
    });
  },
  { season, restored },
);
await sleepMs(6000);
for (const id of only) {
  const [dx, dy] = LOTS[id];
  const r = await p.evaluate(
    ({ dx, dy }) => {
      const s = window.__game.scene.getScene("farm");
      const cam = s.cameras.main;
      cam.stopFollow();
      cam.centerOn(dx * 16 + 8, dy * 16 - 70);
      return { hall: s.state.hall.allComplete };
    },
    { dx, dy },
  );
  await sleepMs(500);
  const box = await p.evaluate(
    ({ dx, dy }) => {
      const s = window.__game.scene.getScene("farm");
      const cam = s.cameras.main;
      const rect = document.querySelector("canvas").getBoundingClientRect();
      const k = rect.width / cam.width;
      const z = cam.zoom * k;
      return {
        x: rect.left + (dx * 16 + 8 - 200 - cam.worldView.x) * z,
        y: rect.top + (dy * 16 - 70 - 170 - cam.worldView.y) * z,
        w: 400 * z,
        h: 340 * z,
      };
    },
    { dx, dy },
  );
  const name = `${id}-${season}${restored ? "-restored" : ""}`;
  console.log(name, JSON.stringify({ ...r, ...box }));
  const x = Math.max(0, box.x);
  const y = Math.max(0, box.y);
  await p.screenshot({
    path: `${out}/${name}.png`,
    clip: {
      x,
      y,
      width: Math.min(box.w, 1600 - x),
      height: Math.min(box.h, 1000 - y),
    },
  });
}
await b.close();
