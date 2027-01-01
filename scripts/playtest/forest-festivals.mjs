// Plays the Forest's two contests through (note 147 W1): the Seedswap seed hunt from Cuthbert's
// word to nine packets, and Frostday from a cast at an ice hole to a fish that counts.
// Run with `npm run dev` going: node scripts/playtest/forest-festivals.mjs [fair|frostday]
import { mkdirSync } from "node:fs";
import {
  launch,
  Bot,
  log,
  sleepMs,
  finding,
  findings,
  toStage,
} from "./lib.mjs";

const only = process.argv[2];
const OUT = "playtest-out/forest-festivals";
mkdirSync(OUT, { recursive: true });
const { b, p, errs } = await launch({ fresh: true });
const bot = new Bot(p, errs);
bot.skipScenes = true;
const shot = (tag) => p.screenshot({ path: `${OUT}/${tag}.png` });
const farm = (fn) =>
  p.evaluate(`(${fn})(window.__game.scene.getScene("farm"))`);
const goto = async (patch) => {
  await p.evaluate((x) => window.farmState(x), {
    year: 1,
    minutes: 780,
    weather: "sunny",
    map: "forest",
    entry: "from_farm",
    ...patch,
  });
  await sleepMs(2000);
  await bot.dismissModals();
};
const said = () => farm((f) => f.message ?? "");

async function fair() {
  await goto({ season: "spring", dayOfSeason: 21 });
  await bot.actAt(75, 31);
  // Cuthbert's word opens the dialogue box.
  for (let i = 0; i < 12; i++) {
    if (await farm((f) => !!f.hunt)) break;
    await p.keyboard.press("KeyX");
    await sleepMs(400);
  }
  if (!(await farm((f) => !!f.hunt)))
    return finding(`fair: the hunt did not start: ${await said()}`);
  // The hunt waits behind his box, which would swallow the walk: close it.
  while (await p.evaluate(() => window.__game.scene.isActive("dialogue"))) {
    await p.keyboard.press("Escape");
    await sleepMs(300);
  }
  const pictures = await farm((f) => f.huntPackets?.size ?? 0);
  log(`hunt on, ${pictures} packets drawn`);
  if (pictures !== 18) finding(`fair: ${pictures} packets drawn, not 18`);
  await shot("hunt-start");
  let shots = 0;
  for (let n = 0; n < 40; n++) {
    const s = await farm(
      (f) =>
        f.hunt && {
          left: Math.round(f.hunt.left),
          found: f.hunt.found,
          packets: f.hunt.packets,
          drawn: f.huntPackets.size,
        },
    );
    if (!s) break;
    if (s.found >= 4 && !shots++) await shot("hunt-middle");
    if (s.drawn !== s.packets.length) {
      await sleepMs(100);
      const again = await farm((f) =>
        f.hunt ? f.huntPackets.size - f.hunt.packets.length : 0,
      );
      if (again) finding(`fair: ${again} pictures too many`);
    }
    const { tile } = await bot.dbg();
    const [x, y] = [...s.packets].sort(
      (a, c) =>
        Math.hypot(a[0] - tile.x, a[1] - tile.y) -
        Math.hypot(c[0] - tile.x, c[1] - tile.y),
    )[0];
    log(`${s.left} s left, ${s.found} found, to ${x},${y}`);
    await bot.hookWalk(x, y);
  }
  await sleepMs(500);
  const line = await said();
  log(`end: ${line}`);
  const hats = await p.evaluate(() =>
    JSON.stringify(window.__game.registry.get("state").equipment.save?.() ?? 0),
  );
  log(`equipment ${hats.slice(0, 200)}`);
  if (!/you (win|found|won)|You get/i.test(line))
    finding(`fair: the hunt was not won: ${line}`);
  if (await farm((f) => !!f.huntPackets || !!f.huntText))
    finding("fair: the hunt's pictures were left behind");
  await shot("hunt-end");
}

const fishing = () =>
  p.evaluate(() => {
    const s = window.__game.scene.getScene("fishing");
    const f = s.fight;
    return {
      on: window.__game.scene.isActive("fishing"),
      phase: s.phase,
      kind: s.cfg.kind,
      counts: !!s.cfg.ice,
      up: f ? f.barPos + f.setup.width / 2 < f.fishPos : false,
      caught: s.cfg.ice?.caught ?? 0,
    };
  });

async function frostday() {
  await toStage(p, "fishing-hazel-rod");
  await goto({ season: "winter", dayOfSeason: 8 });
  const slot = await p.evaluate(() =>
    window.__game.registry
      .get("state")
      .inventory.save()
      .findIndex((x) => x?.id === "hazel-rod"),
  );
  await bot.select(slot);
  // The hole at 46,30, from the ice south of it.
  await bot.useAt(46, 30, { x: 46, y: 31 });
  await sleepMs(700);
  let f = await fishing();
  if (!f.on) return finding(`frostday: no cast at the hole: ${await said()}`);
  log(`cast at the hole: ${JSON.stringify(f)}`);
  if (!f.counts) finding("frostday: the hole does not count for the contest");
  await shot("hole-cast");
  let down = false;
  const hold = async (on) => {
    if (on === down) return;
    down = on;
    await (on ? p.keyboard.down("Space") : p.keyboard.up("Space"));
  };
  let casts = 1;
  let last = "";
  for (const end = Date.now() + 200000; Date.now() < end;) {
    f = await fishing();
    if (!f.on) {
      // Every round is one cast (note 168): the next is a new press, and every charge lands in the hole.
      await hold(false);
      if (f.caught > 0 || ++casts > 12) break;
      last = "";
      await sleepMs(900);
      await p.keyboard.press("KeyC", { delay: 90 });
      await sleepMs(300);
      continue;
    }
    if (f.phase !== last) log(f.phase);
    const entered = f.phase !== last;
    last = f.phase;
    if (f.caught > 0) break;
    if (f.phase === "fight") {
      if (entered) await shot("hole-fight");
      await hold(f.up);
      await sleepMs(15);
      continue;
    }
    await hold(false);
    if (f.phase === "hook" || f.phase === "card") {
      await sleepMs(f.phase === "card" ? 900 : 30);
      await p.keyboard.press("Space", { delay: 60 });
      await sleepMs(150);
    } else await sleepMs(40);
  }
  await hold(false);
  f = await fishing();
  log(`after ${casts} casts: ${JSON.stringify(f)}`);
  await shot("hole-catch");
  await sleepMs(900);
  if (f.on) await p.keyboard.press("Space", { delay: 60 });
  await sleepMs(800);
  const count = await farm((s) => s.ice?.caught ?? 0);
  log(`the contest counts ${count}`);
  if (count < 1) finding("frostday: no fish counted");
  await shot("hole-after");
}

try {
  if (only !== "frostday") await fair();
  if (only !== "fair") await frostday();
  if (errs.length) finding(`console errors: ${errs.slice(0, 5).join(" | ")}`);
  log(findings.length ? `FINDINGS ${findings.length}` : "PASS");
  for (const x of findings)
    log(` - ${typeof x === "string" ? x : JSON.stringify(x)}`);
  process.exitCode = findings.length ? 1 : 0;
} finally {
  await b.close();
}
