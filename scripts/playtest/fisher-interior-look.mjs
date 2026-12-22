// The fisher's hut and loft in game (note 142 N1e), by day and by night, with depth, wall and ladder checks.
//   node scripts/playtest/fisher-interior-look.mjs <out dir>
// Writes <map>-<day|night>.png (and depth-<spot>.png) at 3 screen px a game px, without the HUD, plus the
// approved young adults' burrow to compare. Prints one JSON line a picture and one for each check.
import { launch, sleepMs } from "./lib.mjs";

const out = process.argv[2] ?? "art-source/build/review/n1e";
const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 1600, height: 1000 } },
});
const say = (o) => console.log(JSON.stringify(o));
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

const go = async (patch) => {
  await p.evaluate((patch) => window.farmState(patch), patch);
  await sleepMs(2500);
};
const state = async () => {
  // The hooks are gone while a map change restarts the scene.
  await p.waitForFunction(() => typeof window.farmDebug === "function");
  return p.evaluate(() => {
    const d = window.farmDebug();
    return { map: d.map, tile: d.tile, message: d.message };
  });
};
const stand = (x, y) =>
  p.evaluate(
    ([x, y]) => {
      window.__game.scene.getScene("farm").pos = {
        x: (x + 0.5) * 16,
        y: (y + 1) * 16 - 2,
      };
    },
    [x, y],
  );

/** The tile box [x, y, w, h] at 3 px a game px, HUD scenes hidden. */
async function shot(name, [tx, ty, tw, th]) {
  const clip = await p.evaluate(
    async ([tx, ty, tw, th]) => {
      const g = window.__game;
      for (const s of g.scene.getScenes(true))
        if (s.scene.key !== "farm") s.scene.setVisible(false);
      const cam = g.scene.getScene("farm").cameras.main;
      const rect = document.querySelector("canvas").getBoundingClientRect();
      const css = rect.width / cam.width;
      cam.stopFollow();
      cam.removeBounds();
      cam.setZoom(3 / css);
      cam.centerOn((tx + tw / 2) * 16, (ty + th / 2) * 16);
      await new Promise((r) => setTimeout(r, 700));
      // Still, and without the name tags and the aim square.
      const farm = g.scene.getScene("farm");
      farm.scene.pause();
      for (const c of farm.cameras.cameras) if (c !== cam) c.setVisible(false);
      for (const o of farm.children.list)
        if (o.type === "Text" || (o.type === "Rectangle" && o.isStroked))
          o.setVisible(false);
      for (const s of g.scene.getScenes(true))
        if (s.scene.key !== "farm") s.scene.setVisible(false);
      await new Promise((r) => setTimeout(r, 150));
      return {
        x: rect.left + (tx * 16 - cam.worldView.x) * 3,
        y: rect.top + (ty * 16 - cam.worldView.y) * 3,
        width: tw * 48,
        height: th * 48,
      };
    },
    [tx, ty, tw, th],
  );
  await p.screenshot({ path: `${out}/${name}.png`, clip });
  await p.evaluate(() => {
    const farm = window.__game.scene.getScene("farm");
    for (const o of farm.children.list)
      if (o.type === "Text" || (o.type === "Rectangle" && o.isStroked))
        o.setVisible(true);
    for (const c of farm.cameras.cameras) c.setVisible(true);
    farm.scene.resume();
  });
  say({ shot: name, ...(await state()) });
}

const HUT = [0, 0, 12, 14];
const LOFT = [0, 0, 11, 12];
const day = { season: "spring", dayOfSeason: 3, weather: "sunny" };
const hearts = { rushie: 4 };

// The pictures. Rushie serves at the counter by day and is home from 20:00.
await go({ ...day, minutes: 720, map: "fisher-hut", hearts, meetAll: true });
say({
  where: await p.evaluate(() =>
    window.farmWhere(540, 1290, 150, ["rushie"], ["fisher-hut", "fisher-loft"]),
  ),
});
await stand(6, 6);
await shot("hut-day", HUT);
// The player against each piece, in front of it and behind it.
for (const [name, x, y] of [
  ["counter-front", 3, 6],
  ["counter-behind", 4, 4],
  ["tank-front", 6, 4],
  ["table-behind", 8, 6],
  ["table-front", 8, 9],
  ["net-behind", 1, 7],
  ["creels-behind", 10, 7],
  ["ladder-foot", 2, 4],
]) {
  await stand(x, y);
  await shot(`depth-${name}`, HUT);
}
say({
  hutBlocked: await p.evaluate(() => window.farmBlocked().join(" ")),
});
await go({ minutes: 1260, map: "fisher-hut" });
await stand(6, 6);
await shot("hut-night", HUT);
await go({ ...day, minutes: 720, map: "fisher-loft" });
await stand(6, 7);
await shot("loft-day", LOFT);
for (const [name, x, y] of [
  ["bed-foot", 1, 5],
  ["chest-behind", 8, 5],
  ["chest-side", 7, 6],
  ["table-side", 7, 4],
]) {
  await stand(x, y);
  await shot(`depth-loft-${name}`, LOFT);
}
say({
  loftBlocked: await p.evaluate(() => window.farmBlocked().join(" ")),
});
await go({ minutes: 1260, map: "fisher-loft" });
await stand(6, 7);
await shot("loft-night", LOFT);
await go({ ...day, minutes: 720, map: "burrow-young" });
await shot("burrow-day", [0, 0, 18, 11]);
await go({ minutes: 1260, map: "burrow-young" });
await shot("burrow-night", [0, 0, 18, 11]);

// A human shopkeeper behind an approved counter, to compare with Rushie at his.
await go({ ...day, minutes: 720, map: "general-store" });
await shot("store-day", [1, 22, 14, 10]);

// The way up and back on foot: the tap route to the ladder's foot, then the arrow keys and Action.
await go({ ...day, minutes: 720, map: "fisher-hut" });
say({ before: await state() });
const walk = async (x, y) => {
  const ok = await p.evaluate(([x, y]) => window.farmWalk(x, y), [x, y]);
  await sleepMs(3500);
  return ok;
};
const hold = async (key, ms) => {
  await p.keyboard.down(key);
  await sleepMs(ms);
  await p.keyboard.up(key);
  await sleepMs(2500);
};
say({ route: await walk(1, 4), foot: await state() });
await hold("ArrowUp", 200);
await hold("KeyX", 80); // a door inside a building opens with Action
say({ up: await state() });
await hold("ArrowDown", 1200);
say({ down: await state() });
say({ backOnFloor: await walk(5, 8), ...(await state()) });
// Holding a key against each piece must not move the player onto it.
await go({ ...day, minutes: 720, map: "fisher-hut" });
for (const [name, x, y, key] of [
  ["counter", 3, 6, "ArrowUp"],
  ["tank", 7, 4, "ArrowUp"],
  ["table", 8, 6, "ArrowDown"],
  ["net", 2, 9, "ArrowLeft"],
  ["creels", 9, 9, "ArrowRight"],
]) {
  await stand(x, y);
  await p.keyboard.down(key);
  await sleepMs(500);
  await p.keyboard.up(key);
  say({ against: name, from: [x, y], tile: (await state()).tile });
}
say({ errs });
await b.close();
