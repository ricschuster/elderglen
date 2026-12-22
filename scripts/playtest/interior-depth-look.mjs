// Every furnished interior of `interior-rooms.json`, empty of people, by day and by night, to compare
// before and after a drawing change (note 142 F1), and one person among the furniture for the review.
//   node scripts/playtest/interior-depth-look.mjs empty <out dir> [map ...]
//   node scripts/playtest/interior-depth-look.mjs people <out dir> [map ...]
//   node scripts/playtest/interior-depth-look.mjs whole <out dir> [forge | forest-farmstead | hermit-tower | mine-room | quarry-tent | beach-elf-house]
// `empty` writes <map>-<day|night>.png of the whole view at 2 screen px a game px; `people` writes
// <spot>.png at 3; `whole` writes the whole room at 3 (a map over 31 rows at 2) with its people, by day and by night. No HUD, tags or aim square. One JSON line a picture.
import fs from "node:fs";
import { launch, sleepMs } from "./lib.mjs";

const [mode = "empty", out = "playtest-out/f1", ...only] =
  process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const rooms = JSON.parse(
  fs.readFileSync(
    new URL("../../src/content/interior-rooms.json", import.meta.url),
  ),
);
const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 1500, height: 1500 } },
});
const say = (o) => console.log(JSON.stringify(o));
let loads = 0;
p.on("load", () => loads++);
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
  await sleepMs(1800);
  await p.waitForFunction(() => typeof window.farmDebug === "function");
};

/**
 * The scene still, centred on tile [cx, cy] at `zoom` screen px a game px. `people` keeps the figures;
 * otherwise only the painted map, the ground pictures and the light stay.
 */
async function still(cx, cy, zoom, people) {
  await p.evaluate(
    async ([cx, cy, zoom, people]) => {
      const g = window.__game;
      const farm = g.scene.getScene("farm");
      const cam = farm.cameras.main;
      const css =
        document.querySelector("canvas").getBoundingClientRect().width /
        g.scale.gameSize.width;
      cam.stopFollow();
      cam.removeBounds();
      cam.setZoom(zoom / css);
      cam.centerOn(cx * 16, cy * 16);
      await new Promise((r) => setTimeout(r, 600));
      farm.scene.pause();
      for (const s of g.scene.getScenes(true))
        if (s.scene.key !== "farm") s.scene.setVisible(false);
      for (const c of farm.cameras.cameras) if (c !== cam) c.setVisible(false);
      const drawn = new Set([
        ...farm.sprites,
        ...farm.halos,
        ...farm.windowPatches,
        ...farm.windowNights,
        farm.night,
      ]);
      for (const o of farm.children.list) {
        const art =
          drawn.has(o) || /^(mapart-|int-|cut:)/.test(o.texture?.key ?? "");
        const mark =
          o.type === "Text" || (o.type === "Rectangle" && o.isStroked);
        if (people ? mark : !art) o.setVisible(false);
      }
      await new Promise((r) => setTimeout(r, 250));
    },
    [cx, cy, zoom, people],
  );
}
/** Run again after a still picture: the next map draws everything anew. */
const resume = () =>
  p.evaluate(() => {
    const farm = window.__game.scene.getScene("farm");
    for (const c of farm.cameras.cameras) c.setVisible(true);
    farm.scene.resume();
  });

const day = { season: "spring", dayOfSeason: 3, weather: "sunny" };
if (mode === "empty") {
  for (const map of only.length ? only : Object.keys(rooms.maps)) {
    const file = new URL(`../../src/content/maps/${map}.json`, import.meta.url);
    const { width, height } = JSON.parse(fs.readFileSync(file));
    for (const [when, minutes] of [
      ["day", 720],
      ["night", 1260],
    ]) {
      await go({ ...day, minutes, map });
      await still(width / 2, height / 2, 2, false);
      await p.screenshot({ path: `${out}/${map}-${when}.png` });
      say({ shot: `${map}-${when}`, loads });
      await resume();
    }
  }
} else if (mode === "whole") {
  // [map, player tile x, y]
  for (const [map, x, y] of [
    ["forest-farmstead", 12, 17],
    ["forge", 6, 14],
    ["hermit-tower", 15, 28],
    ["mine-room", 9, 8],
    ["quarry-tent", 7, 6],
    ["beach-elf-house", 8, 8],
  ]) {
    if (only.length && !only.includes(map)) continue;
    const file = new URL(`../../src/content/maps/${map}.json`, import.meta.url);
    const { width, height } = JSON.parse(fs.readFileSync(file));
    for (const [when, minutes] of [
      ["day", 720],
      ["night", 1260],
    ]) {
      await go({ ...day, minutes, map });
      await p.evaluate(
        ([x, y]) => {
          window.__game.scene.getScene("farm").pos = {
            x: (x + 0.5) * 16,
            y: (y + 1) * 16 - 2,
          };
        },
        [x, y],
      );
      await still(width / 2, height / 2, height > 31 ? 2 : 3, true);
      await p.screenshot({ path: `${out}/${map}-${when}.png` });
      say({ shot: `${map}-${when}`, loads });
      await resume();
    }
  }
} else {
  // [name, map, player tile x, y, minutes]: the player among the pieces, 9 by 7 tiles around them.
  for (const [name, map, x, y, minutes = 720] of [
    ["store-counter-behind", "general-store", 6, 27],
    ["store-counter-front", "general-store", 6, 29],
    ["inn-counter-behind", "inn", 6, 17],
    ["inn-counter-front", "inn", 6, 20],
    ["healer-counter-behind", "healer", 5, 20],
    ["healer-counter-front", "healer", 5, 22],
    ["library-counter-behind", "library", 20, 25],
    ["library-counter-front", "library", 20, 27],
    ["outpost-counter-behind", "outpost", 8, 7],
    ["outpost-counter-front", "outpost", 8, 9],
    ["fisher-counter-behind", "fisher-hut", 4, 4],
    ["fisher-counter-front", "fisher-hut", 4, 6],
    ["chest-behind", "fisher-loft", 8, 5],
    ["lamp-table-behind", "fisher-hut", 9, 6],
    ["lamp-table-beside", "fisher-hut", 7, 8],
    ["rug", "general-store", 29, 6],
    ["wall-shelf-front", "general-store", 9, 27],
    ["forge-counter-behind", "forge", 4, 11],
    ["forge-counter-front", "forge", 4, 13],
    ["farmstead-counter-behind", "forest-farmstead", 9, 14],
    ["farmstead-counter-front", "forest-farmstead", 9, 16],
    ["store-counter-night", "general-store", 6, 27, 1260],
  ]) {
    if (only.length && !only.includes(map)) continue;
    await go({ ...day, minutes, map });
    await p.evaluate(
      ([x, y]) => {
        window.__game.scene.getScene("farm").pos = {
          x: (x + 0.5) * 16,
          y: (y + 1) * 16 - 2,
        };
      },
      [x, y],
    );
    await still(x + 0.5, y, 3, true);
    await p.screenshot({
      path: `${out}/${name}.png`,
      clip: { x: 750 - 216, y: 750 - 168, width: 432, height: 336 },
    });
    say({ shot: name, loads });
    await resume();
  }
}
say({ errs });
await b.close();
