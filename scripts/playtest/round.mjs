// What the twentieth fresh player met (note 148): the farmer stopped dead at the side wall of the village bridge and at
// every stone, and the hall took one log a press for a bundle that wants fifty.
//   BASE_URL=http://localhost:5213/ node scripts/playtest/round.mjs
import { Bot, launch, finding, findings, log, sleepMs, OUT } from "./lib.mjs";
const { b, p, errs } = await launch({ fresh: true });
const check = (name, ok, got = "") =>
  ok ? log(name, "ok", got) : finding(`${name}: ${got}`);
try {
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  await bot.dismissModals();
  const go = async (map, entry) => {
    await p.evaluate(
      ([map, entry]) =>
        void window.__game.scene.getScene("farm").scene.restart({ map, entry }),
      [map, entry],
    );
    await sleepMs(2500);
    await bot.dismissModals();
  };
  const put = (x, y) =>
    p.evaluate(
      ([x, y]) => {
        const s = window.__game.scene.getScene("farm");
        s.pos = { x: (x + 0.5) * 16, y: (y + 1) * 16 - 2 };
      },
      [x, y],
    );
  const hold = async (key, ms) => {
    await p.keyboard.down(key);
    await sleepMs(ms);
    await p.keyboard.up(key);
    return p.evaluate(() => window.farmDebug().tile);
  };
  await p.evaluate(() => {
    const g = window.__game.registry.get("state");
    g.pet.arrived = true;
    g.goals.beginner = false;
    g.inventory.add("wood", 60);
  });
  // One stone in the open, walked at with the can in hand, then with the pick that breaks it.
  const clear = await p.evaluate(() => {
    const s = window.__game.scene.getScene("farm");
    const g = window.__game.registry.get("state");
    const at = window.farmDebug().tile;
    for (let r = 2; r < 12; r++)
      for (let dx = -r; dx <= r; dx++)
        for (const dy of [r, -r]) {
          const x = at.x + dx;
          const y = at.y + dy;
          let open = true;
          for (let i = -2; i <= 3 && open; i++)
            for (let j = -1; j <= 1 && open; j++)
              open =
                !s.tileBlocked(x + i, y + j) && !s.map.isWater(x + i, y + j);
          if (!open) continue;
          g.rocks.add(x, y, "stone");
          s.render();
          return { x, y };
        }
    return null;
  });
  if (!clear) finding("no open ground for the stone");
  else {
    await bot.select(1);
    await put(clear.x - 2, clear.y);
    const past = await hold("KeyD", 3500);
    check("walks round a stone", past.x > clear.x, JSON.stringify(past));
    await bot.select(3);
    await put(clear.x - 2, clear.y);
    const front = await hold("KeyD", 700);
    check(
      "stands before it with the pick",
      front.x === clear.x - 1,
      JSON.stringify(front),
    );
  }
  // The short way from the Forest road to the house, under the cliff: players 20 and 21 both stuck fast there.
  await bot.select(2);
  await put(46, 5);
  const home = await hold("KeyD", 5000);
  check("under the cliff to the house", home.x > 58, JSON.stringify(home));
  await go("hearthwell", "from_hall");
  await bot.select(1);
  for (const [from, key, ok] of [
    [[53, 62], "KeyD", (x) => x >= 64],
    [[66, 62], "KeyA", (x) => x <= 54],
  ]) {
    await put(...from);
    const to = await hold(key, 5000);
    check(`over the bridge from ${from}`, ok(to.x), JSON.stringify(to));
  }
  await p.screenshot({ path: `${OUT}/shots/round-bridge.png` });
  await go("hall", "door");
  await p.evaluate(() => {
    const s = window.__game.scene.getScene("farm");
    void s.scene.pause();
    void s.scene.launch("hall", { room: "foragers-shelf" });
  });
  await sleepMs(1200);
  const said = await p.evaluate(() => {
    const s = window.__game.scene.getScene("hall");
    s.give("woodland", "wood");
    const g = window.__game.registry.get("state");
    return {
      line: s.message.text,
      left: g.inventory.count("wood"),
      have: g.hall.have("woodland", "wood"),
    };
  });
  await p.screenshot({ path: `${OUT}/shots/round-hall.png` });
  check(
    "one press hands in all the bundle wants",
    said.have === 50 && said.left === 10,
    JSON.stringify(said),
  );
} catch (e) {
  finding(`crashed: ${e.message}`);
} finally {
  await b.close();
}
if (errs.length) finding(`page errors: ${errs.join(" | ")}`);
log(findings.length ? `FINDINGS: ${findings.length}` : "FINDINGS: none");
process.exit(findings.length ? 1 : 0);
