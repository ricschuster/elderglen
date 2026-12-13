// Furniture corners look (note 132 S2): the four sellers' corners side by side.
//   node scripts/playtest/furniture-corners-look.mjs
// Visits the general store, healer, library and hermit's tower, crops 9 by 7 tiles around each
// stand and writes art-source/build/review/s2-corners.png. Needs a dev server (port 5173).
import { writeFileSync, mkdirSync } from "node:fs";
import { launch, sleepMs } from "./lib.mjs";

const OUT = "art-source/build/review/s2-corners.png";
const CORNERS = [
  ["general-store", "furn-stand-human"],
  ["healer", "furn-stand-elf"],
  ["library", "furn-stand-dwarf"],
  ["hermit-tower", "furn-stand-wizard"],
];
const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 1280, height: 800 } },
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
const shots = [];
for (const [map, kind] of CORNERS) {
  await p.evaluate((m) => window.farmState({ map: m, minutes: 600 }), map);
  await sleepMs(1500);
  await p.evaluate((k) => {
    const f = window.__game.scene.getScene("farm");
    const s = f.map.services.find((q) => q.kind === k);
    const ts = f.map.tileSize;
    // Stand the player a few tiles off, then centre the camera on the stand.
    f.player.setPosition((s.x + 4.5) * ts, (s.y - 1 + 0.5) * ts);
    f.cameras.main.stopFollow();
    f.cameras.main.centerOn((s.x + 1.5) * ts, (s.y - 0.5) * ts);
  }, kind);
  await sleepMs(600);
  const clip = await p.evaluate((k) => {
    const f = window.__game.scene.getScene("farm");
    const s = f.map.services.find((q) => q.kind === k);
    const ts = f.map.tileSize;
    const cam = f.cameras.main;
    const box = f.game.canvas.getBoundingClientRect();
    const sx = box.width / f.scale.width;
    const z = cam.zoom * sx;
    const wv = cam.worldView;
    return {
      x: box.left + ((s.x - 2) * ts - wv.x) * cam.zoom * sx,
      y: box.top + ((s.y - 3) * ts - wv.y) * cam.zoom * sx,
      width: 9 * ts * z,
      height: 7 * ts * z,
    };
  }, kind);
  const c = {
    x: Math.max(0, clip.x),
    y: Math.max(0, clip.y),
    width: clip.width,
    height: clip.height,
  };
  shots.push((await p.screenshot({ clip: c })).toString("base64"));
}
const png = await p.evaluate(async (list) => {
  const imgs = await Promise.all(
    list.map(
      (d) =>
        new Promise((res) => {
          const i = new Image();
          i.onload = () => res(i);
          i.src = "data:image/png;base64," + d;
        }),
    ),
  );
  const w = Math.max(...imgs.map((i) => i.width));
  const h = Math.max(...imgs.map((i) => i.height));
  const c = document.createElement("canvas");
  c.width = w * imgs.length + 8 * (imgs.length - 1);
  c.height = h;
  const g = c.getContext("2d");
  g.fillStyle = "#222";
  g.fillRect(0, 0, c.width, c.height);
  imgs.forEach((i, n) => g.drawImage(i, n * (w + 8), 0));
  return c.toDataURL("image/png").split(",")[1];
}, shots);
mkdirSync("art-source/build/review", { recursive: true });
writeFileSync(OUT, Buffer.from(png, "base64"));
console.log(
  `furniture corners look: ${shots.length} corners, ${errs.length} errors, wrote ${OUT}`,
);
await b.close();
