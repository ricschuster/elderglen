// Berry bushes (note 152): full bushes in the village in spring and in the Forest in fall, one shaken with Action.
//   node scripts/playtest/berry-bushes.mjs
// Checks the prompt, the berries in the pack, the bush bare again, the rustle, the berries seen falling,
// the news and sound only once they arrive, nothing left after, and a screen opened in mid flight. The
// pictures go to art-source/build/review/berry-ingame-*.png and berry-shake-<map>.png (the fall frame by
// frame, 3x; needs python3 with PIL). Exits 1 on a failed check or a page error.
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { launch, sleepMs, waitHooks } from "./lib.mjs";

const REVIEW = "art-source/build/review";
fs.mkdirSync(REVIEW, { recursive: true });
let bad = 0;
const check = (ok, what) => {
  console.log(ok ? "ok  " : "FAIL", what);
  if (!ok) bad++;
};

const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 1280, height: 800 } },
});
try {
  await waitHooks(p);
  for (let i = 0; i < 40; i++) {
    const on = await p.evaluate(() =>
      window.__game?.scene.getScenes(true).some((s) => s.scene.key === "farm"),
    );
    if (on) break;
    await p.keyboard.press("Enter");
    await sleepMs(300);
  }
  for (const [map, season, dayOfSeason, berry] of [
    ["hearthwell", "spring", 16, "salmonberry"],
    ["forest", "fall", 9, "bramble-berry"],
  ]) {
    await p.evaluate((d) => window.farmState(d), {
      season,
      dayOfSeason,
      weather: "sunny",
      minutes: 600,
      map,
      berries: true,
    });
    await sleepMs(2500);
    // Foraging level 10: three berries a shake, the most the game's levels reach.
    await p.evaluate(() => {
      const f = window.__game.scene.getScene("farm");
      f.state.skills.gain("foraging", 1e6);
      // The level choices are made already, so none opens its screen over the shake.
      f.state.skills.setProfession("foraging", "forester");
      f.state.skills.setTopProfession("foraging", "lumberjack");
      window.__news = [];
      if (f.news.tapped) return;
      f.news.tapped = true;
      const gain = f.news.gain.bind(f.news);
      f.news.gain = (id, name, n) => {
        window.__news.push([id, n]);
        gain(id, name, n);
      };
    });
    // Stand under a full bush with open ground below it, facing up.
    const at = await p.evaluate((map) => {
      const f = window.__game.scene.getScene("farm");
      const bush = f.state.berries
        .save()
        .find(
          (r) =>
            r.map === map &&
            f.map.scenery.some(
              (m) => m.x === r.x && m.y === r.y && m.art === "bush-a",
            ) &&
            !f.map.isBlocked(r.x, r.y + 1) &&
            !f.state.trees.at(r.x, r.y + 1) &&
            !f.state.rocks.at(r.x, r.y + 1),
        );
      f.pos = { x: (bush.x + 0.5) * 16, y: (bush.y + 2) * 16 - 2 };
      f.facing = "up";
      f.render();
      return bush;
    }, map);
    await sleepMs(900);
    const look = () =>
      p.evaluate(
        ({ at, berry }) => {
          const f = window.__game.scene.getScene("farm");
          return {
            words: f.actionPrompt()?.words,
            full: f.state.berries.has(at.map, at.x, at.y),
            shown: f.berryArt.find(
              (a) => a.bush.x === at.x && a.bush.y === at.y,
            )?.full,
            moving: f.touch.moving(`b:${at.x},${at.y}`),
            count: f.state.inventory.count(berry),
          };
        },
        { at, berry },
      );
    const before = await look();
    check(before.words === "Shake the bush", `${map}: prompt ${before.words}`);
    check(before.full && before.shown, `${map}: the bush shows its berries`);
    await p.screenshot({ path: `${REVIEW}/berry-ingame-${map}-full.png` });
    // The game loop is stopped and stepped by hand, so every frame of the fall can be looked at.
    const clip = await p.evaluate((at) => {
      const f = window.__game.scene.getScene("farm");
      window.__game.loop.sleep();
      const cam = f.cameras.main;
      const r = window.__game.canvas.getBoundingClientRect();
      const k = (r.width / window.__game.canvas.width) * cam.zoom;
      const x = r.x + ((at.x + 1) * 16 - cam.worldView.x) * k;
      const y = r.y + ((at.y + 1) * 16 - cam.worldView.y) * k;
      return {
        x: x - 56 * k,
        y: y - 40 * k,
        width: 112 * k,
        height: 72 * k,
        k,
      };
    }, at);
    const step = (ms) =>
      p.evaluate((ms) => {
        const g = window.__game;
        for (let t = 0; t < ms; t += 16)
          g.step((window.__now = (window.__now ?? g.loop.time) + 16), 16);
      }, ms);
    const falling = () =>
      p.evaluate(() => {
        const f = window.__game.scene.getScene("farm");
        const images = f.drops.falls.flatMap((x) => x.images);
        return {
          n: images.filter((i) => i.visible).length,
          y: images.reduce((sum, i) => sum + i.y, 0) / (images.length || 1),
          left: f.drops.falls.length,
          news: window.__news.length,
        };
      });
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), "berries-"));
    const frames = [];
    const shoot = async () => {
      const file = path.join(
        dir,
        `${String(frames.length).padStart(2, "0")}.png`,
      );
      await p.screenshot({ path: file, clip });
      frames.push(file);
    };
    await shoot();
    await p.evaluate(() => window.__game.scene.getScene("farm").action());
    await step(16);
    const after = await look();
    check(after.count === before.count + 3, `${map}: 3 ${berry} in the pack`);
    check(!after.full && after.shown === false, `${map}: the bush is bare`);
    check(after.moving, `${map}: the bush rustles`);
    check(after.words !== "Shake the bush", `${map}: no prompt any more`);
    const start = await falling();
    check(start.n === 3, `${map}: ${start.n} berries seen in the air`);
    check(start.news === 0, `${map}: no news before they arrive`);
    await shoot();
    let lowest = start.y;
    for (let i = 0; i < 13; i++) {
      await step(64);
      const now = await falling();
      lowest = Math.max(lowest, now.y);
      await shoot();
    }
    check(
      lowest > start.y + 8,
      `${map}: the berries fall (${Math.round(lowest - start.y)} px)`,
    );
    const done = await falling();
    check(done.left === 0, `${map}: nothing left in the air`);
    const news = await p.evaluate(() => JSON.stringify(window.__news));
    check(
      news === JSON.stringify([[berry, 3]]),
      `${map}: one news line ${news}`,
    );
    execFileSync("python3", [
      "-I",
      "-c",
      `import sys
from PIL import Image, ImageDraw
k, out, files = float(sys.argv[1]), sys.argv[2], sys.argv[3:]
cells = [Image.open(f).convert("RGB").resize((336, 216), Image.NEAREST) for f in files]
sheet = Image.new("RGB", (336 * 5, 216 * ((len(cells) + 4) // 5)))
for i, c in enumerate(cells):
    ImageDraw.Draw(c).text((4, 4), "before" if i == 0 else f"{16 + 64 * (i - 1)} ms", fill=(255, 255, 255))
    sheet.paste(c, (336 * (i % 5), 216 * (i // 5)))
sheet.save(out)`,
      String(clip.k),
      `${REVIEW}/berry-shake-${map}.png`,
      ...frames,
    ]);
    fs.rmSync(dir, { recursive: true });
    // A screen opened in mid flight ends the pictures and tells the news.
    const cut = await p.evaluate((berry) => {
      const f = window.__game.scene.getScene("farm");
      const bush = f.berryArt.find((a) => a.full);
      window.__news.length = 0;
      const had = f.state.inventory.count(berry);
      f.dropBerries(bush.bush, berry, 3);
      f.state.inventory.add(berry, 3);
      return had;
    }, berry);
    await step(48);
    const mid = await p.evaluate((berry) => {
      const f = window.__game.scene.getScene("farm");
      const images = f.drops.falls.flatMap((x) => x.images);
      f.open("skills");
      return {
        left: f.drops.falls.length,
        alive: images.filter((i) => i.scene).length,
        news: JSON.stringify(window.__news),
        count: f.state.inventory.count(berry),
      };
    }, berry);
    check(
      mid.left === 0 && mid.alive === 0 && mid.count === cut + 3,
      `${map}: a screen in mid flight leaves nothing, keeps the berries`,
    );
    check(
      mid.news === JSON.stringify([[berry, 3]]),
      `${map}: and tells them once ${mid.news}`,
    );
    await p.evaluate(() => {
      window.__now = undefined;
      window.__game.loop.wake();
    });
    await p.keyboard.press("Escape");
    await sleepMs(500);
  }
  check(errs.length === 0, `no page errors ${errs.join(" | ")}`);
} finally {
  await b.close();
}
process.exit(bad ? 1 : 0);
