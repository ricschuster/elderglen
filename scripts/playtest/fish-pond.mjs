// The farm fish pond in its real art (note 93): a pond being dug, empty, with 3 and with 10 fish, with goods
// waiting, with a wish, a sea pond, every water colour, the four seasons and night, with the farmer in front,
// behind and beside; the goods taken by hand and the panel opened.
//   STILL=1 node scripts/playtest/fish-pond.mjs
// Pictures: art-source/build/review/fish-pond-game-*.png, fish-pond-fish-moving.gif and the sheet fish-pond-game.png (python3 with PIL).
// Exits 1 on a failed check, a missing texture or a page error.
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { Bot, launch, sleepMs, waitHooks } from "./lib.mjs";

const REVIEW = "art-source/build/review";
fs.mkdirSync(REVIEW, { recursive: true });
let bad = 0;
const check = (ok, what) => {
  console.log(ok ? "ok  " : "FAIL", what);
  if (!ok) bad++;
};
const XS = [55, 61, 67, 73];
const Y = 26;
const pond = (species, count, more = {}) => ({
  building: 0,
  species,
  count,
  capLevel: 3,
  ...more,
});
const roe = (fish) => ({ out: { item: `${fish}-roe`, count: 2 } });
const wish = { quest: { item: "leek", need: 3, given: 0 } };

const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 1280, height: 800 } },
});
const shots = [];
const frames = fs.mkdtempSync(path.join(os.tmpdir(), "fish-pond-"));
const bot = new Bot(p, errs);
bot.skipScenes = true;
/** The game opens letters and offers on the days we jump to: close them all, so that nothing covers the ponds. */
const clearScreens = async () => {
  for (let i = 0; i < 12; i++) {
    await bot.dismissModals();
    const open = await p.evaluate(() => {
      const f = window.__game.scene.getScene("farm");
      return window.__game.scene.isActive("farm") && !f.petScene
        ? ""
        : window.__game.scene
            .getScenes(true)
            .map((s) => s.scene.key)
            .join();
    });
    if (!open) return;
    await p.keyboard.press("Escape");
    await sleepMs(400);
  }
  const left = await p.evaluate(() =>
    window.__game.scene
      .getScenes(true)
      .map((s) => s.scene.key)
      .join(),
  );
  check(false, `screens left open: ${left}`);
};
try {
  await waitHooks(p);
  for (let i = 0; i < 40; i++) {
    if (await p.evaluate(() => window.__game.scene.isActive("farm"))) break;
    await p.keyboard.press("Enter");
    await sleepMs(300);
  }
  /** Four ponds in a row with the farmer at (tile x, foot pixel y from the ponds' top), then a picture. */
  const scene = async (name, label, day, states, at) => {
    await p.evaluate((d) => window.farmState(d), {
      weather: "sunny",
      minutes: 720,
      map: "farm",
      ...day,
    });
    await sleepMs(1500);
    await clearScreens();
    const seen = await p.evaluate(
      ({ states, at, XS, Y }) => {
        const f = window.__game.scene.getScene("farm");
        for (const q of [...f.state.placed.each("farm")])
          f.state.placed.remove("farm", q.x, q.y);
        states.forEach((state, i) =>
          f.state.placed.add("farm", {
            x: XS[i],
            y: Y,
            id: "fish-pond",
            state,
          }),
        );
        for (const t of [...f.state.trees.each()])
          if (t.x > 53 && t.x < 80 && t.y > Y - 3 && t.y < Y + 11)
            f.state.trees.remove(t.x, t.y);
        for (const r of [...f.state.rocks.each()])
          if (r.x > 53 && r.x < 79 && r.y > Y - 2 && r.y < Y + 6)
            f.state.rocks.remove(r.x, r.y);
        f.state.placed.add("farm", { x: 60, y: 33, id: "lightning-rod" });
        f.pos = { x: at[0] * 16, y: Y * 16 + at[1] };
        f.facing = "down";
        f.render();
        return f.sprites
          .filter((s) => s.texture?.key === "__MISSING")
          .map((s) => `${s.x},${s.y}`);
      },
      { states, at, XS, Y },
    );
    check(seen.length === 0, `${name}: no missing picture ${seen}`);
    await sleepMs(1200);
    await clearScreens();
    await p.screenshot({ path: `${REVIEW}/fish-pond-game-${name}.png` });
    const at0 = await p.evaluate(
      (q) => {
        const v = window.__game.scene.getScene("farm").cameras.main;
        return [
          (q[0] * 16 - v.worldView.x) * v.zoom,
          (q[1] * 16 - v.worldView.y) * v.zoom,
        ];
      },
      [54.5, Y - 2.6],
    );
    shots.push([name, label, ...at0.map(Math.round)]);
  };
  const spring = { season: "spring", dayOfSeason: 3 };
  // The offer of a pet comes some seconds after the jump: let it come and go before the first picture.
  await p.evaluate((d) => window.farmState(d), {
    ...spring,
    minutes: 720,
    map: "farm",
  });
  await sleepMs(6000);
  await clearScreens();
  await sleepMs(1500);
  await clearScreens();
  await scene(
    "spring",
    "spring: being dug, empty, 3 carp, 10 carp (farmer beside)",
    spring,
    [
      { building: 2, count: 0, capLevel: 0 },
      { building: 0, count: 0, capLevel: 0 },
      pond("carp", 3),
      pond("carp", 10),
    ],
    [66.5, 50],
  );
  // The fish drift: they move, slowly, and a redraw of the map moves none of them.
  const drift = await p.evaluate(async () => {
    const f = window.__game.scene.getScene("farm");
    const all = () =>
      f.sprites
        .filter((s) => s.texture?.key.startsWith("fish-pond-fish-"))
        .map((s) => [s.x, s.y]);
    const far = (a, b) =>
      Math.max(...a.map((q, i) => Math.hypot(q[0] - b[i][0], q[1] - b[i][1])));
    const a = all();
    f.render();
    const b = all();
    await new Promise((r) => setTimeout(r, 2500));
    return { n: a.length, redraw: far(a, b), later: far(a, all()) };
  });
  check(drift.n === 13, `13 fish drawn: ${drift.n}`);
  check(drift.redraw <= 1.5, `a redraw moves no fish: ${drift.redraw}`);
  check(
    drift.later > 0 && drift.later < 20,
    `the fish drift: ${drift.later.toFixed(1)} px`,
  );
  const goods = [
    pond("carp", 7, roe("carp")),
    pond("perch", 3, wish),
    pond("sardine", 5, roe("sardine")),
    pond("valley-king", 1, roe("valley-king")),
  ];
  await scene(
    "summer",
    "summer: goods, a wish, sea, the Valley King (farmer behind the sign)",
    { season: "summer", dayOfSeason: 9 },
    goods,
    [59.4, -1],
  );
  await scene(
    "fall",
    "fall: the same (farmer in front of a bucket)",
    { season: "fall", dayOfSeason: 9 },
    goods,
    [67.6, 88],
  );
  await scene(
    "winter",
    "winter: 10 carp, goods, a wish, being dug (farmer behind the reeds)",
    { season: "winter", dayOfSeason: 9 },
    [
      pond("carp", 10),
      pond("carp", 7, roe("carp")),
      pond("perch", 3, wish),
      { building: 1, count: 0, capLevel: 0 },
    ],
    [61.9, -1],
  );
  await scene(
    "night",
    "night, spring, 21:00: the same as summer",
    { ...spring, minutes: 1260 },
    goods,
    [66.5, 50],
  );
  await scene(
    "colours",
    "waters: Hearthwell Carp, Grandmother Hush, Moonlit Mother, Great Hearthfin",
    spring,
    [
      pond("hearthwell-carp", 1),
      pond("grandmother-hush", 1),
      pond("moonlit-mother", 1),
      pond("great-hearthfin", 1),
    ],
    [60.5, 50],
  );
  await scene(
    "strange",
    "waters: Marshlight, Deepglow, Cod (sea), Perch (river)",
    spring,
    [
      pond("marshlight", 10),
      pond("deepglow", 10),
      pond("cod", 10),
      pond("perch", 10),
    ],
    [60.5, 50],
  );

  // By hand: the goods out of the bucket, then the panel of a stocked pond.
  await p.evaluate(
    (XY) => {
      const f = window.__game.scene.getScene("farm");
      f.state.placed.get("farm", XY[0], XY[1]).state.out = {
        item: "marshlight-roe",
        count: 2,
      };
      f.pos = { x: 60.5 * 16, y: XY[1] * 16 + 45 };
      f.facing = "left";
      f.selected = 11;
      f.render();
    },
    [XS[0], Y],
  );
  await sleepMs(300);
  const full = () =>
    p.evaluate(() => {
      const f = window.__game.scene.getScene("farm");
      return {
        full: f.sprites.some((s) => s.texture?.key === "fish-pond-bucket-full"),
        roe: f.state.inventory.count("marshlight-roe"),
        panel: window.__game.scene.isActive("pond"),
      };
    });
  check((await full()).full, "the bucket is full");
  const words = await p.evaluate(
    () => window.__game.scene.getScene("farm").actionPrompt()?.words,
  );
  check(words === "Take the goods", `the prompt: ${words}`);
  await p.keyboard.press("KeyX", { delay: 90 });
  await sleepMs(700);
  let now = await full();
  check(
    now.roe === 2 && !now.full,
    `goods taken, bucket empty: ${JSON.stringify(now)}`,
  );
  await p.keyboard.press("KeyX", { delay: 90 });
  await sleepMs(900);
  now = await full();
  check(now.panel, "the pond's panel opens");
  await p.screenshot({ path: `${REVIEW}/fish-pond-game-panel.png` });
  await p.keyboard.press("Escape");
  await sleepMs(500);

  // Six seconds of ten carp, the game stepped by hand at ten frames a second.
  const clip = await p.evaluate(
    ([x, y]) => {
      const f = window.__game.scene.getScene("farm");
      f.state.placed.get("farm", x, y).state = {
        building: 0,
        species: "carp",
        count: 10,
        capLevel: 3,
      };
      f.pos = { x: (x - 0.5) * 16, y: y * 16 + 100 };
      f.render();
      window.__game.loop.sleep();
      window.__t = performance.now();
      for (let i = 0; i < 5; i++) window.__game.step((window.__t += 100), 100);
      const cam = f.cameras.main;
      return {
        x: Math.round((x * 16 - 8 - cam.worldView.x) * cam.zoom),
        y: Math.round((y * 16 - 24 - cam.worldView.y) * cam.zoom),
        width: 96 * cam.zoom,
        height: 112 * cam.zoom,
      };
    },
    [XS[1], Y],
  );
  // Longer than a clock tick (7 s), which once set every fish back to its start.
  let leap = 0;
  let last = [];
  for (let i = 0; i < 90; i++) {
    const now = await p.evaluate(() => {
      window.__game.step((window.__t += 100), 100);
      return window.__game.scene
        .getScene("farm")
        .sprites.filter((s) => /^fish-pond-fish/.test(s.texture?.key ?? ""))
        .map((s) => [s.x, s.y]);
    });
    if (last.length === now.length)
      now.forEach(([x, y], k) => {
        leap = Math.max(leap, Math.hypot(x - last[k][0], y - last[k][1]));
      });
    last = now;
    await p.screenshot({
      path: `${frames}/${String(i).padStart(2, "0")}.png`,
      clip,
    });
  }
  check(
    last.length >= 10 && leap > 0 && leap <= 3,
    `${last.length} fish drift for 9 s with no jump: ${leap.toFixed(1)} px at most in a step`,
  );
  check(errs.length === 0, `no page error ${errs.slice(0, 3).join(" | ")}`);
} finally {
  await b.close();
}

// The sheet: the row of ponds from every picture, with its label.
execFileSync("python3", [
  "-c",
  `
import glob, json, sys
from PIL import Image, ImageDraw
folder, shots = sys.argv[1], json.loads(sys.argv[2])
crops = []
for name, label, x, y in shots:
    im = Image.open(f"{folder}/fish-pond-game-{name}.png").convert("RGB")
    crops.append((label, im.crop((x, y, x + 800, y + 290))))
w, h = crops[0][1].size
out = Image.new("RGB", (w * 2 + 12, (h + 28) * -(-len(crops) // 2)), (24, 22, 20))
d = ImageDraw.Draw(out)
for i, (label, im) in enumerate(crops):
    x, y = i % 2 * (w + 12), i // 2 * (h + 28)
    d.text((x + 6, y + 5), label, fill="white", font_size=16)
    out.paste(im, (x, y + 26))
out.save(f"{folder}/fish-pond-game.png")
gif = [Image.open(f).convert("RGB").resize((96, 112), Image.NEAREST).resize((288, 336), Image.NEAREST)
       for f in sorted(glob.glob(sys.argv[3] + "/*.png"))]
gif[0].save(f"{folder}/fish-pond-fish-moving.gif", save_all=True, append_images=gif[1:], duration=100, loop=0)
`,
  REVIEW,
  JSON.stringify(shots),
  frames,
]);
fs.rmSync(frames, { recursive: true });
console.log(`${REVIEW}/fish-pond-game.png`);
process.exit(bad ? 1 : 0);
