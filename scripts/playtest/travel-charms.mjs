// The travel charms and the Homeward pin (note 156): use each from the toolbar, from the mine, from the farm and
// on a day the Beach is being set up for a festival. A scene restart stands in for the walk to the start.
// Run with `npm run dev` going: node scripts/playtest/travel-charms.mjs
// (BASE_URL=http://localhost:5174/ if the dev server picked another port.)
import { launch, Bot, log, sleepMs, finding, findings } from "./lib.mjs";

const { b, p, errs } = await launch({ fresh: true });
try {
  const bot = new Bot(p, errs);
  bot.skipScenes = true;

  const restart = async (map) => {
    await p.evaluate((m) => {
      window.__game.scene
        .getScenes(true)[0]
        .scene.restart({ map: m, entry: "door" });
    }, map);
    await sleepMs(1500);
  };
  const read = (item) =>
    p.evaluate((id) => {
      const s = window.__game.registry.get("state");
      const d = window.farmDebug();
      return {
        map: d.map,
        tile: d.tile,
        count: s.inventory.count(id),
        message: window.__game.scene.getScene("farm").message,
      };
    }, item);
  const hold = async (item) => {
    const i = await p.evaluate((id) => {
      const inv = window.__game.registry.get("state").inventory;
      for (let k = 0; k < inv.size; k++) if (inv.slot(k)?.id === id) return k;
      return -1;
    }, item);
    if (i < 0) return finding(`${item} is not in the pack`);
    await bot.select(i);
  };
  /** Use the held item and check where the farmer ends up and how many are left. */
  const use = async (
    what,
    item,
    map,
    count,
    key = "KeyC",
    says = undefined,
  ) => {
    await hold(item);
    await bot.key(key, 1800);
    const r = await read(item);
    log(
      `${what}: ${r.map} ${JSON.stringify(r.tile)}, ${r.count} left, "${r.message}"`,
    );
    if (r.map !== map) finding(`${what}: expected ${map}, on ${r.map}`);
    if (r.count !== count)
      finding(`${what}: expected ${count} left, ${r.count}`);
    if (says && !r.message.includes(says))
      finding(`${what}: expected "${says}", got "${r.message}"`);
    return r;
  };

  await p.evaluate(() => {
    const s = window.__game.registry.get("state");
    for (const id of ["warp-totem-beach", "mountain-charm", "home-charm"])
      s.inventory.add(id, 3);
    s.inventory.add("homeward-pin", 1);
    s.day.clock.minutes = 9 * 60;
  });

  await restart("mine-3");
  await use("home charm from the mine", "home-charm", "farm", 2);
  await bot.shot("charm-home");
  await use(
    "home charm at the door",
    "home-charm",
    "farm",
    2,
    "KeyC",
    "already",
  );

  // A click well away from the farmer walks and spends nothing.
  await hold("warp-totem-beach");
  await p.mouse.click(820, 430);
  await sleepMs(1200);
  let r = await read("warp-totem-beach");
  if (r.map !== "farm" || r.count !== 3)
    finding(`a far click spent the charm: ${r.map}, ${r.count} left`);

  await use("beach charm", "warp-totem-beach", "delta", 2);
  await bot.shot("charm-beach");
  await use(
    "beach charm on the Beach",
    "warp-totem-beach",
    "delta",
    2,
    "KeyC",
    "already",
  );

  // With the Action key, as food is eaten.
  await use("mountain charm", "mountain-charm", "mountain", 2, "KeyX");
  await bot.shot("charm-mountain");
  await use("pin from the Mountain", "homeward-pin", "farm", 1);
  await restart("mine-3");
  await use("pin from the mine", "homeward-pin", "farm", 1);

  // Summer 24, the Lamplight Evening: the Beach is shut until it opens.
  await p.evaluate(() => {
    const s = window.__game.registry.get("state");
    s.day.clock.day = 28 + 24;
    // A late day would otherwise start the pet's arrival scene, which holds the farmer.
    s.pet.arrived = true;
    s.day.clock.minutes = 9 * 60;
  });
  await restart("farm");
  await use(
    "beach charm while setting up",
    "warp-totem-beach",
    "farm",
    2,
    "KeyC",
    "Setting up",
  );
  await bot.shot("charm-closed");
  await p.evaluate(() => {
    window.__game.registry.get("state").day.clock.minutes = 18 * 60;
  });
  r = await use("beach charm to the festival", "warp-totem-beach", "delta", 1);
  await bot.shot("charm-festival");
  if (!r.message.includes("You join"))
    finding(`arriving did not join the festival: "${r.message}"`);
  await use(
    "home charm at the festival",
    "home-charm",
    "delta",
    2,
    "KeyC",
    "festival",
  );

  if (errs.length) finding(`page errors: ${errs.join("; ")}`);
} finally {
  await b.close();
}
log(findings.length ? `FINDINGS: ${findings.length}` : "no findings");
process.exit(findings.length ? 1 : 0);
