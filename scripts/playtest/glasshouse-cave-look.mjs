// The insides of the greenhouse and the farm cave, and the lanterns of the barn and the coop, in game (note 142 N7a, N7b).
//   node scripts/playtest/glasshouse-cave-look.mjs [out dir] [greenhouse] [cave] [barn] [coop]
// The mushroom boxes and the dehydrator are used with Action as a player does, and what they give is checked.
// Day and night: the greenhouse empty and planted (crops, a sprinkler, a fruit tree), the cave with each choice, the barn
// and the coop at their smallest and largest. Shots at 3 screen px a game px without the HUD, in the out dir
// (playtest-out/n7b), and all of them on art-source/build/review/n7b-ingame.png (needs python3 with PIL).
import fs from "node:fs";
import { execFileSync } from "node:child_process";
import { launch, sleepMs } from "./lib.mjs";

const [out = "playtest-out/n7b", ...only] = process.argv.slice(2);
const wanted = (n) => only.length === 0 || only.includes(n);
const SHEET = "art-source/build/review/n7b-ingame.png";
fs.mkdirSync(out, { recursive: true });

const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 1600, height: 1100 } },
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

const day = { season: "spring", dayOfSeason: 3, weather: "sunny" };
async function enter(map, minutes, season = "spring") {
  // leave first, so the room is drawn afresh
  await p.evaluate((d) => window.farmState({ ...d, map: "farm" }), day);
  await sleepMs(700);
  await p.evaluate((d) => window.farmState(d), {
    ...day,
    season,
    map,
    minutes,
  });
  await sleepMs(2200);
}
const state = (fn) =>
  p.evaluate((src) => {
    const f = window.__game.scene.getScene("farm");
    new Function("s", src)(f.state);
    f.render();
  }, `(${fn.toString()})(s)`);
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
const shots = [];
/** The tile box [x, y, w, h], rows above the map included. */
async function shot(name, [tx, ty, tw, th]) {
  const clip = await p.evaluate(
    async ([tx, ty, tw, th]) => {
      const g = window.__game;
      for (const s of g.scene.getScenes(true))
        if (s.scene.key !== "farm") s.scene.setVisible(false);
      const farm = g.scene.getScene("farm");
      farm.uiCamera.setVisible(false);
      for (const o of farm.children.list)
        if (o.type === "Text") o.setVisible(false);
      const cam = farm.cameras.main;
      const rect = document.querySelector("canvas").getBoundingClientRect();
      const css = rect.width / cam.width;
      cam.stopFollow();
      cam.removeBounds();
      cam.setZoom(3 / css);
      cam.centerOn((tx + tw / 2) * 16, (ty + th / 2) * 16);
      await new Promise((r) => setTimeout(r, 700));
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
  shots.push(name);
  say({ shot: name });
}
const NOON = 720;
const NIGHT = 1320;

if (wanted("greenhouse")) {
  const BOX = [0, -4, 20, 22];
  await enter("greenhouse", NOON);
  await stand(9, 15);
  await p.screenshot({ path: `${out}/greenhouse-as-played.png` });
  await shot("greenhouse-empty-day", BOX);
  await state((s) => {
    const g = s.greenhouse;
    const crops = ["parsnip", "cauliflower", "potato", "kale"];
    for (let y = 4; y < 9; y++)
      for (let x = 4; x < 10; x++) {
        g.till(x, y);
        if (y < 8) g.plant(x, y, crops[y - 4], "spring");
      }
    for (const { x, plot } of g.each()) {
      plot.wateredToday = x < 8;
      if (plot.crop) plot.crop.daysGrown = x - 2;
    }
    const f = window.__game.scene.getScene("farm");
    f.store.sprinklers.add(6, 9, "sprinkler");
  });
  await state(() => {
    const f = window.__game.scene.getScene("farm");
    f.store.fruitTrees.add(13, 10, "cherry", 60);
    for (const t of f.store.fruitTrees.each()) t.fruit = 2;
  });
  await stand(10, 6);
  await shot("greenhouse-planted-day", BOX);
  await enter("greenhouse", 1140);
  await stand(10, 6);
  await shot("greenhouse-planted-dusk", BOX);
  await enter("greenhouse", NIGHT, "winter");
  await stand(10, 6);
  await shot("greenhouse-planted-night", BOX);
}
if (wanted("cave")) {
  const BOX = [0, -2, 11, 10];
  await state((s) => {
    s.cave.asked = true;
    s.cave.choice = "bats";
    const fruit = ["apple", "bramble-berry", "cherry", "apricot"];
    fruit.forEach((id, i) =>
      s.cave.fruit.set(`${1 + i * 2},${2 + (i % 3)}`, id),
    );
  });
  for (const [t, m] of [
    ["day", NOON],
    ["night", NIGHT],
  ]) {
    await enter("farm-cave", m);
    await stand(5, 5);
    await shot(`cave-bats-${t}`, BOX);
  }
  await state((s) => {
    s.cave.fruit.clear();
    s.cave.choice = "mushrooms";
    s.cave.boxes = [
      { ready: "field-mushroom" },
      { days: 1 },
      { ready: "morel" },
      { ready: "chanterelle" },
      { days: 1 },
      { ready: "snowcap" },
    ];
  });
  for (const [t, m] of [
    ["day", NOON],
    ["night", NIGHT],
  ]) {
    await enter("farm-cave", m);
    await stand(4, 2);
    await shot(`cave-boxes-${t}`, BOX);
  }
  // In play: pick the ready box over the player, load the dehydrator and empty it when it is done.
  await enter("farm-cave", NOON);
  const act = (x) =>
    p.evaluate((x) => {
      const f = window.__game.scene.getScene("farm");
      f.pos = { x: (x + 0.5) * 16, y: 3 * 16 - 2 };
      f.facing = "up";
      f.message = "";
      f.action();
      const s = f.state;
      return {
        message: f.message,
        boxes: s.cave.boxes.map((b) => b.ready ?? null),
        dehydrator: s.cave.dehydrator ?? null,
        morel: s.inventory.count("morel"),
        dried: s.cave.dehydrator && s.inventory.count(s.cave.dehydrator.output),
      };
    }, x);
  const picked = await act(4);
  say({ "pick the third box": picked });
  await shot("cave-used-picked", BOX);
  await state((s) => {
    s.inventory.add("morel", 5);
    const f = window.__game.scene.getScene("farm");
    for (let i = 0; i < 40; i++)
      if (s.inventory.slot(i)?.id === "morel") f.selected = i;
  });
  const loaded = await act(9);
  say({ "load the dehydrator": loaded });
  await state((s) => {
    if (s.cave.dehydrator) s.cave.dehydrator.doneAt = 0;
  });
  await shot("cave-used-dried", BOX);
  const output = loaded.dehydrator?.output;
  const emptied = await act(9);
  const got = await p.evaluate(
    (id) =>
      window.__game.scene.getScene("farm").state.inventory.count(id ?? "morel"),
    output,
  );
  say({ "empty the dehydrator": emptied, output, got });
  const ok =
    picked.boxes[2] === null && output && !emptied.dehydrator && got > 0;
  say({ "cave in use": ok ? "ok" : "FAILED" });
}
const HERD = {
  barn: ["cow", "goat", "sheep", "pig", "cow", "sheep"],
  coop: ["chicken", "duck", "rabbit", "chicken", "duck", "chicken"],
};
for (const [map, box] of [
  ["barn", [0, 0, 24, 13]],
  ["coop", [0, 0, 22, 8]],
]) {
  if (!wanted(map)) continue;
  for (const tier of [0, 1, 2]) {
    await p.evaluate(
      ({ HERD, tier }) => {
        const a = window.__game.scene.getScene("farm").state.animals;
        Object.assign(a, {
          tier: tier + 1,
          barnTier: tier + 1,
          coopBuilt: true,
          barnBuilt: true,
          silo: true,
        });
        let id = 1;
        a.animals = Object.values(HERD).flatMap((h) =>
          h.slice(0, 2 + 2 * tier).map((species, i) => ({
            id: id++,
            species,
            name: `A${id}`,
            age: 9,
            friendship: 0,
            mood: 100,
            fed: i < 2,
            petted: false,
            outside: false,
            grazed: false,
            product: null,
            coat: i % 2,
          })),
        );
      },
      { HERD, tier },
    );
    await enter(map, NIGHT);
    await stand(6, 5);
    await shot(`${map}-t${tier}-night`, box);
    if (tier !== 2) continue;
    await enter(map, NOON);
    await stand(6, 5);
    await shot(`${map}-t${tier}-day`, box);
  }
}
say({ errs });
await b.close();
if (only.length === 0)
  execFileSync(
    "python3",
    [
      "-c",
      `
import sys
from PIL import Image, ImageDraw
out, sheet, names = sys.argv[1], sys.argv[2], sys.argv[3:]
rows = [[n for n in names if n.startswith(k)] for k in ("greenhouse", "cave", "barn", "coop")]
pics = {n: Image.open(f"{out}/{n}.png").convert("RGB") for n in names}
W = max(sum(pics[n].width + 12 for n in r) for r in rows) + 12
H = sum(max(pics[n].height for n in r) + 30 for r in rows) + 12
im = Image.new("RGB", (W, H), (50, 46, 44))
y = 12
for r in rows:
    x = 12
    for n in r:
        ImageDraw.Draw(im).text((x, y), n + " (3x)", fill=(235, 225, 205))
        im.paste(pics[n], (x, y + 16))
        x += pics[n].width + 12
    y += max(pics[n].height for n in r) + 30
im.save(sheet)
print("wrote", sheet, im.size)
`,
      out,
      SHEET,
      ...shots,
    ],
    { stdio: "inherit" },
  );
process.exit(0);
