// The coop and barn worked by hand (note 167): one JSON line per case with pass true/false.
//   node scripts/playtest/animal-room.mjs [out dir]
// With the mouse, then with a finger (tap scheme): take the eggs, lay hay, use the hopper, put an egg in, set the
// heater down and lift it, pet an animal, open its card and name it. Shots of the rooms and the card go to the out dir.
import fs from "node:fs";
import { launch, sleepMs, TABLET } from "./lib.mjs";

const out = process.argv[2] ?? "playtest-out/animal-room";
fs.mkdirSync(out, { recursive: true });
let failed = 0;

async function run(touch) {
  const tag = touch ? "touch" : "mouse";
  const { b, p, errs } = await launch({
    fresh: true,
    profile: touch ? "touch" : "desktop",
    scheme: "tap",
    context: touch ? TABLET : { viewport: { width: 1280, height: 800 } },
  });
  const say = (name, pass, more) => {
    if (!pass) failed++;
    console.log(JSON.stringify({ case: `${tag} ${name}`, pass, ...more }));
  };
  try {
    for (let i = 0; i < 40; i++) {
      if (await p.evaluate(() => window.__game?.scene.isActive("farm"))) break;
      await p.keyboard.press("Enter");
      await sleepMs(300);
    }
    await sleepMs(800);
    const enter = async (map) => {
      await p.evaluate((map) => {
        const s = window.__game.scene.getScene("farm").state;
        const a = s.animals;
        Object.assign(a, { coopBuilt: true, barnBuilt: true, silo: true });
        Object.assign(a, { tier: 2, barnTier: 2, hay: 30 });
        const herd =
          map === "coop"
            ? ["chicken", "chicken", "duck", "rabbit"]
            : ["cow", "goat", "sheep", "pig"];
        a.animals = a.animals.filter((x) => x.id > 1000);
        herd.forEach((species, i) =>
          a.animals.push({
            id: i + 1,
            species,
            name: ["Pip", "Dot", "Bramble", "Clover"][i],
            age: 9,
            friendship: 460,
            mood: 180,
            fed: false,
            petted: i > 0,
            outside: false,
            grazed: false,
            fresh: false,
            lay: 0,
            product: i === 0 ? "normal" : undefined,
            coat: i % 2,
          }),
        );
        window.farmState({ map, season: "spring", dayOfSeason: 3 });
      }, map);
      await sleepMs(2500);
    };
    const read = (fn, a) =>
      p.evaluate(
        ([fn, a]) => {
          const f = window.__game.scene.getScene("farm");
          return new Function("f", "s", "a", `return (${fn})(f, s, a)`)(
            f,
            f.state,
            a,
          );
        },
        [fn.toString(), a],
      );
    const hold = async (id) => {
      const ok = await read((f, s, id) => {
        const pack = s.inventory;
        for (let i = 0; i < pack.size; i++)
          if (id ? pack.slot(i)?.id === id : !pack.slot(i)) {
            f.select(i);
            return true;
          }
        return false;
      }, id);
      if (!ok) say(`holds ${id}`, false);
    };
    const press = async (x, y) => {
      const at = await read(
        (f, s, a) => {
          const cam = f.cameras.main;
          const r = f.game.canvas.getBoundingClientRect();
          const k = r.width / f.game.canvas.width;
          return {
            x: r.x + (cam.x + (a.x - cam.worldView.x) * cam.zoom) * k,
            y: r.y + (cam.y + (a.y - cam.worldView.y) * cam.zoom) * k,
          };
        },
        { x, y },
      );
      if (touch) await p.touchscreen.tap(at.x, at.y);
      else {
        await p.mouse.move(at.x, at.y);
        await p.mouse.click(at.x, at.y);
      }
    };
    /** Press the middle of a tile until `done` says yes, at most `tries` times. */
    const work = async (name, tile, done, tries = 1) => {
      for (let i = 0; i < tries; i++) {
        await press((tile[0] + 0.5) * 16, (tile[1] + 0.5) * 16);
        for (let t = 0; t < 20 && !(await read(done)); t++) await sleepMs(150);
        if (await read(done)) break;
      }
      const why = await read((f) => f.message);
      say(name, !!(await read(done)), { said: why });
    };
    const stand = (x, y) =>
      read(
        (f, s, a) => {
          f.pos = { x: (a[0] + 0.5) * 16, y: (a[1] + 1) * 16 - 2 };
        },
        [x, y],
      );
    const shot = (name) => p.screenshot({ path: `${out}/${tag}-${name}.png` });

    await enter("coop");
    await read((f, s) => {
      s.inventory.add("hay", 1);
      s.inventory.add("egg", 1);
      s.inventory.add("coop-heater", 1);
    });
    await stand(6, 3);
    await sleepMs(400);
    await hold(undefined);
    await shot("coop-before");
    await work(
      "takes the egg",
      [3, 2],
      (f, s) => s.inventory.count("egg") === 2,
    );
    await work("takes hay from the hopper", [7, 2], (f, s) => {
      return s.inventory.count("hay") === 8 && s.animals.hay === 23;
    });
    await work("lays one hay", [5, 2], (f, s) => s.animals.bench.coop === 1);
    await work("lays a second", [5, 2], (f, s) => s.animals.bench.coop === 2);
    await work("lays a third", [4, 2], (f, s) => s.animals.bench.coop === 3);
    await work("lays a fourth", [6, 2], (f, s) => s.animals.bench.coop === 4);
    await hold("egg");
    await work(
      "puts the egg in, on the picture up the wall",
      [12, 1],
      (f, s) => s.animals.incubator?.egg === "egg",
    );
    await hold("coop-heater");
    await stand(12, 4);
    await sleepMs(300);
    await work(
      "sets the heater down",
      [11, 6],
      (f, s) => s.animals.heaters.coop,
      3,
    );
    await sleepMs(800);
    await shot("coop-after");
    await hold(undefined);
    await work("lifts the heater", [11, 6], (f, s) => !s.animals.heaters.coop);
    await hold("coop-heater");
    await work(
      "sets it down again",
      [11, 6],
      (f, s) => s.animals.heaters.coop,
      3,
    );
    await hold(undefined);

    /** Press an animal where it is now until `done`. */
    const animal = async (name, id, done) => {
      for (let i = 0; i < 6 && !(await read(done)); i++) {
        const at = await read((f, s, id) => {
          const a = f.animalHerd.actors.get(id);
          return { x: a.x, y: a.y - 5 };
        }, id);
        await press(at.x, at.y);
        for (let t = 0; t < 14 && !(await read(done)); t++) await sleepMs(150);
      }
      say(name, !!(await read(done)), { said: await read((f) => f.message) });
    };
    await animal(
      "pets",
      1,
      (f, s) => s.animals.animals.find((a) => a.id === 1).petted,
    );
    await sleepMs(900);
    await animal("opens the card", 1, (f) => f.scene.isActive("animal-card"));
    await sleepMs(400);
    await shot("card");
    const button = await p.evaluate(() => {
      const c = window.__game.scene.getScene("animal-card");
      const cam = c.cameras.main;
      const r = window.__game.canvas.getBoundingClientRect();
      const k = r.width / window.__game.canvas.width;
      const t = c.children.list.find((o) => o.text === "Name");
      const at = t?.getBounds();
      return (
        at && {
          x: r.x + (at.centerX - cam.worldView.x) * cam.zoom * k,
          y: r.y + (at.centerY - cam.worldView.y) * cam.zoom * k,
        }
      );
    });
    if (button) {
      if (touch) await p.touchscreen.tap(button.x, button.y);
      else await p.mouse.click(button.x, button.y);
    }
    await sleepMs(500);
    say("asks the name", await read((f) => f.scene.isActive("name-horse")));
    await p.keyboard.type("Poppy");
    await p.keyboard.press("Enter");
    await sleepMs(400);
    await shot("card-named");
    say(
      "names it",
      await read((f, s) => s.animals.animals.some((a) => a.name === "Poppy")),
    );
    await p.keyboard.press("Escape");
    await sleepMs(400);
    say("closes", await read((f) => !f.scene.isPaused("farm")));

    await enter("barn");
    await stand(8, 4);
    await work(
      "takes the milk",
      [3, 2],
      (f, s) => s.inventory.count("milk") === 1,
    );
    await work(
      "puts hay on the barn bench",
      [6, 2],
      (f, s) => s.animals.bench.barn === 1,
    );
    await read((f, s) => {
      s.animals.heaters.barn = true;
    });
    await sleepMs(800);
    await shot("barn");
    say("no page errors", errs.length === 0, { errs: errs.slice(0, 3) });
  } catch (e) {
    say("script", false, { error: String(e) });
  } finally {
    await b.close();
  }
}

await run(false);
await run(true);
process.exit(failed ? 1 : 0);
