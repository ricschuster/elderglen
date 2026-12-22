// The barn and coop insides in game (note 142 N2f): tiers 0 to 2 by day and one of each by night, with
// animals and the player, and depth checks at the barn's partition and the trough run.
//   node scripts/playtest/farm-interior-look.mjs [out dir] [incubator]
// Writes the shots to the out dir (playtest-out/farm-interior) at 3 screen px a game px, without the HUD or name tags,
// and assembles art-source/build/review/n2f-farm-ingame.png from them (needs python3 with PIL).
// With `incubator` (note 142 N2g): only the coop at tiers 1 and 2, day and night, with and without an egg
// in, an egg put in while the player is inside, and the player in front of the box. No sheet.
import fs from "node:fs";
import { execFileSync } from "node:child_process";
import { launch, sleepMs } from "./lib.mjs";

const out = process.argv[2] ?? "playtest-out/farm-interior";
const SHEET = "art-source/build/review/n2f-farm-ingame.png";
fs.mkdirSync(out, { recursive: true });
fs.mkdirSync("art-source/build/review", { recursive: true });

const HERDS = {
  barn: ["cow", "cow", "goat", "sheep", "pig", "cow"],
  coop: ["chicken", "chicken", "duck", "rabbit", "chicken", "duck"],
};
const BOX = { barn: [0, 0, 24, 13], coop: [0, 0, 22, 8] };
const STAND = {
  barn: [
    [6, 5],
    [8, 6],
    [10, 7],
  ],
  coop: [
    [2, 4],
    [6, 4],
    [10, 5],
  ],
};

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

/** Both buildings at a tier with a herd each (`fed` of them fed), then into the map. */
async function enter(
  map,
  tier,
  { minutes = 720, fed = 6, silo = true, egg } = {},
) {
  await p.evaluate(
    ({ HERDS, tier, fed, silo, egg }) => {
      const a = window.__game.scene.getScene("farm").state.animals;
      a.tier = tier + 1;
      a.barnTier = tier + 1;
      a.coopBuilt = true;
      a.barnBuilt = true;
      a.silo = silo;
      a.incubator = egg ? { egg: "egg", daysLeft: 3 } : undefined;
      let id = 1;
      a.animals = [];
      for (const herd of Object.values(HERDS))
        herd.slice(0, 2 + 2 * tier).forEach((species, i) =>
          a.animals.push({
            id: id++,
            species,
            name: `A${id}`,
            age: 9,
            friendship: 0,
            mood: 100,
            fed: i < fed,
            petted: false,
            outside: false,
            grazed: false,
            product: null,
            coat: i % 2,
          }),
        );
    },
    { HERDS, tier, fed, silo, egg },
  );
  const day = { season: "spring", dayOfSeason: 3, weather: "sunny" };
  // Leave first, so the building is drawn afresh at its new tier.
  await p.evaluate((day) => window.farmState({ ...day, map: "farm" }), day);
  await sleepMs(600);
  await p.evaluate((patch) => window.farmState(patch), {
    ...day,
    map,
    minutes,
  });
  await sleepMs(2500);
}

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
      // The name tags would cover the troughs.
      for (const o of g.scene.getScene("farm").children.list)
        if (o.type === "Text") o.setVisible(false);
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
  say({ shot: name });
}

if (process.argv[3] === "incubator") {
  for (const tier of [1, 2])
    for (const [time, minutes] of [
      ["day", 720],
      ["night", 1260],
    ])
      for (const egg of [false, true]) {
        await enter("coop", tier, { minutes, egg });
        await stand(...STAND.coop[tier]);
        await shot(`coop-t${tier}-${time}-${egg ? "egg" : "empty"}`, BOX.coop);
      }
  await enter("coop", 1);
  await p.evaluate(() => {
    const a = window.__game.scene.getScene("farm").state.animals;
    a.incubator = { egg: "egg", daysLeft: 3 };
  });
  await sleepMs(800);
  await stand(12, 3);
  await shot("coop-put-in-player-front", BOX.coop);
  say({ errs });
  await b.close();
  process.exit(0);
}

const shots = [];
for (const map of ["barn", "coop"]) {
  for (const tier of [0, 1, 2]) {
    await enter(map, tier, { fed: 2 + tier * 2 });
    await stand(...STAND[map][tier]);
    await shot(`${map}-t${tier}-day`, BOX[map]);
    shots.push(`${map}-t${tier}-day`);
  }
  await enter(map, 2, { minutes: 1260 });
  await stand(...STAND[map][2]);
  await shot(`${map}-t2-night`, BOX[map]);
  shots.push(`${map}-t2-night`);
}
// The player behind and in front of the partition and its post, and below the trough run.
await enter("barn", 1, { fed: 3, silo: false });
for (const [name, x, y] of [
  ["partition-behind", 2, 8],
  ["partition-front", 2, 10],
  ["post-behind", 4, 10],
  ["trough-front", 5, 3],
]) {
  await stand(x, y);
  await shot(`depth-${name}`, [0, 0, 11, 13]);
  shots.push(`depth-${name}`);
}
// An animal fed while the player is inside fills a place without leaving.
await p.evaluate(() => {
  const a = window.__game.scene.getScene("farm").state.animals;
  for (const x of a.animals) x.fed = true;
});
await sleepMs(800);
await shot("depth-trough-fed", [0, 0, 11, 5]);
shots.push("depth-trough-fed");
say({ errs });
await b.close();

execFileSync(
  "python3",
  [
    "-c",
    `
import sys
from PIL import Image, ImageDraw
out, sheet, names = sys.argv[1], sys.argv[2], sys.argv[3:]
pics = [(n, Image.open(f"{out}/{n}.png").convert("RGB")) for n in names]
left = [p for p in pics if p[0].startswith("barn")]
mid = [p for p in pics if p[0].startswith("coop")]
right = [p for p in pics if p[0].startswith("depth")]
cols, pad, lab = [left, mid, right], 12, 18
w = [max(p.width for _, p in c) for c in cols]
h = max(sum(p.height + lab + pad for _, p in c) for c in cols) + pad
canvas = Image.new("RGB", (sum(w) + 4 * pad, h), (50, 46, 44))
x = pad
for c, cw in zip(cols, w):
    y = pad
    for n, p in c:
        ImageDraw.Draw(canvas).text((x, y), n + " (3x)", fill=(235, 225, 205))
        canvas.paste(p, (x, y + lab))
        y += p.height + lab + pad
    x += cw + pad
canvas.save(sheet)
print("wrote", sheet, canvas.size)
`,
    out,
    SHEET,
    ...shots,
  ],
  { stdio: "inherit" },
);
