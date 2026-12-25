// Look run for the tool use poses (note 146 G2): the walk cell and each swing frame for the seven
// tools on four sides, at 3 screen pixels a game pixel, to art-source/build/review/pc-g2.png, and
// real held use of the hoe, axe and can to pc-g2.gif. Needs the dev server (BASE_URL).
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import { launch, GAME_URL, sleepMs, OUT, log } from "./lib.mjs";

const REVIEW = new URL("../../art-source/build/review/", import.meta.url)
  .pathname;
fs.mkdirSync(REVIEW, { recursive: true });
const DIR = `${OUT}/swing`;
fs.rmSync(DIR, { recursive: true, force: true });
fs.mkdirSync(DIR, { recursive: true });
const { b, p, errs } = await launch({ fresh: true });
const DIRS = ["down", "right", "up", "left"];
const ALL = [
  ["hoe", "chop", "icon-hoe", [0, 150, 250, 350]],
  ["axe", "chop", "icon-axe-t1", [0, 150, 250, 350]],
  ["pickaxe", "chop", "icon-pickaxe-t3", [0, 150, 250, 350]],
  ["can", "pour", "icon-can", [0, 130, 270]],
  ["scythe", "sweep", "icon-scythe", [0, 50, 100, 150]],
  ["weapon", "sweep", "icon-good-iron-switch", [0, 50, 100, 150]],
  ["rod", "rod", "icon-good-hazel-rod", ["back", "out"]],
];
const TOOLS = process.env.GIF_ONLY ? [] : ALL;

const load = async (body) => {
  await p.goto(`${GAME_URL}?new&body=${body}`);
  await sleepMs(5000);
};
/** Pose the farmer (no icon: the walk cell) and save the game pixels round it. */
const shot = async (name, dir, kind, icon, at) => {
  const clip = await p.evaluate(
    ([dir, kind, icon, at]) => {
      const f = window.__game.scene.getScene("farm");
      f.scene.pause();
      f.cameras.main.resetFX(); // the map's fade in
      f.toolSwing.end();
      f.facing = dir;
      f.bodyName = `${dir}-0`;
      f.player.setTexture("player-body", `${dir}-0`);
      f.drawHat();
      if (icon) {
        f.toolSwing.pouring = true;
        if (kind === "rod") f.toolSwing.rod(icon, dir, at);
        else {
          f.toolSwing.start(kind, icon, dir);
          f.toolSwing.now.ms = at;
        }
        f.toolSwing.update(0, true, false, 0);
      }
      const cam = f.cameras.main;
      const r = window.__game.canvas.getBoundingClientRect();
      const s = r.width / window.__game.canvas.width;
      const k = cam.zoom * s;
      return {
        x: r.left + (f.player.x - cam.worldView.x - 26) * k,
        y: r.top + (f.player.y - cam.worldView.y - 48) * k,
        width: 52 * k,
        height: 68 * k,
      };
    },
    [dir, kind, icon, at],
  );
  await sleepMs(60);
  const path = `${DIR}/${name}.png`;
  await p.screenshot({ path, clip });
  return path;
};

const rows = [];
await load("human-m");
for (const [name, kind, icon, times] of TOOLS) {
  const row = [];
  for (const d of DIRS) {
    if (d === "up") rows.push(row.splice(0));
    row.push(await shot(`${name}-${d}-walk`, d));
    for (const [i, t] of times.entries())
      row.push(await shot(`${name}-${d}-${i}`, d, kind, icon, t));
  }
  rows.push(row);
}
if (TOOLS.length) {
  const extra = [];
  for (const [body, hat] of [
    ["dwarf-f", true],
    ["halfling-m", false],
  ]) {
    await load(body);
    if (hat)
      await p.evaluate(() => {
        const w = window.__game.registry.get("state").wardrobe;
        w.add("straw-boater");
        w.wear("straw-boater");
      });
    extra.push(await shot(`${body}-walk`, "right"));
    for (const t of [0, 150, 250, 350])
      extra.push(await shot(`${body}-${t}`, "right", "chop", "icon-hoe", t));
  }
  rows.push(extra);
  fs.writeFileSync(`${DIR}/rows.json`, JSON.stringify(rows));
  execFileSync("python3", [
    "-c",
    `import json,sys
from PIL import Image
rows=json.load(open(sys.argv[1]))
W,H=156,204
o=Image.new('RGB',(W*max(map(len,rows)),H*len(rows)),(40,40,40))
for y,r in enumerate(rows):
  for x,f in enumerate(r): o.paste(Image.open(f).convert('RGB').resize((W-4,H-4),0),(x*W,y*H))
o.save(sys.argv[2])`,
    `${DIR}/rows.json`,
    `${REVIEW}pc-g2.png`,
  ]);
}

if (!process.env.NOGIF) {
  await load("human-m");
  // A tree in front for the axe; the hoe and can work the soil. Real presses, real rules.
  const spot = await p.evaluate(() => {
    const f = window.__game.scene.getScene("farm");
    const s = f.state;
    const t = [...s.trees.each()].find(
      (t) => !f.map.isBlocked(t.x - 1, t.y) && !s.trees.at(t.x - 1, t.y),
    );
    return t && { x: t.x, y: t.y };
  });
  log("tree", JSON.stringify(spot));
  let n = 0;
  const film = async (tool, ms, held) => {
    await p.evaluate((tool) => {
      const f = window.__game.scene.getScene("farm");
      for (let i = 0; i < 12; i++) {
        f.select(i);
        const icon = f.toolSwing;
        icon.now = undefined;
        f.swingTool(true);
        if (icon.now?.icon.startsWith(`icon-${tool}`)) break;
      }
      f.toolSwing.end();
    }, tool);
    // The headless game runs too slowly to sample live: step its own loop 70 ms a frame.
    if (held) await p.keyboard.down("c");
    const film = await p.evaluate(
      async ([ms, held]) => {
        const g = window.__game;
        const f = g.scene.getScene("farm");
        g.loop.sleep();
        let now = (window.__now ??= g.loop.time + 1000);
        const out = [];
        for (let t = 0; t < ms; t += 70) {
          if (!held && t % 490 === 0) f.use();
          now += 70;
          const cam = f.cameras.main;
          const z = cam.zoom;
          const got = new Promise((done) =>
            g.renderer.snapshotArea(
              Math.round((f.pos.x - cam.worldView.x - 48) * z),
              Math.round((f.pos.y - cam.worldView.y - 56) * z),
              Math.round(96 * z),
              Math.round(80 * z),
              (img) => done(img.src),
            ),
          );
          g.step(now, 70);
          out.push(await got);
        }
        window.__now = now;
        g.loop.wake();
        return out;
      },
      [ms, held],
    );
    if (held) await p.keyboard.up("c");
    for (const src of film)
      fs.writeFileSync(
        `${DIR}/gif-${String(n++).padStart(3, "0")}.png`,
        Buffer.from(src.split(",")[1], "base64"),
      );
    log(tool, await p.evaluate(() => window.farmDebug().message));
  };
  // The bare soil south west of the door.
  await p.evaluate(() => {
    const f = window.__game.scene.getScene("farm");
    f.cameras.main.resetFX();
    f.pos = { x: f.pos.x - 56, y: f.pos.y + 32 };
    f.facing = "left";
  });
  await sleepMs(1500);
  await film("hoe", 1500, false);
  await film("can", 1500, false);
  if (spot) {
    await p.evaluate(({ x, y }) => {
      const f = window.__game.scene.getScene("farm");
      f.pos = { x: (x - 0.5) * 16, y: (y + 1) * 16 - 3 };
      f.facing = "right";
    }, spot);
    await sleepMs(900);
    await film("axe", 2500, true);
  }
  // Walking off in mid swing: the walk cell is back and the tool is gone.
  await p.keyboard.down("c");
  await sleepMs(300);
  await p.keyboard.down("ArrowDown");
  await sleepMs(400);
  log(
    "walk off",
    await p.evaluate(() => {
      const f = window.__game.scene.getScene("farm");
      return `${f.player.texture.key} tool ${f.toolSwing.tool.visible}`;
    }),
  );
  await p.keyboard.up("ArrowDown");
  await p.keyboard.up("c");
  execFileSync("ffmpeg", [
    ...["-y", "-loglevel", "error", "-framerate", "14"],
    ...["-i", `${DIR}/gif-%03d.png`],
    ...["-vf", "split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=none"],
    `${REVIEW}pc-g2.gif`,
  ]);
}
log("errors", errs.length, errs.slice(0, 3).join(" | "));
await b.close();
