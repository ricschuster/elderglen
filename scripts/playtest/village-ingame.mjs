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
// Bridges, the square and the whole village (note 127 C-P2): crops centred on a tile, then a
// zoomed out frame with the interface hidden.
const SPOTS = {
  "bridge-north": [59.5, 45.5, 480, 340],
  "bridge-middle": [59.5, 61.5, 480, 340],
  "bridge-south": [59.5, 91.5, 480, 340],
  square: [75, 69.5, 520, 420],
};
for (const [id, [tx, ty, cw, ch]] of Object.entries(SPOTS)) {
  const box = await p.evaluate(
    ({ tx, ty, cw, ch }) => {
      const s = window.__game.scene.getScene("farm");
      const cam = s.cameras.main;
      cam.stopFollow();
      cam.centerOn(tx * 16, ty * 16);
      return new Promise((res) =>
        setTimeout(() => {
          const rect = document.querySelector("canvas").getBoundingClientRect();
          const z = cam.zoom * (rect.width / cam.width);
          res({
            x: rect.left + (tx * 16 - cw / 2 - cam.worldView.x) * z,
            y: rect.top + (ty * 16 - ch / 2 - cam.worldView.y) * z,
            w: cw * z,
            h: ch * z,
          });
        }, 500),
      );
    },
    { tx, ty, cw, ch },
  );
  const x = Math.max(0, box.x);
  const y = Math.max(0, box.y);
  console.log(id, JSON.stringify(box));
  await p.screenshot({
    path: `${out}/${id}-${season}.png`,
    clip: {
      x,
      y,
      width: Math.min(box.w, 1600 - x),
      height: Math.min(box.h, 1000 - y),
    },
  });
}
// The whole built part (x 15 to 110, y 5 to 105): zoom out, hide the interface cameras.
await p.evaluate(() => {
  window.__game.registry.set("worldZoom", 25);
  const s = window.__game.scene.getScene("farm");
  s.cameras.main.stopFollow();
  s.cameras.main.setZoom(0.55);
  s.cameras.main.centerOn(62 * 16, 55 * 16);
  for (const sc of window.__game.scene.getScenes(true))
    if (sc.scene.key !== "farm") sc.cameras.main.setVisible(false);
  for (const c of s.cameras.cameras)
    if (c !== s.cameras.main) c.setVisible(false);
});
await sleepMs(1200);
await p.evaluate(() =>
  window.__game.scene.getScene("farm").cameras.main.centerOn(62 * 16, 55 * 16),
);
await sleepMs(500);
console.log(
  "village",
  JSON.stringify(
    await p.evaluate(() => {
      const c = window.__game.scene.getScene("farm").cameras.main;
      return {
        zoom: c.zoom,
        view: [
          c.worldView.x,
          c.worldView.y,
          c.worldView.width,
          c.worldView.height,
        ],
      };
    }),
  ),
);
await p.screenshot({ path: `${out}/village-${season}.png` });
await b.close();
