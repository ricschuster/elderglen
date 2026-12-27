// What the eighth fresh player met (note 148), by touch: the map says the way to the hall, the coop's bench shows what
// waits, and a tap on a jar from afar walks up to it without taking it off the ground.
//   BASE_URL=http://localhost:5213/ node scripts/playtest/way.mjs
import { Bot, launch, finding, findings, log, sleepMs, OUT } from "./lib.mjs";
const { b, p, errs } = await launch({
  fresh: true,
  profile: "touch",
  scheme: "tap",
  context: { viewport: { width: 1120, height: 630 }, hasTouch: true },
});
const check = (name, ok, got = "") =>
  ok ? log(name, "ok", got) : finding(`${name}: ${got}`);
try {
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  await bot.dismissModals();
  // A jar four tiles from the player, on open ground.
  const jar = await p.evaluate(() => {
    const g = window.__game.registry.get("state");
    window.farmState({ day: 6, minutes: 660, weather: "sunny" });
    const s = window.__game.scene.getScene("farm");
    const at = window.farmDebug().tile;
    g.inventory.add("dandelion");
    g.goals.beginner = false;
    for (const [dx, dy] of [
      [4, 0],
      [-4, 0],
      [0, 4],
      [4, 3],
      [-4, 3],
      [3, 4],
      [-3, 4],
    ]) {
      const x = at.x + dx;
      const y = at.y + dy;
      if (s.walkBlocked(x, y)) continue;
      g.machines.add({ x, y, id: "preserves-jar" });
      s.render();
      return { x, y };
    }
    return null;
  });
  if (!jar) throw new Error("no open tile for the jar");
  const tapTile = async (tile) => {
    const at = await p.evaluate(({ x, y }) => {
      const s = window.__game.scene.getScene("farm");
      const c = s.cameras.main;
      const k = window.__game.scale.displayScale;
      return {
        x: ((x * 16 + 8 - c.worldView.x) * c.zoom + c.x) / k.x,
        y: ((y * 16 + 8 - c.worldView.y) * c.zoom + c.y) / k.y,
      };
    }, tile);
    await p.mouse.click(at.x, at.y);
    await sleepMs(500);
    await p.waitForFunction(
      () => window.__game.scene.getScene("farm").tapPath.length === 0,
      null,
      { timeout: 15000 },
    );
    await sleepMs(700);
  };
  const tap = async () => {
    await tapTile(jar);
    return p.evaluate(
      ({ x, y }) => !!window.__game.registry.get("state").machines.at(x, y),
      jar,
    );
  };
  check("a tap from afar leaves the jar", (await tap()) === true);
  await p.screenshot({ path: `${OUT}/shots/way-jar.png` });
  const words = await p.evaluate(
    () => window.__game.scene.getScene("farm").actionPrompt()?.words,
  );
  check("the prompt says what comes", /^Pick up the/.test(words ?? ""), words);
  check("the next tap takes it", (await tap()) === false);

  // The coop's door from all sides, one tap each.
  const coop = await p.evaluate(() => {
    const g = window.__game.registry.get("state");
    // Dilly's morning call with the pet would stop the farm on every visit.
    g.pet.arrived = true;
    const a = g.animals;
    a.coopBuilt = true;
    a.tier = 1;
    const s = window.__game.scene.getScene("farm");
    const { x, y } = s.map.exits.find((e) => e.id === "coop");
    return { x, y };
  });
  for (const [dx, dy, up] of [
    [-5, 2, 0],
    [4, -5, 0],
    [0, 3, 1],
    [-1, 1, 0],
    [1, 1, 0],
    [-3, -6, 0],
  ]) {
    await p.evaluate(
      ([x, y]) => {
        window.__game.scene
          .getScene("farm")
          .scene.restart({ map: "farm", entry: "door", x, y });
      },
      [coop.x + dx, coop.y + dy],
    );
    await sleepMs(1400);
    await bot.dismissModals();
    await tapTile({ x: coop.x, y: coop.y - up });
    await sleepMs(900);
    const at = await p.evaluate(
      () => window.__game.scene.getScene("farm").mapId,
    );
    check(`the coop's door from ${dx},${dy}`, at === "coop", at);
  }

  await p.evaluate(() => {
    window.__game.scene
      .getScene("farm")
      .scene.restart({ map: "hearthwell", entry: "from_farm" });
  });
  await sleepMs(2500);
  await p.evaluate(() => window.__game.scene.getScene("farm").open("map"));
  await sleepMs(1200);
  await p.screenshot({ path: `${OUT}/shots/way-map.png` });
  const side = await p.evaluate(() =>
    window.__game.scene
      .getScenes(true)
      .flatMap((s) => s.children.list)
      .filter((o) => o.type === "Text" && o.text.includes("stone bridge"))
      .map((o) => ({ text: o.text, bottom: o.y + o.height })),
  );
  check("the map says the way", side.length > 0, JSON.stringify(side[0]));

  await p.evaluate(() => void window.__game.scene.stop("map"));
  // The thirteenth player stood lost in the trees of their own farm at bedtime: goal line and map say which way home is.
  await p.evaluate(() => {
    window.__game.scene
      .getScene("farm")
      .scene.restart({ map: "farm", entry: "from_forest" });
  });
  await sleepMs(2500);
  await p.evaluate(() => {
    const g = window.__game.registry.get("state");
    g.goals.beginner = true;
    delete g.goals.done.sleep;
    g.goals.done.water = 1;
    window.farmState({ day: 1, minutes: 1140 });
  });
  await sleepMs(1500);
  const line = await p.evaluate(
    () => window.__game.scene.getScene("farm").goalWords,
  );
  check(
    "the goal says the way home",
    line === "Go to bed for the night (home: south-east)",
    line,
  );
  await p.screenshot({ path: `${OUT}/shots/way-home.png` });
  await p.evaluate(() => window.__game.scene.getScene("farm").open("map"));
  await sleepMs(1200);
  await p.screenshot({ path: `${OUT}/shots/way-home-map.png` });
  const home = await p.evaluate(() =>
    window.__game.scene
      .getScenes(true)
      .flatMap((s) => s.children.list)
      .some(
        (o) => o.type === "Text" && o.text.includes("Home: south-east"),
      ),
  );
  check("the map says the way home", home);
  // The fourteenth asked by the hermit's tower and was told "east", into the trees: the way follows the road.
  await p.evaluate(() => void window.__game.scene.stop("map"));
  await p.evaluate(() => {
    window.__game.scene
      .getScene("farm")
      .scene.restart({ map: "forest", entry: "from_hermit" });
  });
  await sleepMs(2500);
  await p.evaluate(() => window.__game.scene.getScene("farm").open("map"));
  await sleepMs(1200);
  await p.screenshot({ path: `${OUT}/shots/way-forest.png` });
  const forest = await p.evaluate(() =>
    window.__game.scene
      .getScenes(true)
      .flatMap((s) => s.children.list)
      .filter((o) => o.type === "Text" && o.text.includes("Home:"))
      .map((o) => o.text)
      .join(),
  );
  check(
    "from the hermit's tower the way goes by the road",
    /north, east, then south/.test(forest),
    forest,
  );
  // A tapped picture of the clock says what it is, and the next touch anywhere puts the words away.
  await p.evaluate(() => {
    window.__game.scene.stop("map");
    window.__game.scene.getScene("farm").scene.restart({
      map: "farm",
      entry: "from_forest",
    });
  });
  await sleepMs(2500);
  const bubble = () =>
    p.evaluate(() =>
      window.__game.scene
        .getScenes(true)
        .flatMap((s) => s.children.list)
        .some((o) => o.type === "Text" && o.visible && o.text === "Clear sky"),
    );
  await p.touchscreen.tap(908, 102);
  await sleepMs(500);
  check("a tap on the weather says it", await bubble());
  await p.touchscreen.tap(600, 250);
  await sleepMs(500);
  check("the next touch puts it away", !(await bubble()));
  if (errs.length) finding(`page errors: ${errs.join("; ")}`);
} finally {
  await b.close();
}
log(findings.length ? `${findings.length} findings` : "no findings");
process.exit(findings.length ? 1 : 0);
