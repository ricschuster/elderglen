// The forest farmstead's wooden fence and yard dressing in game (note 138 O6 P3): the farmstead with its
// yard and paddocks, once with the player inside the yard and once south of the south rail
// (to read the depth sorting), summer and winter.
//   node scripts/playtest/farmstead-fence.mjs <out dir> [summer|winter]
// Writes farmstead-fence-<season>.png and -<season>-south.png; prints one JSON line.
import { launch, sleepMs } from "./lib.mjs";

const out = process.argv[2];
const which = process.argv[3];
const seasons = which ? [which] : ["summer", "winter"];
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

// The crop, in tiles: the farmstead's lot, yard and paddocks.
const BOX = { x0: 84, y0: 14, x1: 110, y1: 34 };
p.on(
  "console",
  (m) => m.type() === "error" && console.error("PAGE", m.text().slice(0, 300)),
);
p.on("pageerror", (e) => console.error("PAGEERR", String(e).slice(0, 400)));
const line = {};
for (const season of seasons) {
  await p.evaluate(
    ({ season }) => {
      window.__game.registry.set("worldZoom", 70);
      window.farmState({
        map: "forest",
        entry: "from_farmstead",
        minutes: 600,
        season,
      });
    },
    { season },
  );
  await sleepMs(4500);
  for (const [name, tile] of [
    ["", [100, 26]],
    ["-south", [100, 31]],
  ]) {
    const clip = await p.evaluate(
      ({ tile, BOX }) => {
        const s = window.__game.scene.getScene("farm");
        s.pos = { x: (tile[0] + 0.5) * 16, y: (tile[1] + 1) * 16 - 2 };
        const cam = s.cameras.main;
        cam.stopFollow();
        cam.centerOn(
          ((BOX.x0 + BOX.x1 + 1) / 2) * 16,
          ((BOX.y0 + BOX.y1 + 1) / 2) * 16,
        );
        return new Promise((res) =>
          setTimeout(() => {
            const rect = document
              .querySelector("canvas")
              .getBoundingClientRect();
            const z = cam.zoom * (rect.width / cam.width);
            res({
              x: rect.left + (BOX.x0 * 16 - cam.worldView.x) * z,
              y: rect.top + (BOX.y0 * 16 - cam.worldView.y) * z,
              w: (BOX.x1 - BOX.x0 + 1) * 16 * z,
              h: (BOX.y1 - BOX.y0 + 1) * 16 * z,
              zoom: z,
            });
          }, 700),
        );
      },
      { tile, BOX },
    );
    const x = Math.max(0, clip.x);
    const y = Math.max(0, clip.y);
    await p.screenshot({
      path: `${out}/farmstead-fence-${season}${name}.png`,
      clip: {
        x,
        y,
        width: Math.max(10, Math.min(clip.w, 1600 - x)),
        height: Math.max(10, Math.min(clip.h, 1000 - y)),
      },
    });
    line[`${season}${name}`] = Math.round(clip.zoom * 100) / 100;
  }
  line[`${season}-fence-posts`] = await p.evaluate(
    () =>
      window.__game.scene
        .getScene("farm")
        .children.list.filter(
          (o) => o.type === "Image" && /boundary-.*-post/.test(o.texture.key),
        ).length,
  );
}
console.log(JSON.stringify(line));
await b.close();
