// Berry bushes (note 152): full bushes in the village in spring and in the Forest in fall, one shaken with Action.
//   node scripts/playtest/berry-bushes.mjs
// Checks the prompt, the berries in the pack, the bush bare again and the rustle. The pictures go to
// art-source/build/review/berry-ingame-*.png. Exits 1 on a failed check or a page error.
import fs from "node:fs";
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
    await p.evaluate(() => window.__game.scene.getScene("farm").action());
    await sleepMs(80);
    const after = await look();
    check(after.count === before.count + 1, `${map}: a ${berry} in the pack`);
    check(!after.full && after.shown === false, `${map}: the bush is bare`);
    check(after.moving, `${map}: the bush rustles`);
    check(after.words !== "Shake the bush", `${map}: no prompt any more`);
    await sleepMs(700);
    await p.screenshot({ path: `${REVIEW}/berry-ingame-${map}-shaken.png` });
  }
  check(errs.length === 0, `no page errors ${errs.join(" | ")}`);
} finally {
  await b.close();
}
process.exit(bad ? 1 : 0);
