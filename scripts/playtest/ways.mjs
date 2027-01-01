// What the twenty-fourth fresh player met (note 148): which way a goal is, the map's way to a place, the furnace's five
// batches with rows that stay put, and the end of the backpack.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/ways.mjs
import {
  Bot,
  launch,
  finding,
  findings,
  log,
  sleepMs,
  OUT,
  TABLET,
} from "./lib.mjs";
const { b, p, errs } = await launch({
  fresh: true,
  profile: "touch",
  scheme: "tap",
  context: { ...TABLET },
});
const check = (name, ok, got = "") =>
  ok ? log(name, "ok", got) : finding(`${name}: ${got}`);
const shot = (name) => p.screenshot({ path: `${OUT}/shots/ways-${name}.png` });
const go = async (map, x, y) => {
  await p.evaluate(
    ([map, x, y]) => {
      window.__game.scene.getScene("farm").scene.restart({ map });
    },
    [map, x, y],
  );
  await sleepMs(2800);
  // A chosen tile is reached as the debug menu does it.
  if (x === undefined) return;
  await p.evaluate(
    ([map, x, y]) => {
      window.__game.scene.getScene("farm").travel(map, "door", { x, y });
    },
    [map, x, y],
  );
  await sleepMs(2800);
};
const goal = () =>
  p.evaluate(() => window.__game.scene.getScene("farm").goalWords);
const open = async (scene) => {
  await p.evaluate((scene) => {
    const f = window.__game.scene.getScene("farm");
    f.scene.pause();
    f.scene.launch(scene);
  }, scene);
  await sleepMs(900);
};
const shut = async (scene) => {
  await p.evaluate((scene) => {
    const f = window.__game.scene.getScene("farm");
    f.scene.stop(scene);
    f.scene.resume();
  }, scene);
  await sleepMs(300);
};
const textsOf = (scene) =>
  p.evaluate(
    (scene) =>
      window.__game.scene
        .getScene(scene)
        .children.list.flatMap((o) => (o.list ? [o, ...o.list] : [o]))
        .filter((o) => o.type === "Text" && o.visible && o.text)
        .map((o) => [o.text, Math.round(o.y)]),
    scene,
  );
try {
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  await bot.dismissModals();
  // The goal box is off until a player asks for hints (note 150).
  await p.evaluate(() => {
    const key = "elderglen-settings";
    const settings = JSON.parse(localStorage.getItem(key));
    localStorage.setItem(key, JSON.stringify({ ...settings, hints: true }));
  });
  await p.evaluate(() => {
    const g = window.__game.registry.get("state");
    g.pet.arrived = true;
    g.goals.beginner = false;
    g.guide.visitMap?.("hall");
    g.furnace.gifted = true;
    g.inventory.add("dandelion");
    g.inventory.add("copper-ore", 40);
    g.inventory.add("coal", 9);
  });
  await sleepMs(1200);
  await bot.dismissModals();
  await shot("farm");
  await open("map");
  await p.evaluate(() => window.__game.scene.getScene("map").select("delta"));
  const map = (await textsOf("map")).map((t) => t[0]).join(" | ");
  check(
    "the map says the way to the delta",
    /From here: /.test(map),
    map.match(/From here: [^|]*/)?.[0],
  );
  await shot("map");
  await shut("map");
  await open("pack");
  await shot("pack");
  const pack = (await textsOf("pack")).map((t) => t[0]).join(" | ");
  check("the backpack's end", pack.includes("ends here"), "");
  await shut("pack");
  await open("furnace");
  const row = async (word) =>
    (await textsOf("furnace")).find((t) => t[0] === word)?.[1];
  const empty = await row("Copper bar");
  const press = (i) =>
    p.evaluate((i) => {
      const m = window.__game.scene.getScene("furnace").menu;
      m.rows[i].buttons[0].run();
    }, i);
  for (let i = 0; i < 6; i++) await press(1);
  await sleepMs(300);
  await shot("furnace");
  const job = await p.evaluate(() => {
    const g = window.__game.registry.get("state");
    return { ...g.furnace.job, ore: g.inventory.count("copper-ore") };
  });
  check(
    "five batches go in, not six",
    job.count === 5 && job.ore === 15,
    JSON.stringify(job),
  );
  check("the rows stay put", (await row("Copper bar")) === empty, `${empty}`);
  await shut("furnace");
  await p.evaluate(() => window.farmState({ minutes: 1000 }));
  await open("furnace");
  await press(0);
  await sleepMs(300);
  await shot("furnace-taken");
  const bars = await p.evaluate(() =>
    window.__game.registry.get("state").inventory.count("copper-bar"),
  );
  check("all five come out at once", bars === 5, `${bars}`);
  check("the rows still stay put", (await row("Copper bar")) === empty, "");
  await shut("furnace");
  await go("hall");
  await bot.dismissModals();
  await sleepMs(1200);
  check(
    "the goal says the way in the hall",
    /\(go /.test(await goal()),
    await goal(),
  );
  await shot("hall");
  await go("hearthwell");
  await bot.dismissModals();
  await sleepMs(1200);
  check(
    "the goal says the way in the village",
    /\(go /.test(await goal()),
    await goal(),
  );
  await shot("village");
  // Inside the village the store's own door is the way (the tablet tour, 2026-12-27).
  const store = await p.evaluate(() => {
    const f = window.__game.scene.getScene("farm");
    return f.goalWay({ id: "store", shop: "store", where: "hearthwell" });
  });
  check(
    "the store's goal says the way to its door",
    /\(go /.test(store),
    store,
  );
  // The rod out and a tap far over the river, from a bank whose nearest tile touches no water.
  await go("hearthwell", 105, 28);
  await bot.dismissModals();
  const cast = await p.evaluate(async () => {
    const f = window.__game.scene.getScene("farm");
    const g = window.__game.registry.get("state");
    g.inventory.add("hazel-rod");
    f.select?.(g.inventory.slots.findIndex((s) => s?.id === "hazel-rod"));
    return { selected: f.selected, at: window.farmDebug().tile };
  });
  await sleepMs(300);
  const spot = await p.evaluate(() => {
    const f = window.__game.scene.getScene("farm");
    const c = f.cameras.main;
    const z = c.zoom;
    const k = document.querySelector("canvas").getBoundingClientRect();
    const s = k.width / f.scale.width;
    return {
      x: k.x + (111.5 * 16 - c.worldView.x) * z * s,
      y: k.y + (28.5 * 16 - c.worldView.y) * z * s,
    };
  });
  await p.touchscreen.tap(spot.x, spot.y);
  await sleepMs(3000);
  check(
    "a tap far over the river casts",
    await p.evaluate(() => window.__game.scene.isActive("fishing")),
    JSON.stringify({ cast, spot }),
  );
  await shot("river");
  if (errs.length) finding(`errors: ${errs.join(" | ").slice(0, 300)}`);
} finally {
  await b.close();
}
log(`FINDINGS: ${findings.length ? findings.join("\n") : "none"}`);
process.exit(findings.length ? 1 : 0);
