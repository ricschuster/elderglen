// The Remembrance stew and the beach ring (note 113), start to end: Rosmarin asks, four holders give a part
// each, the stew is cooked, she takes it, her counter sells the ring, and the ring on the farm goes to the
// shore. The maps are changed with the farmState hook; the talking, the counter and the ring are played with
// keys. About a minute.
import { launch, Bot, log, sleepMs, finding, findings } from "./lib.mjs";

const { b, p, errs } = await launch({ fresh: true });
const bot = new Bot(p, errs);

const at = async (patch) => {
  await p.evaluate((x) => window.farmState(x), patch);
  await sleepMs(1500);
};
const state = () =>
  p.evaluate(() => {
    const s = window.__game.registry.get("state");
    return {
      flags: s.flags ?? [],
      money: s.money,
      stew: s.inventory.count("remembrance-stew"),
    };
  });
const scenes = () =>
  p.evaluate(() => window.__game.scene.getScenes(true).map((x) => x.scene.key));
const flag = async (name) => (await state()).flags.includes(name);
const close = async () => {
  for (let i = 0; i < 6 && (await scenes()).length > 1; i++)
    await bot.key("Escape", 300);
};

/** Stand beside a tile, face it and press Action. */
async function useOn(x, y) {
  for (const [dx, dy, dir] of [
    [0, 1, "up"],
    [-1, 0, "right"],
    [1, 0, "left"],
    [0, -1, "down"],
  ]) {
    const ok = await p.evaluate(
      ([a, c]) => window.farmWalk(a, c),
      [x + dx, y + dy],
    );
    if (!ok) continue;
    for (let i = 0; i < 200 && (await bot.dbg()).walking; i++)
      await sleepMs(50);
    const t = (await bot.dbg()).tile;
    if (t.x !== x + dx || t.y !== y + dy) continue;
    await bot.face(dir);
    await bot.key("KeyX", 600);
    return true;
  }
  return false;
}

/** Find a villager by the schedule, go to their map and talk; returns a picture's worth of the line. */
async function talk(id, shot) {
  const spot = await p.evaluate((who) => {
    const maps = [
      "hermit-tower",
      "inn",
      "general-store",
      "burrow-retired",
      "hatter",
    ];
    for (const m of [720, 780, 1140, 600, 900, 1020]) {
      const line = window.farmWhere(m, m, 10, [who], maps)[0];
      const hit = /=(\S+) (\d+),(\d+)/.exec(line);
      if (hit) return { map: hit[1], minutes: m };
    }
    return null;
  }, id);
  if (!spot) return finding(`${id} is on no indoor map at any tried hour`);
  await at({ map: spot.map, entry: "door", minutes: spot.minutes });
  const v = await p.evaluate((who) => {
    const found = window.__game.scene
      .getScene("farm")
      .villagers.find((x) => x.id === who);
    return found ? { x: found.x, y: found.y } : null;
  }, id);
  if (!v) return finding(`${id} is not drawn on ${spot.map}`);
  if (!(await useOn(v.x, v.y))) return finding(`${id} cannot be reached`);
  log("talked to", id, "on", spot.map);
  await bot.shot(`stew-${shot}`);
  await close();
}

await at({ weather: "sunny", season: "spring", dayOfSeason: 2, houseTier: 1 });
await talk("rosmarin", "ask");
if (!(await flag("stew-asked"))) finding("Rosmarin did not ask");
for (const id of ["hattie", "odette", "walter", "cordelia"]) await talk(id, id);
if (!(await flag("stew-recipe"))) finding("no recipe after the four parts");

await at({
  items: {
    cheese: 1,
    potato: 1,
    honey: 1,
    "spice-berry-dried": 1,
    "pressed-flower": 1,
  },
});
const cooked = await p.evaluate(async () => {
  const c = await import("/src/core/cooking.ts");
  const s = window.__game.registry.get("state");
  return c.cook(s, "remembrance-stew");
});
log("cooked", JSON.stringify(cooked));
if ((await state()).stew !== 1) finding("the stew was not cooked");
const slot = await p.evaluate(() =>
  window.__game.registry
    .get("state")
    .inventory.save()
    .findIndex((x) => x?.id === "remembrance-stew"),
);
await bot.select(slot);
await talk("rosmarin", "thanks");
if (!(await flag("stew-done"))) finding("she did not take the stew");

await at({
  money: 500000,
  items: { "hearthsilver-bar": 5, cockleshell: 10, "spiral-shell": 10 },
});
await at({ map: "hermit-tower", entry: "door", minutes: 720 });
if (!(await useOn(13, 27))) finding("her counter cannot be reached");
if (!(await scenes()).includes("ring")) finding("the ring shop did not open");
await bot.shot("stew-ringshop");
await bot.key("Enter", 1600);
if (!(await flag("beach-ring"))) finding("the ring was not bought");
await close();

await at({ map: "farm", entry: "from_house", minutes: 720 });
await bot.shot("stew-farm");
if (!(await useOn(69, 14))) finding("the ring cannot be reached");
await sleepMs(1500);
await bot.shot("stew-ring");
const there = await bot.dbg();
if (there.map !== "delta") finding(`the ring led to ${there.map}`);

if (errs.length) finding(`page errors: ${errs.slice(0, 3).join(" | ")}`);
log(findings.length ? `FINDINGS\n${findings.join("\n")}` : "PASS");
await b.close();
process.exit(findings.length ? 1 : 0);
