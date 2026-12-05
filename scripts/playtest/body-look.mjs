// Look run for the ten bodies (note 121 hookup): loads the farm with ?body=<id>, wears a hat and
// saves a cropped, upscaled screenshot of the player to art-source/build/review/hookup-<id>.png,
// and a walking frame to hookup-<id>-walk.png. `BODIES=a,b` picks bodies. Needs `npm run dev`.
import { execFileSync } from "node:child_process";
import {
  launch,
  GAME_URL,
  sleepMs,
  OUT,
  finding,
  findings,
  log,
} from "./lib.mjs";

const ids = (
  process.env.BODIES ?? "human-m,elf-f,wizard-m,halfling-f,dwarf-m"
).split(",");
const REVIEW = new URL("../../art-source/build/review/", import.meta.url)
  .pathname;
const { b, p, errs } = await launch({ fresh: true });

/** Screen rectangle of the player's cell, plus a 64 by 64 game pixel window around it. */
const where = () =>
  p.evaluate(() => {
    const f = window.__game.scene.getScene("farm");
    const cam = f.cameras.main;
    const r = window.__game.canvas.getBoundingClientRect();
    const k = (cam.zoom * r.width) / window.__game.canvas.width;
    const sx =
      r.left +
      (f.player.x - cam.worldView.x) *
        cam.zoom *
        (r.width / window.__game.canvas.width);
    const sy =
      r.top +
      (f.player.y - cam.worldView.y) *
        cam.zoom *
        (r.height / window.__game.canvas.height);
    return { sx, sy, k };
  });

async function shoot(name) {
  const { sx, sy, k } = await where();
  const half = 32 * k;
  const path = `${OUT}/shots/${name}.png`;
  await p.screenshot({
    path,
    clip: {
      x: Math.max(0, sx - half),
      y: Math.max(0, sy - half * 1.25),
      width: half * 2,
      height: half * 2,
    },
  });
  execFileSync("python3", [
    "-c",
    "import sys;from PIL import Image;i=Image.open(sys.argv[1]);i.resize((256,256),Image.NEAREST).save(sys.argv[2])",
    path,
    `${REVIEW}${name}.png`,
  ]);
}

for (const id of ids) {
  await p.goto(`${GAME_URL}?new&body=${id}`);
  await sleepMs(2500);
  await p.evaluate(() => {
    const g = window.__game;
    const f = g.scene.getScene("farm");
    const w = g.registry.get("state").wardrobe;
    w.add("straw-boater");
    w.wear("straw-boater");
    f.render?.();
  });
  await sleepMs(300);
  await shoot(`hookup-${id}`);
  await p.keyboard.down("ArrowDown");
  await sleepMs(350);
  await shoot(`hookup-${id}-walk`);
  await p.keyboard.up("ArrowDown");
  log(id, "ok");
}
for (const e of errs) finding(`console: ${e}`);
log(findings.length ? `findings: ${findings.join("; ")}` : "no findings");
await b.close();
