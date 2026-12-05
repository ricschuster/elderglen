// Review sheet of the villagers on the shared bodies (note 121): each villager's down idle
// frame at 4x, 10 by 3, id under each, read from the textures the running game painted.
// Needs `npm run dev` (BASE_URL if not port 5173). Writes art-source/build/review/villagers-bodies-4x.png.
import fs from "node:fs";
import { fileURLToPath } from "node:url";
import { launch, log, sleepMs } from "./playtest/lib.mjs";

const root = fileURLToPath(new URL("../", import.meta.url));
const ids = Object.keys(
  JSON.parse(fs.readFileSync(`${root}src/content/villager-looks.json`, "utf8"))
    .looks,
);
const { b, p } = await launch({ fresh: true });
for (let i = 0; i < 40; i++) {
  const ok = await p.evaluate(() =>
    window.__game?.scene.getScenes(true).some((s) => s.scene.key === "farm"),
  );
  if (ok) break;
  await p.keyboard.press("Enter");
  await sleepMs(300);
}
const url = await p.evaluate((ids) => {
  const tm = window.__game.textures;
  const S = 4;
  const cw = 16 * S + 24;
  const ch = 36 * S + 24;
  const c = document.createElement("canvas");
  c.width = cw * 10;
  c.height = ch * 3;
  const g = c.getContext("2d");
  g.imageSmoothingEnabled = false;
  g.fillStyle = "#6a8a5a";
  g.fillRect(0, 0, c.width, c.height);
  g.font = "12px monospace";
  g.textAlign = "center";
  ids.forEach((id, i) => {
    const x = (i % 10) * cw;
    const y = Math.floor(i / 10) * ch;
    const k = `villager-${id}`;
    if (tm.exists(k))
      g.drawImage(
        tm.get(k).getSourceImage(),
        0,
        0,
        16,
        36,
        x + 12,
        y + 4,
        16 * S,
        36 * S,
      );
    g.fillStyle = "#fff";
    g.fillText(id, x + cw / 2, y + ch - 6);
  });
  return c.toDataURL("image/png");
}, ids);
fs.writeFileSync(
  `${root}art-source/build/review/villagers-bodies-4x.png`,
  Buffer.from(url.split(",")[1], "base64"),
);
log(`villager review: ${ids.length} villagers`);
await b.close();
