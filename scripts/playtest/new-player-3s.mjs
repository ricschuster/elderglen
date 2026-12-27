// What players 27 and 28 stumbled on (note 148): the way down in the mine's entrance room behind the trainer, picking
// with a full backpack, and casting from a few tiles off the water. About 40 seconds. Needs `npm run dev`.
//   node scripts/playtest/new-player-3s.mjs
import { launch, Bot, log, sleepMs, finding, findings, OUT } from "./lib.mjs";

const { b, p, errs } = await launch({
  fresh: true,
  profile: "touch",
  scheme: "tap",
  context: { viewport: { width: 1120, height: 630 }, hasTouch: true },
});
const check = (what, ok, got = "") =>
  ok ? log(what, "ok", got) : finding(`${what}: ${got}`);
const bot = new Bot(p, errs);
bot.skipScenes = true;
const farm = (fn, arg) =>
  p.evaluate(
    `(${fn})(window.__game.scene.getScene("farm"), ${JSON.stringify(arg ?? null)})`,
  );
const scenes = () =>
  p.evaluate(() =>
    window.__game.scene
      .getScenes(true)
      .map((s) => s.scene.key)
      .join("+"),
  );
const travel = async (map, at) => {
  await farm((f, [map, at]) => void f.travel(map, "door", at), [map, at]);
  await sleepMs(2500);
  await bot.dismissModals();
};
/** Tap a spot given in tiles (whole numbers are a tile's corner). */
const tap = async (x, y) => {
  const at = await farm(
    (f, [x, y]) => {
      // Asked of the camera itself: a small room is centred, so its scroll alone does not say where a tile is.
      const c = f.cameras.main;
      const at = (sx, sy) => {
        const w = c.getWorldPoint(sx, sy);
        return { x: w.x, y: w.y };
      };
      const o = at(0, 0);
      const d = at(100, 100);
      const k = document.querySelector("canvas").getBoundingClientRect();
      const s = k.width / f.scale.width;
      return {
        x: k.x + (((x * 16 - o.x) * 100) / (d.x - o.x)) * s,
        y: k.y + (((y * 16 - o.y) * 100) / (d.y - o.y)) * s,
      };
    },
    [x, y],
  );
  await p.touchscreen.tap(at.x, at.y);
};
try {
  await bot.dismissModals();
  await p.evaluate(() => {
    const g = window.__game.registry.get("state");
    g.pet.arrived = true;
    g.combat.noCreatures = true;
    g.day.clock.minutes = 10 * 60;
  });
  // 1. The arch, tapped high and low, goes down with the trainer in the room.
  for (const y of [2.3, 3.5]) {
    await travel("mine", { x: 6, y: 6 });
    await p.screenshot({ path: `${OUT}/shots/3s-mine.png` });
    const who = await farm((f) =>
      f.villagers.map((v) => `${v.id}@${v.x},${v.y}`).join(" "),
    );
    await tap(9.4, y);
    await sleepMs(4000);
    const at = await farm((f) => f.mapId);
    const open = await scenes();
    check(
      `the arch tapped at ${y} is the way down`,
      at !== "mine" || /stairs|lift/.test(open),
      `${at} ${open} (${who})`,
    );
    await p.keyboard.press("Escape");
    await sleepMs(500);
  }
  await p.screenshot({ path: `${OUT}/shots/3s-floor.png` });
  // 2. A wild plant with a full backpack says why it stays, in the box.
  await travel("forest", { x: 38, y: 37 });
  const plant = await farm((f) => {
    const g = window.__game.registry.get("state");
    return {
      ...[...g.forage.each()].find(
        (t) =>
          f.map.isBlocked?.(t.x, t.y) === false && !f.walkBlocked(t.x, t.y + 1),
      ),
    };
  });
  await travel("forest", { x: plant.x, y: plant.y + 1 });
  log("plant", JSON.stringify(plant));
  await farm((f, id) => {
    const inv = window.__game.registry.get("state").inventory;
    for (const x of [
      "wood",
      "stone",
      "fiber",
      "coal",
      "sap",
      "clay",
      "iron-ore",
      "gold-ore",
      "copper-bar",
      "iron-bar",
      "leek",
      "morel",
      "grape",
      "quartz",
      "potato",
      "kale",
      "garlic",
      "parsnip",
      "copper-ore",
      "salmonberry",
    ])
      if (x !== id && inv.room(id) > 0) inv.add(x, 1);
  }, plant.id);
  await tap(plant.x + 0.5, plant.y + 0.5);
  await sleepMs(3500);
  await p.screenshot({ path: `${OUT}/shots/3s-full.png` });
  const now = await scenes();
  const line = await farm((f) => f.message);
  check(
    "a full backpack is said in the box",
    now !== "farm" && /backpack is full/.test(line),
    `${now} ${line}`,
  );
  await bot.dismissModals();
  // 3. The rod, from two to three tiles off the water: the farmer walks to the bank and casts.
  for (const map of ["delta", "hearthwell", "forest"]) {
    await travel(map);
    const spot = await farm(async (f) => {
      const { nearestBank, findPath } = await import("/src/core/pathing.ts");
      const g = window.__game.registry.get("state");
      g.inventory.slots[6] = { id: "hazel-rod", count: 1 };
      f.select(6);
      const grid = {
        width: f.map.width,
        height: f.map.height,
        blocked: (x, y) => f.walkBlocked(x, y),
      };
      const water = (x, y) => f.map.isWater(x, y);
      for (let y = 6; y < grid.height - 6; y++)
        for (let x = 10; x < grid.width - 10; x++) {
          if (
            grid.blocked(x, y) ||
            !water(x + 3, y) ||
            water(x + 2, y) ||
            grid.blocked(x + 1, y)
          )
            continue;
          const bank = nearestBank(grid, { x, y }, { x: x + 3, y }, water);
          if (bank && findPath(grid, { x, y }, bank.at)?.length > 1)
            return { x, y };
        }
    });
    if (!spot) {
      finding(`${map}: no bank to try`);
      continue;
    }
    await travel(map, spot);
    await farm((f) => f.select(6));
    await tap(spot.x + 3.5, spot.y + 0.5);
    await sleepMs(3500);
    await p.screenshot({ path: `${OUT}/shots/3s-cast-${map}.png` });
    const open = await scenes();
    check(
      `${map}: a tap on water two tiles off casts`,
      /fishing/.test(open),
      `${open} ${JSON.stringify(spot)} ${await farm((f) => f.message)}`,
    );
    await farm((f) => {
      f.scene.stop("fishing");
      f.scene.resume();
    });
    await sleepMs(500);
  }
} catch (e) {
  finding(`crashed: ${e.message}`);
} finally {
  await b.close();
}
log(findings.length ? `FINDINGS: ${findings.length}` : "FINDINGS: none");
process.exit(findings.length ? 1 : 0);
